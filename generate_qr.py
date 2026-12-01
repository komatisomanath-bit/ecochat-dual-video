#!/usr/bin/env python3
"""
Generates a White & Botanical Green Mobile QR Poster Card for EcoChat Multi-AI Video Studio.
"""

import qrcode
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

APP_DIR = Path("E:/AI_Studio/projects/bio_chatgpt_video_app")
URL_FILE = APP_DIR / "mobile_url.txt"
OUTPUT_PNG = APP_DIR / "ecochat_mobile_qr.png"

if URL_FILE.exists():
    target_url = URL_FILE.read_text(encoding="utf-8").strip()
else:
    target_url = "http://localhost:5200"

WIDTH, HEIGHT = 900, 1200
card = Image.new("RGB", (WIDTH, HEIGHT), (250, 253, 251))
draw = ImageDraw.Draw(card)

# Subtle mint grid
for y in range(0, HEIGHT, 45):
    draw.line([(0, y), (WIDTH, y)], fill=(236, 250, 242), width=1)
for x in range(0, WIDTH, 45):
    draw.line([(x, 0), (x, HEIGHT)], fill=(236, 250, 242), width=1)

# Clean white inner panel with emerald borders
draw.rounded_rectangle([(35, 35), (WIDTH - 35, HEIGHT - 35)], radius=36, fill=(255, 255, 255), outline=(16, 185, 129), width=5)
draw.rounded_rectangle([(48, 48), (WIDTH - 48, HEIGHT - 48)], radius=28, outline=(167, 243, 208), width=2)

try:
    font_badge = ImageFont.truetype("arialbd.ttf", 24)
    font_title = ImageFont.truetype("arialbd.ttf", 48)
    font_sub = ImageFont.truetype("arial.ttf", 25)
    font_scan = ImageFont.truetype("arialbd.ttf", 34)
    font_url = ImageFont.truetype("arial.ttf", 20)
    font_feat = ImageFont.truetype("arialbd.ttf", 21)
except Exception:
    font_badge = font_title = font_sub = font_scan = font_url = font_feat = ImageFont.load_default()

# Header Pill
draw.rounded_rectangle([(WIDTH//2 - 260, 75), (WIDTH//2 + 260, 128)], radius=14, fill=(236, 253, 245), outline=(16, 185, 129), width=2)
draw.text((WIDTH//2, 102), "🌿 100% BIO-GREEN MULTI-AI STUDIO", fill=(5, 150, 105), font=font_badge, anchor="mm")

# Title
draw.text((WIDTH//2, 185), "EcoChat Mobile", fill=(6, 78, 59), font=font_title, anchor="mm")
draw.text((WIDTH//2, 235), "Your Multi-AI Research & 1080p Video Answers", fill=(4, 120, 87), font=font_sub, anchor="mm")

# QR Code
qr = qrcode.QRCode(
    version=1,
    error_correction=qrcode.constants.ERROR_CORRECT_M,
    box_size=11,
    border=3,
)
qr.add_data(target_url)
qr.make(fit=True)
qr_img = qr.make_image(fill_color="#064e3b", back_color="#ffffff").convert("RGB")

qr_size = 460
qr_img = qr_img.resize((qr_size, qr_size), Image.Resampling.LANCZOS)
qr_x = (WIDTH - qr_size) // 2
qr_y = 290

draw.rounded_rectangle([(qr_x - 16, qr_y - 16), (qr_x + qr_size + 16, qr_y + qr_size + 16)], radius=24, fill=(255, 255, 255), outline=(16, 185, 129), width=4)
card.paste(qr_img, (qr_x, qr_y))

# Scan Call to Action
draw.text((WIDTH//2, 810), "📱 SCAN WITH YOUR PHONE CAMERA", fill=(5, 150, 105), font=font_scan, anchor="mm")
draw.text((WIDTH//2, 855), "Works on 4G / 5G / Wi-Fi on any smartphone", fill=(51, 65, 85), font=font_sub, anchor="mm")

# URL Box
draw.rounded_rectangle([(70, 895), (WIDTH - 70, 955)], radius=14, fill=(236, 253, 245), outline=(167, 243, 208), width=2)
draw.text((WIDTH//2, 925), target_url[:65], fill=(6, 78, 59), font=font_url, anchor="mm")

# Bottom Pills
pills = [
    ("🎥 1080p HD Videos", 170),
    ("🔬 424 AI Council", WIDTH//2),
    ("🌿 White & Green UI", WIDTH - 170)
]
for text, x in pills:
    draw.rounded_rectangle([(x - 125, 1005), (x + 125, 1058)], radius=14, fill=(236, 253, 245), outline=(16, 185, 129), width=2)
    draw.text((x, 1031), text, fill=(6, 78, 59), font=font_feat, anchor="mm")

draw.text((WIDTH//2, 1120), "Automated Daily 9 AM to 7 PM • Compare Against Your ChatGPT", fill=(4, 120, 87), font=font_sub, anchor="mm")

card.save(OUTPUT_PNG)
print(f"[✓] Generated White & Green QR card: {OUTPUT_PNG}")
