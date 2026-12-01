#!/usr/bin/env python3
"""
Dual Video Generator (White & Botanical Green Edition):
Generates BOTH:
1. "ChatGPT Video" (from ChatGPT's text answer or OpenAI API)
2. "Multi-AI Video" (from Multi-AI Frontier Research)
"""

import os
import sys
import json
import textwrap
import subprocess
from datetime import datetime
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = os.environ.get("ECOCHAT_DATA_DIR", r"E:\AI_Studio\projects\natural_bristles_research")
VIDEOS_DIR = os.path.join(ROOT_DIR, "videos")
ASSETS_DIR = os.path.join(ROOT_DIR, "auto_assets")
os.makedirs(VIDEOS_DIR, exist_ok=True)
os.makedirs(ASSETS_DIR, exist_ok=True)


def render_slide(badge, title, bullets, caption, accent_rgb, output_png):
    """Renders a crisp 1920x1080 White & Green/Amber slide card."""
    width, height = 1920, 1080
    img = Image.new("RGB", (width, height), (252, 253, 252))
    draw = ImageDraw.Draw(img)

    for y in range(0, height, 60):
        draw.line([(0, y), (width, y)], fill=(238, 248, 243), width=1)
    for x in range(0, width, 60):
        draw.line([(x, 0), (x, height)], fill=(238, 248, 243), width=1)

    draw.rectangle([0, 0, width, 14], fill=accent_rgb)
    draw.rounded_rectangle([70, 55, width - 70, height - 55], radius=28, fill=(255, 255, 255), outline=accent_rgb, width=3)

    try:
        font_badge = ImageFont.truetype("arialbd.ttf" if os.name == "nt" else "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 24)
        font_title = ImageFont.truetype("arialbd.ttf" if os.name == "nt" else "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 44)
        font_bullet = ImageFont.truetype("arial.ttf" if os.name == "nt" else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", 30)
        font_caption = ImageFont.truetype("arialbd.ttf" if os.name == "nt" else "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf", 24)
    except Exception:
        font_badge = font_title = font_bullet = font_caption = ImageFont.load_default()

    draw.rounded_rectangle([120, 95, 760, 148], radius=14, fill=(240, 253, 244), outline=accent_rgb, width=2)
    draw.text((145, 108), badge[:42], fill=accent_rgb, font=font_badge)

    draw.text((120, 180), title[:55], fill=(15, 23, 42), font=font_title)
    draw.line([(120, 248), (width - 120, 248)], fill=(226, 232, 240), width=3)

    y_pos = 290
    for bullet in bullets[:4]:
        wrapped = textwrap.wrap(str(bullet), width=76)
        draw.rounded_rectangle([120, y_pos + 10, 140, y_pos + 30], radius=6, fill=accent_rgb)
        for line in wrapped[:3]:
            draw.text((168, y_pos), line, fill=(30, 41, 59), font=font_bullet)
            y_pos += 42
        y_pos += 28

    draw.rounded_rectangle([120, 910, width - 120, 985], radius=16, fill=(240, 253, 244), outline=accent_rgb, width=2)
    draw.text((150, 934), caption[:95], fill=accent_rgb, font=font_caption)

    img.save(output_png)


def text_to_video(label, query_text, answer_text, voice_name, accent_rgb, file_prefix):
    """Converts any text answer into a 1080p HD explainer video."""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    sentences = [s.strip() for s in answer_text.replace("\n", " ").split(".") if len(s.strip()) > 10]
    if not sentences:
        sentences = [answer_text.strip() or query_text]

    # Split into 3 concise scenes
    chunk_size = max(1, (len(sentences) + 2) // 3)
    chunks = [sentences[i:i + chunk_size] for i in range(0, len(sentences), chunk_size)][:3]
    while len(chunks) < 2:
        chunks.append(chunks[-1])

    clip_files = []
    for idx, ch in enumerate(chunks, start=1):
        spoken = ". ".join(ch) + "."
        png_path = os.path.join(ASSETS_DIR, f"{file_prefix}_{timestamp}_{idx}.png")
        mp3_path = os.path.join(ASSETS_DIR, f"{file_prefix}_{timestamp}_{idx}.mp3")
        clip_path = os.path.join(ASSETS_DIR, f"{file_prefix}_{timestamp}_{idx}.mp4")

        render_slide(
            badge=f"{label} • PART {idx}/{len(chunks)}",
            title=query_text[:52] + ("..." if len(query_text) > 52 else ""),
            bullets=ch,
            caption=f"{label}: Automated Answer Video",
            accent_rgb=accent_rgb,
            output_png=png_path
        )

        try:
            subprocess.run(
                ["edge-tts", "--voice", voice_name, "--text", spoken[:900], "--write-media", mp3_path],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )
        except Exception:
            subprocess.run(
                ["edge-tts", "--voice", "en-US-AvaMultilingualNeural", "--text", spoken[:900], "--write-media", mp3_path],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
            )

        dur_cmd = ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", mp3_path]
        duration = float(subprocess.check_output(dur_cmd).decode().strip()) + 0.6

        ff_cmd = [
            "ffmpeg", "-y", "-loop", "1", "-i", png_path, "-i", mp3_path,
            "-vf", f"zoompan=z='min(zoom+0.0006,1.04)':d={int(duration*25)}:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1920x1080",
            "-c:v", "libx264", "-t", str(duration), "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-shortest", clip_path
        ]
        subprocess.run(ff_cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        clip_files.append(clip_path)

    concat_txt = os.path.join(ASSETS_DIR, f"concat_{file_prefix}_{timestamp}.txt")
    with open(concat_txt, "w", encoding="utf-8") as f:
        for c in clip_files:
            f.write(f"file '{os.path.abspath(c)}'\n")

    out_mp4 = os.path.join(VIDEOS_DIR, f"{file_prefix}_{timestamp}.mp4")
    subprocess.run(
        ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", concat_txt, "-c", "copy", out_mp4],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    return out_mp4


if __name__ == "__main__":
    # CLI test: python dual_video_generator.py "<query>" "<chatgpt_text>" "<multi_ai_text>"
    q = sys.argv[1] if len(sys.argv) > 1 else "Natural toothbrush bristles"
    cg = sys.argv[2] if len(sys.argv) > 2 else "ChatGPT suggests castor oil bio-nylon bristles for softness and durability."
    ma = sys.argv[3] if len(sys.argv) > 3 else "Multi-AI recommends Pineapple Leaf Fiber with enzymatic degumming and ISO 20126 cryogenic tip rounding."
    v1 = text_to_video("CHATGPT VIDEO", q, cg, "en-US-AndrewMultilingualNeural", (13, 148, 136), "chatgpt_video")
    v2 = text_to_video("MULTI-AI VIDEO", q, ma, "en-US-AvaMultilingualNeural", (5, 150, 105), "multiai_video")
    print("CHATGPT_VIDEO:", v1)
    print("MULTIAI_VIDEO:", v2)
