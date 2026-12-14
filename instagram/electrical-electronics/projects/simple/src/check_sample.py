"""프로젝트 폴더에서 python src/check_sample.py [출력 폴더] [원고 JSON]으로 검증합니다."""

import argparse
from pathlib import Path

import imageio_ffmpeg
from PIL import Image

from produce import ROOT, SECONDS, read_story


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", default=ROOT / "examples/led-resistor")
    parser.add_argument("story", type=Path, nargs="?", default=ROOT / "stories/led-resistor.json")
    args = parser.parse_args()
    story = read_story(args.story)
    count = len(story["slides"])
    assert len(list(args.output.glob("feed-*.png"))) == count
    for index in range(1, count + 1):
        with Image.open(args.output / f"feed-{index:02}.png") as card:
            assert card.size == (1080, 1350)
            card.verify()
    video = str(args.output / "reel.mp4")
    frames = imageio_ffmpeg.read_frames(video)
    try:
        metadata = next(frames)
        assert metadata["size"] == (1080, 1920) and metadata["codec"] == "h264"
        assert metadata["fps"] == 30
    finally:
        frames.close()
    frame_count, _ = imageio_ffmpeg.count_frames_and_secs(video)
    assert frame_count == count * SECONDS * 30, frame_count
    caption = (args.output / "caption.txt").read_text(encoding="utf-8")
    assert story["caption"] in caption and story["source"] in caption
    assert all("#" + tag.lstrip("#") in caption for tag in story["tags"])
    print(f"OK: {count} cards, {frame_count} video frames, caption")
