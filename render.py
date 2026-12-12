import asyncio
import os
import subprocess
from pathlib import Path

import edge_tts
from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
OUT = Path("output")
FRAMES = OUT / "frames"
OUT.mkdir(exist_ok=True)
FRAMES.mkdir(exist_ok=True)

# Short, historically grounded comparison. This is not a literal contest.
SCENES = [
    ("TWO LEGENDS. TWO DIFFERENT WORLDS.", "One shaped a language. One helped shape a nation.", "INTRO"),
    ("EZHUTHACHAN", "The father of modern Malayalam literature. His writing helped make Malayalam more accessible and influential.", "LITERATURE"),
    ("HUSS HUSS!", "Centuries later, across the ocean… a revolution was brewing.", "TRANSITION"),
    ("GEORGE WASHINGTON", "A commander in the American Revolution — and later, the first president of the United States.", "LEADERSHIP"),
    ("WORDS vs. REVOLUTION", "Ezhuthachan's legacy lives through language and literature. Washington's legacy lives through American history.", "LEGACY"),
    ("WHO WINS THIS EDITION?", "Team Ezhuthachan for cultural impact, or Team Washington for political leadership? Comment A or B!", "VOTE"),
]

def font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def wrap(draw, text, fnt, max_width):
    words, lines, line = text.split(), [], ""
    for word in words:
        trial = (line + " " + word).strip()
        if draw.textbbox((0, 0), trial, font=fnt)[2] <= max_width:
            line = trial
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines

def draw_block_person(draw, x, y, robe=False):
    # Original geometric game-avatar illustration; no game assets used.
    skin = (190, 133, 91)
    cloth = (44, 105, 170) if not robe else (126, 74, 47)
    draw.rectangle((x-65, y-180, x+65, y-50), fill=skin, outline=(20, 20, 30), width=8)
    draw.rectangle((x-82, y-45, x+82, y+175), fill=cloth, outline=(20, 20, 30), width=8)
    draw.rectangle((x-75, y+175, x-12, y+330), fill=(35, 39, 52), outline=(20, 20, 30), width=8)
    draw.rectangle((x+12, y+175, x+75, y+330), fill=(35, 39, 52), outline=(20, 20, 30), width=8)
    draw.rectangle((x-48, y-145, x-20, y-115), fill=(20, 20, 20))
    draw.rectangle((x+20, y-145, x+48, y-115), fill=(20, 20, 20))
    if robe:
        draw.rectangle((x-80, y-205, x+80, y-180), fill=(230, 220, 195), outline=(20,20,30), width=6)
    else:
        draw.rectangle((x-78, y-210, x+78, y-185), fill=(30, 30, 40), outline=(20,20,30), width=6)

def make_frame(index, title, body, tag):
    img = Image.new("RGB", (W, H), (12, 17, 35))
    d = ImageDraw.Draw(img)
    # Simple neon-style bands and pixel blocks.
    d.rectangle((0, 0, W, 30), fill=(20, 210, 190))
    d.rectangle((0, H-30, W, H), fill=(20, 210, 190))
    for i in range(12):
        xx = (i * 137 + index * 71) % W
        yy = (i * 211 + 120) % H
        d.rectangle((xx, yy, xx+28, yy+28), fill=(24, 37, 66))
    d.rounded_rectangle((65, 100, W-65, 230), radius=28, fill=(25, 37, 67), outline=(20,210,190), width=5)
    d.text((W//2, 165), tag, font=font(38, True), fill=(80, 240, 220), anchor="mm")

    # Two different stylized block figures, swapped in focus by scene.
    if index in (1, 4):
        draw_block_person(d, W//2, 620, True)
    elif index in (3,):
        draw_block_person(d, W//2, 620, False)
    elif index == 0:
        draw_block_person(d, 340, 620, True)
        draw_block_person(d, 740, 620, False)
    elif index == 5:
        draw_block_person(d, 340, 620, True)
        draw_block_person(d, 740, 620, False)
    else:
        draw_block_person(d, W//2, 620, False)

    title_font = font(76 if len(title) < 20 else 58, True)
    title_lines = wrap(d, title, title_font, W-120)
    y = 1080
    for line in title_lines:
        d.text((W//2, y), line, font=title_font, fill=(255, 221, 92), anchor="mm", stroke_width=2, stroke_fill=(0,0,0))
        y += 95

    body_font = font(42, False)
    body_lines = wrap(d, body, body_font, W-150)
    y += 55
    for line in body_lines:
        d.text((W//2, y), line, font=body_font, fill=(245, 247, 255), anchor="mm")
        y += 62

    d.text((W//2, 1780), "A or B?  •  FOLLOW FOR MORE", font=font(30, True), fill=(80, 240, 220), anchor="mm")
    path = FRAMES / f"scene_{index:02d}.png"
    img.save(path)
    return path

async def make_voice(text, output_file):
    communicate = edge_tts.Communicate(text, "en-US-GuyNeural", rate="+12%", pitch="+2Hz")
    await communicate.save(str(output_file))

def run(cmd):
    subprocess.run(cmd, check=True)

def main():
    narration = (
        "Two legends. Two different worlds. One shaped a language. One helped shape a nation. "
        "Ezhuthachan. Remembered as the father of modern Malayalam literature. His writing helped make Malayalam more accessible and influential. "
        "Huss huss! Centuries later, across the ocean, a revolution was brewing. "
        "George Washington. A commander in the American Revolution, and later the first president of the United States. "
        "Words versus revolution. Ezhuthachan's legacy lives through language and literature. Washington's legacy lives through American history. "
        "Who wins this edition? Team Ezhuthachan for cultural impact, or Team Washington for political leadership? Comment A or B!"
    )
    audio = OUT / "narration.mp3"
    asyncio.run(make_voice(narration, audio))

    frames = []
    for i, (title, body, tag) in enumerate(SCENES):
        frames.append(make_frame(i, title, body, tag))

    # 6 still scenes timed evenly to the generated narration.
    concat = OUT / "frames.txt"
    with concat.open("w", encoding="utf-8") as f:
        for p in frames:
            f.write(f"file '{p.resolve()}'\n")
            f.write("duration 8.0\n")
        f.write(f"file '{frames[-1].resolve()}'\n")

    target = OUT / "ezhuthachan-vs-washington.mp4"
    run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-i", str(audio), "-vf", "scale=1080:1920,format=yuv420p",
        "-c:v", "libx264", "-preset", "medium", "-r", "30",
        "-c:a", "aac", "-b:a", "192k", "-shortest", str(target)
    ])
    print(f"Created {target}")

if __name__ == "__main__":
    main()
