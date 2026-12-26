#!/usr/bin/env python3
"""
Generates high-CTR vertical 9:16 (1080x1920) YouTube Shorts thumbnails for Episodes 1–4
using crisp 3D rendered frames + bold Vietnamese viral typography + seamless bottom fade,
then optionally uploads them via YouTube Data API v3 thumbnails().set().
"""
import os
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

STUDIO = Path(r"C:\Users\AN\.gemini\antigravity\scratch\neu-la-ban-studio")

# Bold Windows Vietnamese-safe fonts
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_BLACK = r"C:\Windows\Fonts\arialbd.ttf"

CONFIGS = [
    {
        "ep": "ep01-quay-lai-cap-3",
        "vid": "L-V34SdfNpA",
        "src_frame": "clean_plate_9x16.png",
        "pill": "NẾU LÀ BẠN · TẬP 1",
        "pill_bg": "#FF6B2B",
        "line1": "QUAY LẠI",
        "line2": "THỜI CẤP III?",
        "sub": "BẠN SẼ SỬA ĐIỀU GÌ ĐẦU TIÊN?!",
    },
    {
        "ep": "ep02-chon-toc-do-moi-sang",
        "vid": "BG8AOxIJ7qI",
        "src_frame": "clean_plate_9x16.png",
        "pill": "NẾU LÀ BẠN · TẬP 2",
        "pill_bg": "#FF6B2B",
        "line1": "CHỌN TỐC ĐỘ",
        "line2": "500 KM/H!",
        "sub": "2,9 GIÂY VỀ ĐÍCH · ĐỨNG CHỜ ĐỐI THỦ",
    },
    {
        "ep": "ep03-thanh-pho-cam-ngu",
        "vid": "otIpPyB9PCo",
        "src_frame": "clean_plate_9x16.png",
        "pill": "NẾU LÀ BẠN · TẬP 3",
        "pill_bg": "#DC2626",
        "line1": "CẤM NGỦ",
        "line2": "QUÁ 10 PHÚT!",
        "sub": "NHẮM MẮT = ĐUỔI KHỎI NHÀ NGAY!",
    },
    {
        "ep": "ep04-quay-nguoc-60-giay",
        "vid": "1EHNF6jln9o",
        "src_frame": "clean_plate_9x16.png",
        "pill": "NẾU LÀ BẠN · TẬP 4",
        "pill_bg": "#0284C7",
        "line1": "QUAY NGƯỢC",
        "line2": "60 GIÂY!",
        "sub": "NHƯNG CHỈ ĐƯỢC 1 LẦN MỖI NGÀY...",
    },
]

def draw_text_outline(draw, xy, text, font, fill, outline="#0F172A", stroke=10):
    draw.text(xy, text, font=font, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=outline)

def build_thumb(cfg):
    out_dir = STUDIO / "episodes" / cfg["ep"] / "out"
    src = Image.open(out_dir / cfg["src_frame"]).convert("RGBA")
    W, H = 1080, 1920
    if src.size != (W, H):
        src = src.resize((W, H), Image.Resampling.LANCZOS)

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # Top dark cinematic scrim so huge viral headline pops 100% cleanly (covering smaller original top card)
    for y in range(0, 740):
        t = 1.0 - (y / 740.0)
        alpha = int((t ** 1.35) * 235)
        od.line([(0, y), (W, y)], fill=(10, 15, 32, alpha))

    # Bottom gradient scrim (y=1360 -> 1920) cleanly grounds the Mascot hoodie with zero hard cut-off
    for y in range(1360, H):
        t = (y - 1360) / (H - 1360)
        alpha = int((t ** 0.85) * 255)
        od.line([(0, y), (W, y)], fill=(10, 15, 32, alpha))

    img = Image.alpha_composite(src, overlay)
    draw = ImageDraw.Draw(img)

    f_pill = ImageFont.truetype(FONT_BOLD, 42)
    f_big1 = ImageFont.truetype(FONT_BLACK, 114)
    f_big2 = ImageFont.truetype(FONT_BLACK, 118)
    f_sub  = ImageFont.truetype(FONT_BOLD, 42)

    # Top pill badge
    pill_txt = cfg["pill"]
    pb = draw.textbbox((0, 0), pill_txt, font=f_pill)
    pw, ph = pb[2] - pb[0] + 64, pb[3] - pb[1] + 28
    px0, py0 = (W - pw) // 2, 130
    draw.rounded_rectangle([px0, py0, px0 + pw, py0 + ph], radius=ph // 2, fill=cfg["pill_bg"], outline="#FFFFFF", width=4)
    draw.text((W // 2, py0 + ph // 2 - 2), pill_txt, font=f_pill, fill="#FFFFFF", anchor="mm")

    # Giant 2-line viral headline (readable even at tiny phone grid size!)
    draw_text_outline(draw, (W // 2, 330), cfg["line1"], f_big1, fill="#FFFFFF", outline="#0F172A", stroke=14)
    draw_text_outline(draw, (W // 2, 465), cfg["line2"], f_big2, fill="#FDE047", outline="#0F172A", stroke=15)

    # High-contrast sub-hook pill
    sub_txt = cfg["sub"]
    sb = draw.textbbox((0, 0), sub_txt, font=f_sub)
    sw, sh = min(980, sb[2] - sb[0] + 56), sb[3] - sb[1] + 26
    sx0, sy0 = (W - sw) // 2, 565
    draw.rounded_rectangle([sx0, sy0, sx0 + sw, sy0 + sh], radius=18, fill=(15, 23, 42, 230), outline="#FDE047", width=4)
    draw.text((W // 2, sy0 + sh // 2 - 2), sub_txt, font=f_sub, fill="#FFFFFF", anchor="mm")

    out_jpg = out_dir / "thumbnail_short_9x16.jpg"
    img.convert("RGB").save(out_jpg, "JPEG", quality=92, optimize=True)
    print(f"SAVED {out_jpg} ({out_jpg.stat().st_size // 1024} KB)")
    return out_jpg

for cfg in CONFIGS:
    build_thumb(cfg)
