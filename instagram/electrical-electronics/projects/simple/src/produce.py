import argparse
import json
import os
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
INK = "#132F32"
PAPER = "#F7F4E9"
TEAL = "#00685F"
MINT = "#BFF57A"
SECONDS = 7


def read_story(path):
    story = json.loads(path.read_text(encoding="utf-8-sig"))

    def has_text(value):
        return isinstance(value, str) and bool(value.strip())

    def text_list(value):
        return isinstance(value, list) and bool(value) and all(map(has_text, value))

    if not isinstance(story, dict) or not all(has_text(story.get(k)) for k in ("series", "caption", "source")):
        raise ValueError("series, caption, source에 텍스트를 입력하세요.")
    source = urlsplit(story["source"])
    if source.scheme != "https" or not source.hostname or not text_list(story.get("tags")):
        raise ValueError("HTTPS 출처 주소와 한 개 이상의 해시태그가 필요합니다.")
    slides = story.get("slides")
    if not isinstance(slides, list) or not 2 <= len(slides) <= 10:
        raise ValueError("한 편에 2~10장의 슬라이드를 작성하세요.")
    for i, slide in enumerate(slides, 1):
        if not isinstance(slide, dict) or not all(has_text(slide.get(k)) for k in ("title", "body")):
            raise ValueError(f"{i}번 슬라이드에 title과 body가 필요합니다.")
        for key in ("labels", "values"):
            if not text_list(slide.get(key)) or len(slide[key]) != 2:
                raise ValueError(f"{i}번 슬라이드의 {key}에는 두 항목이 필요합니다.")
    return story


def text_box(draw, text, bounds, font_path, size, color):
    x, y, right, bottom = bounds
    width = right - x
    for points in range(size, max(21, size // 2), -2):
        font = ImageFont.truetype(str(font_path), points)
        lines = []
        for paragraph in text.split("\n"):
            line = ""
            for word in paragraph.split():
                candidate = (line + " " + word).strip()
                if line and draw.textlength(candidate, font=font) > width:
                    lines.append(line)
                    line = word
                else:
                    line = candidate
            lines.append(line)
        wrapped = "\n".join(lines)
        spacing = points // 4
        left, top, r, b = draw.multiline_textbbox((0, 0), wrapped, font=font, spacing=spacing)
        if r - left <= width and b - top <= bottom - y:
            draw.multiline_text((x - left, y - top), wrapped, font=font, fill=color, spacing=spacing)
            return
    raise ValueError(f"텍스트가 영역보다 깁니다. 문구를 줄여 주세요: {text[:45]}")


def render(story, index, height, regular, bold):
    image = Image.new("RGB", (1080, height), PAPER)
    draw = ImageDraw.Draw(image)
    slide = story["slides"][index]
    offset = (height - 1350) // 2

    def box(value, x, y, right, bottom, size, color=INK, heavy=False):
        text_box(draw, value, (x, y + offset, right, bottom + offset),
                 bold if heavy else regular, size, color)

    box(story["series"], 84, 115, 774, 167, 33, TEAL, True)
    box(f"{index + 1:02} / {len(story['slides']):02}", 830, 116, 996, 168, 33, TEAL)
    draw.line((84, 192 + offset, 996, 192 + offset), fill=TEAL, width=3)
    box(slide["title"], 80, 252, 995, 538, 86, heavy=True)

    draw.rounded_rectangle((80, 567 + offset, 1000, 835 + offset), radius=28, fill=INK)
    for col, x in enumerate((126, 594)):
        right = x + 350
        box(slide["labels"][col], x, 620, right, 682, 30, PAPER)
        box(slide["values"][col], x, 705, right, 792, 64, MINT, True)
    draw.line((498, 740 + offset, 548, 740 + offset), fill=MINT, width=4)
    draw.line([(534, 725 + offset), (550, 740 + offset), (534, 755 + offset)], fill=MINT, width=4)

    box(slide["body"], 84, 906, 996, 1179, 46)
    count = len(story["slides"])
    for i in range(count):
        left = 84 + i * 912 // count
        right = 84 + (i + 1) * 912 // count - 7
        draw.rectangle((left, 1230 + offset, right, 1237 + offset), fill=TEAL if i <= index else "#C9D3C9")
    return image


def produce(args):
    story = read_story(args.story)
    output = args.output or ROOT / "build" / f"{args.story.stem}-{datetime.now():%Y%m%d-%H%M%S-%f}"
    if output.exists():
        raise ValueError(f"출력 폴더가 이미 있습니다. 새 경로를 지정하세요: {output}")
    regular = args.font or Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts/malgun.ttf"
    bold = args.bold_font or (regular if args.font else regular.with_name("malgunbd.ttf"))
    if not regular.is_file() or not bold.is_file():
        raise ValueError("한글 글꼴 파일을 --font 옵션으로 지정하세요.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        work = Path(tmp)
        result = work / "result"
        result.mkdir()
        for index in range(len(story["slides"])):
            name = f"{index + 1:02}.png"
            render(story, index, 1350, regular, bold).save(result / f"feed-{name}")
            render(story, index, 1920, regular, bold).save(work / name)
        subprocess.run([
            imageio_ffmpeg.get_ffmpeg_exe(), "-hide_banner", "-loglevel", "error", "-nostdin",
            "-framerate", f"1/{SECONDS}", "-start_number", "1", "-i", str(work / "%02d.png"),
            "-vf", "fps=30", "-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(result / "reel.mp4"),
        ], check=True)
        tags = " ".join("#" + tag.lstrip("#") for tag in story["tags"])
        caption = f"{story['caption']}\n\n참고 자료\n{story['source']}\n\n{tags}\n"
        (result / "caption.txt").write_text(caption, encoding="utf-8")
        result.rename(output)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="전기전자 원고를 인스타그램 피드와 릴스로 제작합니다.")
    parser.add_argument("story", type=Path, help="콘텐츠 원고 JSON")
    parser.add_argument("--output", type=Path, help="새 출력 폴더 경로")
    parser.add_argument("--font", type=Path, help="한글 본문 글꼴 파일")
    parser.add_argument("--bold-font", type=Path, help="한글 제목 글꼴 파일")
    args = parser.parse_args()
    try:
        print(produce(args))
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"제작 실패: {error}\n")
