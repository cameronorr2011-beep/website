# Trending-music recon and selection log — 2026-12-30

## 1. Trend sources checked (cloud browser, logged out)

| Source | What it showed | Usable? |
| --- | --- | --- |
| YouTube Music "Trending 20 United States" | CLAVE ESPECIAL "SIETE", Rod Wave "Heaven or Hell", Travis Scott "Burn This Shit Down", holiday/Latin/hip-hop hits | No — all copyrighted commercial recordings, none fits a 2:47 algae-to-crude-oil science film |
| tokchart.com "Trending audios" | Impostor Syndrome, John Mayer "If I Ever Get Around To Living" / "The Heart of Life", "Seasons of Love", Sunset Rollercoaster "Burgundy Red", PREP "Do What You Gotta", One Direction "Night Changes" | No — catalog/pop tracks, copyrighted |
| TikTok Creative Center | Logged-out view shows hashtag trends only; no sound chart | No sound list available |
| charts.youtube.com | Renders blank when logged out | No |
| YouTube Audio Library | Requires a Google login | Not accessed (no login wall bypass) |
| Pixabay Music | HTTP 403 to the cloud browser | Not accessed |

Route taken: licence-clear real recordings — Scott Buckley library (https://www.scottbuckley.com.au/library/), CC BY 4.0,
attribution in the YouTube description; and Kevin MacLeod / Incompetech (CC BY 4.0) as a comparison set.

## 2. Candidates (20 MP3s, downloaded 2026-12-30)

Scott Buckley: Simulacra (234.3 s), Ignis (191.8 s), Aphelion (422.3 s), Starfire (341.0 s), Escape Velocity (270.6 s),
Vanguard (234.6 s), Nightfall (263.4 s), Signal to Noise (353.5 s), Hyperion (251.6 s).
Kevin MacLeod: Mechanolith, Volatile Reaction, Ouroboros, Impact Lento, Exhilarate, Killers, Prelude and Action,
Curse of the Scarab, Five Armies, Black Vortex, Impact Moderato.

## 3. How each candidate was "listened to" (indirect — no ear, no Qwen2-Audio)

- `librosa` structure scan: per-second RMS/onset/spectral centroid, tempo, key estimate, 8-s loudness profile (to find quiet breaks, drops, ends).
- **CLAP** (`laion/larger_clap_music_and_speech`): text–audio fit for 7 music descriptions + 8 mood tags, on the opening 10 s and the loudest 10 s of every track (`music_candidates_clap_ast.log`).
- **AST** (AudioSet): instrument/voice tags for the same windows.
- Targeted window checks at the planned film cut points and beat-grid times (`music_trending_windows.log`).
- CTA window comparison across 17 candidate windows (Aphelion, Starfire, Ignis, Escape Velocity, Simulacra, Vanguard, Hyperion).
- Whisper (base.en) round-trip on the finished mix (`whisper_mix_trending.txt`).

Limits stated plainly: these are models and measurements, not a human listener; nobody heard the mix with ears.

## 4. Decision

| Film (s) | Track | Source window | CLAP fit ("heroic epic orchestral climax" / "triumphant hopeful finale") | Notes |
| --- | --- | --- | --- | --- |
| 0.0–83.7 | Simulacra | 0.00–83.70 | opening 52.6 / 37.0; "hard-hitting dramatic opening" 49.1 | highest "hard-hitting opening" score of all windows; percussive from 0.0 s; tense quiet break 39.5–49.5 (fit "builds tension toward a climax" 43.0, "heroic" drops to 29) sits inside "THE OIL WAS REAL. THE ECONOMICS WERE NOT." and habitat; rebuild from 46–56 (heroic 60.7) through biology |
| 83.3–152.2 | Ignis | 83.66–152.56 | drop 66.9 / 59.5; 96–148 windows 64–69 / 53–59; mood heroic 55–58 | strongest sustained epic fit; drop aligned with the 83.5 s cut; ends near its beat at 152.14 |
| 151.8–167.0 | Starfire | 100.00–115.20 | 100–115: 64.5 / 62.4; mood heroic 56.7, triumphant 51.0, hopeful not top-4 | best "triumphant hopeful uplifting emotional finale" score of the 17 CTA windows (next: Aphelion 330–345 57.6, Ignis 84–94 59.5) + key lift F → F♯; own fade-out 164.0–167.0 |

Rejected: Kevin MacLeod cues (dated synth/electronic character in tags and CLAP fit), Aphelion 352–367 as CTA (56.4 vs Starfire 62.4), Ignis tail 168–183 (mood melancholic 48.9, soft).

Vocal check: CLAP "pop song with singing vocals" stayed between 9.7 and 26.6 for every chosen window (against 50–69 for the epic fits), so the cues read as instrumental; Ignis has a wordless children's choir.
