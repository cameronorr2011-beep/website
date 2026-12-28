#!/usr/bin/env bash
# Shallow-clone every skill/tool repo listed in AGENTS.md section 13.
set -u
ROOT="$(cd "$(dirname "$0")" && pwd)"
DEST="$ROOT/skills"
mkdir -p "$DEST"
REPOS=(
OpenMontageInc/OpenMontage
Vincentwei1021/video-shotcraft
JuneYaooo/rea-video
doorlessai/explainer-video
arjun988/blender-skills
EL4CTEO/blender-skills
agmmnn/awesome-blender
coreyhaines31/marketingskills
AgriciDaniel/claude-seo
AgriciDaniel/claude-blog
nowork-studio/notfair-plugin
everyinfra/seo-skills
feichanggege/ecommerce-visual-copywriting-skill
nexscope-ai/eCommerce-Skills
xjli360/sealeap-ecommerce-skills
bitjaru/styleseed
JCodesMore/ai-website-cloner-template
BioTender-max/awesome-bio-agent-skills
mvanhorn/last30days-skill
WenyuChiou/ai-research-skills
O0000-code/paper-search-pro
sickn33/agentic-awesome-skills
ComposioHQ/awesome-claude-skills
petrkindlmann/qa-skills
proffesor-for-testing/agentic-qe
naodeng/awesome-qa-skills
vercel-labs/agent-browser
jackwener/OpenCLI
citrolabs/ego-lite
agent-sh/agnix
itsthecsguy/ratchet
sno-ai/mda
affaan-m/ECC
ruvnet/ruflo
ACE-Music/ACE-Step-1.5
0xShug0/audio.cpp
HeartMuLa/heartlib
)
clone_one() {
  local repo="$1" name="${1//\//__}"
  local dir="$DEST/$name"
  if [ -d "$dir/.git" ]; then echo "SKIP $repo already cloned"; return; fi
  if timeout 280 git clone --depth 1 -q "https://github.com/$repo.git" "$dir" >/dev/null 2>"$ROOT/logs/clone-$name.err"; then
    local n=$(find "$dir" -iname 'SKILL.md' 2>/dev/null | wc -l)
    echo "OK $repo skills=$n size=$(du -sh "$dir" | cut -f1)"
  else
    echo "FAIL $repo $(tail -1 "$ROOT/logs/clone-$name.err" 2>/dev/null)"
  fi
}
export -f clone_one
export DEST ROOT
printf '%s\n' "${REPOS[@]}" | xargs -P 6 -I{} bash -c 'clone_one "$@"' _ {}
