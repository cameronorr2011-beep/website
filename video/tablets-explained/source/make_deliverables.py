#!/usr/bin/env python3
"""Build SRT captions, cover, contact sheet and caption text from the final film + timeline."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "source"
FINAL = ROOT / "tablets-explained.mp4"
TL = json.loads((SRC / "data" / "timeline.json").read_text())
DATA = json.loads((SRC / "data" / "tablets.json").read_text())
FONTS = SRC / "fonts"


def srt_time(t: float) -> str:
    ms = int(round(max(0.0, t) * 1000))
    h, ms = divmod(ms, 3600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_srt() -> None:
    blocks = []
    idx = 1
    for sec in TL["sections"]:
        words = sec["words"]
        i = 0
        while i < len(words):
            cur = []
            chars = 0
            while i < len(words) and len(cur) < 7:
                w = words[i]
                if cur and chars + len(w["text"]) + 1 > 42:
                    break
                cur.append(w)
                chars += len(w["text"]) + 1
                i += 1
            start = cur[0]["start"]
            end = cur[-1]["end"] + 0.12
            if i < len(words):
                end = min(end, words[i]["start"] - 0.02)
            text = " ".join(w["text"] for w in cur)
            # wrap into max 2 lines of ~24 chars
            mid = len(text) // 2
            if len(text) > 26:
                cut = text.rfind(" ", 0, mid + 6)
                if cut > 0:
                    text = text[:cut] + "\n" + text[cut + 1:]
            blocks.append(f"{idx}\n{srt_time(start)} --> {srt_time(end)}\n{text}\n")
            idx += 1
    (ROOT / "captions.srt").write_text("\n".join(blocks), encoding="utf-8")
    print("captions.srt:", idx - 1, "cues")


def extract_frame(t: float, out: Path) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(FINAL), "-frames:v", "1", "-q:v", "2", str(out)], check=True)


def build_sheets() -> None:
    qa = SRC / "qa"
    qa.mkdir(exist_ok=True)
    # cover from the title card
    title_t = TL["cues"]["title"] + 1.3
    cover_tmp = qa / "cover-frame.jpg"
    extract_frame(title_t, cover_tmp)
    Image.open(cover_tmp).convert("RGB").save(ROOT / "cover.jpg", quality=92, optimize=True)
    # 16 frames across the film
    total = TL["total"]
    times = [0.7, 2.4, TL["cues"]["question"] + 0.6, TL["cues"]["date"] + 1.2, TL["cues"]["range"] + 2.6, title_t]
    for sec in TL["sections"]:
        if sec["name"][:2].isdigit() and sec["name"][:2] != "11" and sec["name"][:2] != "12":
            times.append(sec["start"] + min(4.6, sec["dur"] * 0.62))
    times.append(TL["cues"]["kaggle"] + 1.6)
    times.append(TL["sections"][-1]["start"] + 4.2)
    times = sorted(t for t in times if 0 <= t < total)
    frames = []
    for i, t in enumerate(times):
        p = qa / f"sheet-{i:02d}.jpg"
        extract_frame(t, p)
        frames.append((t, Image.open(p).convert("RGB")))
    cols = 6
    tw, th = 360, 640
    rows = (len(frames) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * tw, rows * (th + 44)), (12, 12, 18))
    d = ImageDraw.Draw(sheet)
    f = ImageFont.truetype(str(FONTS / "BarlowCondensed-Bold.ttf"), 26)
    for i, (t, im) in enumerate(frames):
        im2 = im.resize((tw, th), Image.Resampling.LANCZOS)
        x, y = (i % cols) * tw, (i // cols) * (th + 44)
        sheet.paste(im2, (x, y))
        d.text((x + 10, y + th + 6), f"{t:.1f}s", font=f, fill=(255, 255, 255))
    sheet.save(ROOT / "contact-sheet.jpg", quality=88, optimize=True)
    print("cover.jpg + contact-sheet.jpg:", len(frames), "frames")


def build_script_md() -> None:
    lines = []
    lines.append(f"# Tablets, Explained — script\n")
    lines.append(f"**Format:** 1080 × 1920 (9:16), 30 fps, H.264 + AAC  •  **Runtime:** {TL['total']:.1f} s  •  **Prices checked:** {DATA['checked']} (US stores)\n")
    lines.append("**Voice:** free Edge neural voice (`en-US-AndrewNeural`, +30% rate). No presenter on screen.\n")
    names = {
        "00-intro": "Intro — hook, date stamp, price range, title",
        "11-checklist": "How to choose — 5-point checklist",
        "12-outro": "Outro — date reminder, question, follow",
    }
    card_by_num = {c["num"]: c for c in DATA["cards"]}
    for sec in TL["sections"]:
        nm = sec["name"]
        if nm in names:
            head = names[nm]
        else:
            num = int(nm[:2])
            c = card_by_num[num]
            head = f"Number {num} — {c['brand']} {' '.join(c['name'])} — {c['price_text']} — {c['tag']}"
        lines.append(f"\n## {head}\n")
        lines.append(f"`{sec['start']:.2f}s – {sec['end']:.2f}s`\n")
        lines.append(" ".join(w["text"] for w in sec["words"]) + "\n")
        if nm not in names:
            c = card_by_num[int(nm[:2])]
            lines.append(f"- **On-screen card:** {c['price_text']} ({c['price_note']}) · Screen: {c['screen']} ({c['screen_sub']}) · Chip: {c['chip']} ({c['chip_sub']}) · Battery: {c['battery']} ({c['battery_sub']}) · Weight: {c['weight']} ({c['weight_sub']})")
            lines.append(f"- **Best for:** {c['best_for']}")
            lines.append(f"- **Demo:** {c['demo']['label']}")
            lines.append(f"- **Source:** {c['source']}")
    (ROOT / "script.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("script.md written")


if __name__ == "__main__":
    build_srt()
    build_sheets()
    build_script_md()
