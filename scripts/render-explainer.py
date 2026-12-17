#!/usr/bin/env python3
"""Render Sky4All's family-friendly explainer film (MP4 + GIF).

Combines visual patterns from the starred explainer/motion repositories:
- Dark canvas + chapter progress bar + clear subtitles (anything2explainer)
- Card callouts & kinetic typography (vox-director / motion-skills)
- Procedural beat-synced wave & merge visuals (animate / explainer-video)
- Warm ambient chord progression (ECHO / huashu-motion)
"""

import math
import os
import subprocess
import wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
FPS = 30
DURATION = 32.0
TOTAL_FRAMES = int(W and FPS * DURATION)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"

BG = (10, 14, 24)
SURFACE = (20, 27, 45)
SURFACE_HI = (28, 38, 64)
BORDER = (46, 62, 102)
BLUE = (59, 130, 246)
CYAN = (34, 211, 238)
PURPLE = (168, 85, 247)
GREEN = (34, 197, 94)
AMBER = (245, 158, 11)
WHITE = (245, 248, 255)
MUTED = (156, 169, 196)

CHAPTERS = [
    (
        0.0,
        5.0,
        "01 · THE CAUSE",
        "Why I Built Sky4All",
        "Computers shouldn't feel complicated for my family or anyone else.",
    ),
    (
        5.0,
        10.5,
        "02 · THE ORIGIN",
        "OpenAI Skydive + OpenSky",
        "I merged the vision of OpenAI Skydive with the open-source power of OpenSky.",
    ),
    (
        10.5,
        16.5,
        "03 · WHAT I ADDED",
        "Built for Real Everyday Use",
        "Added Android APK, Turbo Mode (no constant popups), and continuous voice.",
    ),
    (
        16.5,
        22.0,
        "04 · HOW IT WORKS",
        "Speak. See. Act.",
        "Powered by Gemini Live, ChatGPT, or 100% offline Ollama + Whisper.",
    ),
    (
        22.0,
        27.0,
        "05 · PRIVACY & FREEDOM",
        "Your Computer, Your Rules",
        "MIT open-source code. Run in the cloud or completely offline on your PC.",
    ),
    (
        27.0,
        32.0,
        "06 · READY TO USE",
        "Sky4All is Ready",
        "Made for my family, friends, and everyone. — N. Akshit Vinay",
    ),
]


def ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def font(path, size):
    return ImageFont.truetype(path, size)


F_TAG = font(FONT_MONO, 18)
F_TITLE = font(FONT_BOLD, 54)
F_SUB = font(FONT_REG, 24)
F_CARD_T = font(FONT_BOLD, 24)
F_CARD_B = font(FONT_REG, 18)
F_PILL = font(FONT_BOLD, 20)
F_CH = font(FONT_MONO, 14)


def round_rect(draw, box, r, fill, outline=None, width=2):
    draw.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=width)


def center_text(draw, y, text, fnt, fill):
    bbox = draw.textbbox((0, 0), text, font=fnt)
    tw = bbox[2] - bbox[0]
    draw.text(((W - tw) // 2, y), text, font=fnt, fill=fill)


def draw_background(img, t):
    draw = ImageDraw.Draw(img)
    # Subtle tech grid
    for gx in range(0, W, 64):
        draw.line([(gx, 0), (gx, H)], fill=(17, 23, 38), width=1)
    for gy in range(0, H, 64):
        draw.line([(0, gy), (W, gy)], fill=(17, 23, 38), width=1)

    # Ambient moving glow rings
    cx1 = int(W * 0.25 + math.sin(t * 0.4) * 60)
    cy1 = int(H * 0.35 + math.cos(t * 0.3) * 40)
    cx2 = int(W * 0.75 + math.cos(t * 0.35) * 60)
    cy2 = int(H * 0.55 + math.sin(t * 0.45) * 40)
    draw.ellipse([cx1 - 180, cy1 - 180, cx1 + 180, cy1 + 180], outline=(24, 48, 88), width=2)
    draw.ellipse([cx2 - 150, cy2 - 150, cx2 + 150, cy2 + 150], outline=(48, 28, 82), width=2)
    return draw


def draw_chapter_visual(draw, idx, local_t, t):
    p = ease_out(local_t / 0.7)
    y_off = int((1.0 - p) * 28)

    if idx == 0:
        # Animated voice waveform + friendly prompt card
        card = [240, 290 + y_off, 1040, 500 + y_off]
        round_rect(draw, card, 22, SURFACE, BORDER, 2)
        center_text(draw, 322 + y_off, '"Open my browser and play my favorite music."', F_CARD_T, CYAN)
        bars = 28
        bw = 12
        gap = 12
        start_x = (W - (bars * (bw + gap) - gap)) // 2
        for i in range(bars):
            amp = 14 + 34 * abs(math.sin(t * 5.2 + i * 0.45)) * (0.4 + 0.6 * math.sin(i / bars * math.pi))
            bx = start_x + i * (bw + gap)
            by = 425 + y_off
            col = BLUE if i % 2 == 0 else CYAN
            round_rect(draw, [bx, int(by - amp), bx + bw, int(by + amp)], 6, col)

    elif idx == 1:
        # OpenAI Skydive + OpenSky -> Sky4All merge diagram
        left = [130, 305 + y_off, 470, 485 + y_off]
        right = [810, 305 + y_off, 1150, 485 + y_off]
        mid = [500, 305 + y_off, 780, 485 + y_off]
        round_rect(draw, left, 20, SURFACE, PURPLE, 2)
        draw.text((165, 345 + y_off), "OpenAI Skydive", font=F_CARD_T, fill=WHITE)
        draw.text((165, 390 + y_off), "Voice-first desktop", font=F_CARD_B, fill=MUTED)
        draw.text((165, 420 + y_off), "agent inspiration", font=F_CARD_B, fill=MUTED)

        round_rect(draw, right, 20, SURFACE, CYAN, 2)
        draw.text((845, 345 + y_off), "OpenSky", font=F_CARD_T, fill=WHITE)
        draw.text((845, 390 + y_off), "Open-source foundation", font=F_CARD_B, fill=MUTED)
        draw.text((845, 420 + y_off), "by saadkamal", font=F_CARD_B, fill=MUTED)

        # Animated merge pulse
        pulse = 0.5 + 0.5 * math.sin(t * 4.0)
        draw.line([(470, 395 + y_off), (500, 395 + y_off)], fill=PURPLE, width=4)
        draw.line([(780, 395 + y_off), (810, 395 + y_off)], fill=CYAN, width=4)
        round_rect(draw, mid, 24, SURFACE_HI, BLUE, 3)
        center_text(draw, 355 + y_off, "SKY4ALL", font(FONT_BOLD, 34), WHITE)
        center_text(draw, 410 + y_off, "v0.8.0 · Merged", F_PILL, GREEN if pulse > 0.5 else CYAN)

    elif idx == 2:
        # 4 platforms + Turbo Mode
        platforms = [
            ("macOS", "Apple Silicon", BLUE),
            ("Windows", "Signed x64", CYAN),
            ("Linux", "X11 / Wayland", GREEN),
            ("Android", "APK App", PURPLE),
        ]
        cw, ch, gap = 230, 125, 26
        sx = (W - (4 * cw + 3 * gap)) // 2
        for i, (name, sub, col) in enumerate(platforms):
            x1 = sx + i * (cw + gap)
            y1 = 290 + y_off
            round_rect(draw, [x1, y1, x1 + cw, y1 + ch], 18, SURFACE, col, 2)
            draw.text((x1 + 24, y1 + 28), name, font=F_CARD_T, fill=WHITE)
            draw.text((x1 + 24, y1 + 68), sub, font=F_CARD_B, fill=MUTED)

        badge = [320, 442 + y_off, 960, 502 + y_off]
        round_rect(draw, badge, 30, (22, 48, 36), GREEN, 2)
        center_text(draw, 459 + y_off, "TURBO MODE: Never Asks · Continuous Mic", F_PILL, GREEN)

    elif idx == 3:
        # 3-step pipeline: Speak -> See -> Act
        steps = [
            ("1. Speak or Type", "Gemini Live / Whisper", BLUE),
            ("2. AI Sees Screen", "Finds exact buttons", PURPLE),
            ("3. Acts Instantly", "Clicks, scrolls & types", GREEN),
        ]
        cw, ch, gap = 310, 165, 45
        sx = (W - (3 * cw + 2 * gap)) // 2
        active = int(local_t / 1.8) % 3
        for i, (st, sb, col) in enumerate(steps):
            x1 = sx + i * (cw + gap)
            y1 = 315 + y_off
            fill = SURFACE_HI if i == active else SURFACE
            round_rect(draw, [x1, y1, x1 + cw, y1 + ch], 20, fill, col, 3 if i == active else 1)
            draw.text((x1 + 26, y1 + 42), st, font=F_CARD_T, fill=WHITE)
            draw.text((x1 + 26, y1 + 90), sb, font=F_CARD_B, fill=MUTED)
            if i < 2:
                ax = x1 + cw + 8
                ay = y1 + ch // 2
                draw.line([(ax, ay), (ax + gap - 16, ay)], fill=CYAN, width=3)

    elif idx == 4:
        # Privacy & Freedom: Cloud vs Offline
        left = [170, 305 + y_off, 610, 495 + y_off]
        right = [670, 305 + y_off, 1110, 495 + y_off]
        round_rect(draw, left, 20, SURFACE, BLUE, 2)
        draw.text((205, 342 + y_off), "Cloud Speed", font=F_CARD_T, fill=WHITE)
        draw.text((205, 388 + y_off), "• Gemini Live Audio + Screen", font=F_CARD_B, fill=MUTED)
        draw.text((205, 422 + y_off), "• ChatGPT via Codex", font=F_CARD_B, fill=MUTED)

        round_rect(draw, right, 20, SURFACE, GREEN, 2)
        draw.text((705, 342 + y_off), "100% Offline Privacy", font=F_CARD_T, fill=WHITE)
        draw.text((705, 388 + y_off), "• Local Ollama Vision", font=F_CARD_B, fill=MUTED)
        draw.text((705, 422 + y_off), "• Local Whisper Speech", font=F_CARD_B, fill=MUTED)

    else:
        # Finale card
        box = [220, 295 + y_off, 1060, 495 + y_off]
        round_rect(draw, box, 26, SURFACE_HI, BLUE, 3)
        center_text(draw, 332 + y_off, "github.com/virahitvin8/sky4all", font(FONT_BOLD, 34), CYAN)
        center_text(draw, 392 + y_off, "Free · Open Source (MIT) · Desktop & Android", F_CARD_T, WHITE)
        center_text(draw, 438 + y_off, "Built with love for family & everyone", F_CARD_B, GREEN)


def draw_chrome(draw, idx, t):
    start, end, tag, title, subtitle = CHAPTERS[idx]
    local_t = t - start

    # Tag pill
    round_rect(draw, [W // 2 - 140, 44, W // 2 + 140, 82], 19, SURFACE, BORDER, 1)
    center_text(draw, 53, tag, F_TAG, CYAN)

    # Title
    center_text(draw, 108, title, F_TITLE, WHITE)

    # Chapter visual
    draw_chapter_visual(draw, idx, local_t, t)

    # Subtitle bar (anything2explainer style)
    round_rect(draw, [110, 550, W - 110, 622], 14, (14, 19, 32), BORDER, 1)
    center_text(draw, 572, subtitle, F_SUB, WHITE)

    # Chapter progress bar at very bottom
    bar_y = 656
    bar_h = 8
    total_w = W - 160
    seg_gap = 10
    seg_w = (total_w - seg_gap * (len(CHAPTERS) - 1)) // len(CHAPTERS)
    x0 = 80
    for i, (cs, ce, *_rest) in enumerate(CHAPTERS):
        sx = x0 + i * (seg_w + seg_gap)
        round_rect(draw, [sx, bar_y, sx + seg_w, bar_y + bar_h], 4, (30, 40, 65), None, 0)
        if t >= ce:
            prog = 1.0
        elif t <= cs:
            prog = 0.0
        else:
            prog = (t - cs) / (ce - cs)
        if prog > 0:
            pw = max(6, int(seg_w * prog))
            round_rect(draw, [sx, bar_y, sx + pw, bar_y + bar_h], 4, BLUE if i == idx else CYAN, None, 0)
        label = f"0{i + 1}"
        draw.text((sx + 2, bar_y + 16), label, font=F_CH, fill=WHITE if i == idx else MUTED)


def make_audio(wav_path):
    sr = 44100
    n = int(sr * DURATION)
    tt = np.linspace(0, DURATION, n, endpoint=False)
    # Warm ambient Cmaj7 -> Fmaj7 -> G6 -> Am7 progression (8s cycle)
    chords = [
        [261.63, 329.63, 392.00, 493.88],
        [174.61, 220.00, 261.63, 329.63],
        [196.00, 246.94, 293.66, 329.63],
        [220.00, 261.63, 329.63, 392.00],
    ]
    sig = np.zeros(n, dtype=np.float64)
    for idx in range(int(DURATION // 4)):
        t0, t1 = idx * 4.0, min(DURATION, (idx + 1) * 4.0)
        mask = (tt >= t0) & (tt < t1)
        lt = tt[mask] - t0
        env = np.sin(np.pi * lt / (t1 - t0)) ** 0.6
        chord = chords[idx % len(chords)]
        pad = sum(np.sin(2 * np.pi * f * tt[mask]) for f in chord) / len(chord)
        sig[mask] += 0.22 * env * pad

    # Gentle fade in/out
    fade = int(sr * 1.2)
    sig[:fade] *= np.linspace(0, 1, fade)
    sig[-fade:] *= np.linspace(1, 0, fade)
    pcm = (np.clip(sig, -1.0, 1.0) * 32767).astype(np.int16)
    with wave.open(wav_path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out_dir = os.path.join(root, "docs", "demo")
    os.makedirs(out_dir, exist_ok=True)
    mp4_path = os.path.join(out_dir, "sky4all-story.mp4")
    gif_path = os.path.join(out_dir, "sky4all-story.gif")
    wav_path = os.path.join(out_dir, "_sky4all_audio.wav")

    make_audio(wav_path)

    cmd = [
        "ffmpeg",
        "-y",
        "-f",
        "rawvideo",
        "-vcodec",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{W}x{H}",
        "-r",
        str(FPS),
        "-i",
        "-",
        "-i",
        wav_path,
        "-c:v",
        "libx264",
        "-preset",
        "medium",
        "-crf",
        "20",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "128k",
        "-shortest",
        mp4_path,
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for frame_idx in range(TOTAL_FRAMES):
        t = frame_idx / FPS
        ch_idx = 0
        for i, (cs, ce, *_rest) in enumerate(CHAPTERS):
            if cs <= t < ce:
                ch_idx = i
                break
        else:
            ch_idx = len(CHAPTERS) - 1
        img = Image.new("RGB", (W, H), BG)
        draw = draw_background(img, t)
        draw_chrome(draw, ch_idx, t)
        proc.stdin.write(img.tobytes())

    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        raise RuntimeError(f"ffmpeg failed with exit code {ret}")
    if os.path.exists(wav_path):
        os.remove(wav_path)

    # Also generate a compact GitHub-friendly GIF preview (640x360 @ 10fps)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            mp4_path,
            "-vf",
            "fps=10,scale=640:-1:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=128[p];[s1][p]paletteuse",
            gif_path,
        ],
        check=True,
    )
    print("Generated:", mp4_path, gif_path)


if __name__ == "__main__":
    main()
