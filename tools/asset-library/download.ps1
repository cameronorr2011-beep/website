<#
.SYNOPSIS
  Downloads Cameron's free asset library (HDRIs, PBR textures, 3D models,
  video clips, SFX, music, reference stills) into a local folder tree.

.DESCRIPTION
  Reads manifest.json next to this script. Picks a size tier from -BudgetGB:
    up to  5 GB -> level 1 "starter"  (2K HDRIs, 1K Poly Haven, 1K ambientCG, all video/music/SFX/images)
    up to 15 GB -> level 2 "standard" (4K HDRIs, 2K Poly Haven, 2K ambientCG)
    up to 25 GB -> level 3 "full"     (8K HDRIs, 4K Poly Haven, 4K ambientCG)
  Downloads are resumable (.part files with HTTP Range), checked by size and
  by MD5 when the source publishes one, and recorded in _download-manifest.json.
  ambientCG zip files are unpacked after their size check unless -NoExtract.

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File .\download.ps1
  powershell -ExecutionPolicy Bypass -File .\download.ps1 -BudgetGB 15 -Destination "D:\Assets"
  powershell -ExecutionPolicy Bypass -File .\download.ps1 -BudgetGB 5 -Only hdri,sfx -DryRun
#>
[CmdletBinding()]
param(
    [string]$Destination = 'C:\Assets',
    [ValidateRange(1, 25)]
    [int]$BudgetGB = 5,
    [string]$Manifest = (Join-Path $PSScriptRoot 'manifest.json'),
    [string[]]$Only = @(),
    [switch]$DryRun,
    [switch]$Force,
    [switch]$NoExtract,
    [switch]$VerifyOnly
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

function Get-Tier([int]$gb) {
    if ($gb -le 5) { return 1 }
    if ($gb -le 15) { return 2 }
    return 3
}

function Format-Size([double]$bytes) {
    if ($bytes -ge 1GB) { return ('{0:N2} GB' -f ($bytes / 1GB)) }
    if ($bytes -ge 1MB) { return ('{0:N1} MB' -f ($bytes / 1MB)) }
    if ($bytes -ge 1KB) { return ('{0:N0} KB' -f ($bytes / 1KB)) }
    return ('{0} B' -f [int]$bytes)
}

function Get-Sha256([string]$file) {
    return (Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash.ToLowerInvariant()
}

function Get-Md5([string]$file) {
    return (Get-FileHash -LiteralPath $file -Algorithm MD5).Hash.ToLowerInvariant()
}

function Test-FileGood($item, [string]$file) {
    if (-not (Test-Path -LiteralPath $file)) { return $false }
    $len = (Get-Item -LiteralPath $file).Length
    if ($item.size -gt 0 -and $len -ne [int64]$item.size) { return $false }
    if ($item.md5) {
        $want = ([string]$item.md5).ToLowerInvariant()
        $got = Get-Md5 $file
        if ($got -ne $want) { return $false }
    }
    return $true
}

# Make sure HttpClient is loaded (Windows PowerShell 5.1 needs Add-Type).
if (-not ('System.Net.Http.HttpClient' -as [type])) {
    Add-Type -AssemblyName System.Net.Http
}

$client = New-Object System.Net.Http.HttpClient
$client.Timeout = [TimeSpan]::FromHours(4)
$client.DefaultRequestHeaders.UserAgent.ParseAdd('AssetLibraryDownloader/1.0')

function Invoke-Download($item, [string]$destRoot) {
    $final = Join-Path $destRoot $item.path
    $dir = Split-Path -Parent $final
    if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
    $part = $final + '.part'
    $expected = [int64]$item.size

    if ($VerifyOnly) {
        if (Test-FileGood $item $final) { return 'verified' }
        return 'missing-or-bad'
    }

    if (Test-FileGood $item $final) { return 'skipped' }

    if (-not $Force -and (Test-Path -LiteralPath $final)) {
        Remove-Item -LiteralPath $final -Force
    }
    if ($Force -and (Test-Path -LiteralPath $part)) {
        Remove-Item -LiteralPath $part -Force
    }

    $start = [int64]0
    if (Test-Path -LiteralPath $part) {
        $start = (Get-Item -LiteralPath $part).Length
        if ($expected -gt 0 -and $start -ge $expected) {
            # Complete or over-long part file: start again.
            Remove-Item -LiteralPath $part -Force
            $start = 0
        }
    }

    $attempts = 0
    while ($true) {
        $attempts++
        try {
            $req = New-Object System.Net.Http.HttpRequestMessage([System.Net.Http.HttpMethod]::Get, $item.url)
            if ($start -gt 0) {
                [void]$req.Headers.TryAddWithoutValidation('Range', ("bytes={0}-" -f $start))
            }
            $resp = $client.SendAsync($req, [System.Net.Http.HttpCompletionOption]::ResponseHeadersRead).GetAwaiter().GetResult()
            $code = [int]$resp.StatusCode

            if ($code -eq 416 -and $expected -gt 0 -and $start -ge $expected) {
                # Already have all bytes.
                $resp.Dispose()
                break
            }
            if ($code -ne 200 -and $code -ne 206) {
                $resp.Dispose()
                throw ("HTTP {0}" -f $code)
            }

            $append = $false
            if ($code -eq 206 -and $start -gt 0) {
                $append = $true
            } else {
                # Server sent the whole file from byte 0.
                $start = 0
            }

            $stream = $resp.Content.ReadAsStreamAsync().GetAwaiter().GetResult()
            if ($append) {
                $fs = [System.IO.File]::Open($part, [System.IO.FileMode]::Append, [System.IO.FileAccess]::Write, [System.IO.FileShare]::None)
            } else {
                $fs = [System.IO.File]::Create($part)
            }

            $buffer = New-Object byte[] 1048576
            $got = [int64]$start
            $lastPrint = [int64]0
            try {
                while ($true) {
                    $read = $stream.Read($buffer, 0, $buffer.Length)
                    if ($read -le 0) { break }
                    $fs.Write($buffer, 0, $read)
                    $got += $read
                    if (($got - $lastPrint) -ge 16MB) {
                        $lastPrint = $got
                        if ($expected -gt 0) {
                            Write-Host ("      {0} / {1} ({2:N0}%)" -f (Format-Size $got), (Format-Size $expected), (100.0 * $got / $expected))
                        } else {
                            Write-Host ("      {0}" -f (Format-Size $got))
                        }
                    }
                }
            } finally {
                $fs.Close()
                $stream.Dispose()
                $resp.Dispose()
            }
            break
        } catch {
            if ($attempts -ge 4) { throw }
            Write-Host ("      retry {0} after: {1}" -f $attempts, $_.Exception.Message) -ForegroundColor Yellow
            Start-Sleep -Seconds (3 * $attempts)
            if (Test-Path -LiteralPath $part) {
                $start = (Get-Item -LiteralPath $part).Length
            } else {
                $start = 0
            }
        }
    }

    # Size + checksum check.
    $len = (Get-Item -LiteralPath $part).Length
    if ($expected -gt 0 -and $len -ne $expected) {
        Remove-Item -LiteralPath $part -Force
        throw ("Size mismatch for {0}: got {1}, expected {2}" -f $item.path, $len, $expected)
    }
    if ($item.md5) {
        $want = ([string]$item.md5).ToLowerInvariant()
        $gotMd5 = Get-Md5 $part
        if ($gotMd5 -ne $want) {
            Remove-Item -LiteralPath $part -Force
            throw ("MD5 mismatch for {0}: got {1}, expected {2}" -f $item.path, $gotMd5, $want)
        }
    }

    Move-Item -LiteralPath $part -Destination $final -Force
    return 'downloaded'
}

# --- Load manifest --------------------------------------------------------

if (-not (Test-Path -LiteralPath $Manifest)) {
    Write-Error "Manifest not found: $Manifest"
    exit 1
}
$data = Get-Content -LiteralPath $Manifest -Raw -Encoding UTF8 | ConvertFrom-Json
$tier = Get-Tier $BudgetGB
$tierName = $data.levels.PSObject.Properties[[string]$tier].Value.name

# Accept both "-Only hdri,sfx" (array) and "-Only hdri,sfx" passed through -File (one string).
$categories = @()
foreach ($o in $Only) { foreach ($c in ($o -split ',')) { if ($c.Trim()) { $categories += $c.Trim().ToLowerInvariant() } } }

$selected = @()
foreach ($f in $data.files) {
    if ($f.level -ne 0 -and $f.level -ne $tier) { continue }
    if ($categories.Count -gt 0 -and ($categories -notcontains $f.category)) { continue }
    $selected += $f
}

$needBytes = [int64]0
foreach ($f in $selected) { $needBytes += [int64]$f.size }

Write-Host ""
Write-Host ("Asset library: tier {0} ({1}), budget {2} GB" -f $tier, $tierName, $BudgetGB)
Write-Host ("Destination : {0}" -f $Destination)
Write-Host ("Files       : {0}" -f $selected.Count)
Write-Host ("Download    : {0} (cap {1:N2} GB)" -f (Format-Size $needBytes), $BudgetGB)
if ($categories.Count -gt 0) { Write-Host ("Categories  : {0}" -f ($categories -join ', ')) }
Write-Host ""

if ($needBytes -gt ([int64]$BudgetGB * 1GB) -and -not $Force) {
    Write-Error ("This selection needs {0}, above the {1} GB budget. Lower -BudgetGB is not possible below tier 1; use -Only to pick categories or pass -Force." -f (Format-Size $needBytes), $BudgetGB)
    exit 1
}

if ($DryRun) {
    foreach ($f in $selected) {
        Write-Host ("  [{0}] {1}  ({2})" -f $f.category, $f.path, (Format-Size $f.size))
    }
    Write-Host ""
    Write-Host ("Dry run: {0} files, {1}. Nothing was downloaded." -f $selected.Count, (Format-Size $needBytes))
    exit 0
}

# --- Download -------------------------------------------------------------

$ok = 0; $skipped = 0; $bad = 0; $errors = 0
$records = New-Object System.Collections.ArrayList
$i = 0
foreach ($f in $selected) {
    $i++
    $destFile = Join-Path $Destination $f.path
    Write-Host ("[{0}/{1}] {2}" -f $i, $selected.Count, $f.path)
    try {
        $status = Invoke-Download $f $Destination
        if ($status -eq 'downloaded') { $ok++; Write-Host ("      ok ({0})" -f (Format-Size $f.size)) -ForegroundColor Green }
        elseif ($status -eq 'skipped') { $skipped++; Write-Host "      already present, verified" -ForegroundColor DarkGray }
        elseif ($status -eq 'verified') { $ok++ }
        else { $bad++; Write-Host "      MISSING OR BAD" -ForegroundColor Red }

        if ($status -ne 'missing-or-bad') {
            # Unpack ambientCG zips after the size check.
            if ($f.extract -and -not $NoExtract -and -not $VerifyOnly -and (Test-Path -LiteralPath $destFile)) {
                $unzipDir = Join-Path (Split-Path -Parent $destFile) ([System.IO.Path]::GetFileNameWithoutExtension($destFile))
                $marker = Join-Path $unzipDir '.extracted'
                if ($Force -or -not (Test-Path -LiteralPath $marker)) {
                    Write-Host ("      extracting to {0}" -f $unzipDir)
                    if (Test-Path -LiteralPath $unzipDir) { Remove-Item -LiteralPath $unzipDir -Recurse -Force }
                    Expand-Archive -LiteralPath $destFile -DestinationPath $unzipDir -Force
                    Set-Content -LiteralPath $marker -Value (Get-Date).ToString('o') -Encoding ASCII
                }
            }

            $rec = [ordered]@{
                path        = $f.path
                id          = $f.id
                name        = $f.name
                category    = $f.category
                source      = $f.source
                license     = $f.license
                licenseUrl  = $f.licenseUrl
                attribution = $f.attribution
                page        = $f.page
                url         = $f.url
                bytes       = [int64]$f.size
                md5         = $f.md5
                status      = $status
                landedAt    = (Get-Date).ToString('o')
            }
            if ((Test-Path -LiteralPath $destFile) -and -not $VerifyOnly) {
                $rec.sha256 = Get-Sha256 $destFile
            }
            [void]$records.Add([pscustomobject]$rec)
        }
    } catch {
        $errors++
        Write-Host ("      FAILED: {0}" -f $_.Exception.Message) -ForegroundColor Red
    }
}

# --- Landed manifest + license/credit sheet -------------------------------

if (-not $VerifyOnly -and $records.Count -gt 0) {
    $landedPath = Join-Path $Destination '_download-manifest.json'
    # Merge with earlier runs so the landed manifest always lists the whole folder.
    $merged = [ordered]@{}
    if (Test-Path -LiteralPath $landedPath) {
        try {
            $old = Get-Content -LiteralPath $landedPath -Raw -Encoding UTF8 | ConvertFrom-Json
            foreach ($r in $old.files) { $merged[[string]$r.path] = $r }
        } catch { $merged = [ordered]@{} }
    }
    foreach ($r in $records) { $merged[[string]$r.path] = $r }
    $allRecords = @($merged.Values)
    $landed = [ordered]@{
        library     = 'Cameron free asset library'
        tier        = $tier
        tierName    = $tierName
        budgetGB    = $BudgetGB
        completedAt = (Get-Date).ToString('o')
        totalBytes  = ($allRecords | Measure-Object -Property bytes -Sum).Sum
        files       = $allRecords
    }
    $landed | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $landedPath -Encoding UTF8

    $credits = New-Object System.Collections.ArrayList
    [void]$credits.Add('Cameron free asset library - licenses and credits')
    [void]$credits.Add('Generated ' + (Get-Date).ToString('yyyy-MM-dd HH:mm'))
    [void]$credits.Add('')
    [void]$credits.Add('Licenses by source:')
    foreach ($p in $data.licenses.PSObject.Properties) {
        $l = $p.Value
        [void]$credits.Add(("  {0}: {1} - {2}" -f $p.Name, $l.name, $l.url))
        [void]$credits.Add(("      attribution: {0}" -f $l.attribution))
    }
    [void]$credits.Add('')
    [void]$credits.Add('Credit lines you must publish (CC BY 4.0 music):')
    foreach ($r in $allRecords) {
        if ($r.source -eq 'incompetech') { [void]$credits.Add('  ' + $r.attribution) }
    }
    [void]$credits.Add('')
    [void]$credits.Add('File list is in _download-manifest.json in this folder.')
    $credits | Set-Content -LiteralPath (Join-Path $Destination 'LICENSES.txt') -Encoding UTF8
}

Write-Host ""
Write-Host ("Done. downloaded/ok: {0}, already present: {1}, missing/bad: {2}, failed: {3}" -f $ok, $skipped, $bad, $errors)
if ($bad -gt 0 -or $errors -gt 0) { exit 1 }
exit 0
