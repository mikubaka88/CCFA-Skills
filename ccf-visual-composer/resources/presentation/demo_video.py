#!/usr/bin/env python3
"""Compose an offline research demo from local footage, stills or Python-generated frames."""
from __future__ import annotations

import argparse
from contextlib import closing, suppress
from decimal import Decimal
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageDraw, ImageFont, ImageOps


def probe(path, ffprobe="ffprobe"):
    cmd = [ffprobe, "-v", "error", "-protocol_whitelist", "file,pipe", "-show_entries",
           "stream=codec_type,codec_name,width,height,nb_frames,pix_fmt,duration,avg_frame_rate,sample_aspect_ratio:stream_side_data=rotation:format=duration",
           "-of", "json", str(Path(path).resolve())]
    return json.loads(subprocess.run(cmd, check=True, stdout=subprocess.PIPE).stdout)


def encode(frames, output, size, fps, count, *, audio=None, ffmpeg="ffmpeg", ffprobe="ffprobe"):
    """Stream frames to disk once. Verify the temporary movie before replacing the destination."""
    target = Path(output)
    if target.suffix.lower() != ".mp4" or target.is_symlink():
        raise ValueError("use a regular .mp4 destination")
    if len(size) != 2 or any(type(v) is not int or v <= 0 or v % 2 for v in size):
        raise ValueError("width and height must be positive even integers")
    if type(fps) is not int or fps <= 0 or type(count) is not int or count <= 0:
        raise ValueError("provide a positive frame rate and frame count")
    w, h = size
    command = [ffmpeg, "-nostdin", "-loglevel", "error", "-xerror", "-f", "rawvideo",
               "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "pipe:0"]
    if audio:
        if target.resolve() == Path(audio).resolve():
            raise ValueError("output would replace narration")
        command += ["-protocol_whitelist", "file,pipe", "-i", str(Path(audio).resolve()),
                    "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "192k"]
    else:
        command += ["-an"]
    command += ["-c:v", "libx264", "-crf", "17", "-preset", "veryfast", "-pix_fmt", "yuv420p",
                "-movflags", "+faststart", "-map_metadata", "-1"]
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent, prefix=".ccfa-demo-") as tmp:
        movie = Path(tmp) / "checked.mp4"
        with tempfile.TemporaryFile(dir=tmp) as log:
            with subprocess.Popen([*command, str(movie)], stdin=subprocess.PIPE, stderr=log) as proc:
                try:
                    n = 0
                    for n, frame in enumerate(frames, 1):
                        if n > count or frame.size != (w, h) or frame.mode != "RGB":
                            raise ValueError(f"unexpected frame {n} size, mode or count")
                        proc.stdin.write(frame.tobytes())
                    if n != count:
                        raise ValueError(f"expected {count} frames, got {n}")
                except BrokenPipeError:
                    pass
                except BaseException:
                    proc.kill()
                    raise
                finally:
                    # A Windows pipe may still have a buffered tail after cancellation.
                    # Closing it here keeps Popen.__exit__ from hiding the real render error.
                    with suppress(BrokenPipeError):
                        proc.stdin.close()
                if proc.wait():
                    log.seek(0)
                    raise ValueError(log.read().decode(errors="replace")[-1200:])
        info = probe(movie, ffprobe)
        video = [s for s in info["streams"] if s["codec_type"] == "video"]
        sound = [s for s in info["streams"] if s["codec_type"] == "audio"]
        if len(video) != 1 or len(sound) != int(bool(audio)):
            raise ValueError("unexpected video/audio tracks")
        v = video[0]
        fps_num, fps_den = map(int, v["avg_frame_rate"].split("/"))
        if (v["width"], v["height"], v["codec_name"], v["pix_fmt"], int(v["nb_frames"])) != (
                w, h, "h264", "yuv420p", count) or fps_num != fps_den * fps:
            raise ValueError("encoded frame count, rate or format mismatch")
        if abs(float(v["duration"]) - count / fps) > 1 / fps:
            raise ValueError("unexpected video duration")
        if sound and abs(float(sound[0]["duration"]) - count / fps) > max(.1, 1 / fps):
            raise ValueError("match the narration to the timeline before export")
        subprocess.run([ffmpeg, "-nostdin", "-v", "error", "-xerror", "-i", str(movie),
                        "-map", "0", "-f", "null", "-"], check=True)
        os.replace(movie, target)
    return {"size": [w, h], "frames": count, "fps": fps, "seconds": count / fps,
            "audio_tracks": len(sound), "decoded": True}


def _clip(path, start, count, fps, ffmpeg, ffprobe):
    video = next((s for s in probe(path, ffprobe)["streams"] if s["codec_type"] == "video"), None)
    if not video:
        raise ValueError(f"no video in {path.name}")
    size = (video["width"], video["height"])
    rotation = next((item["rotation"] for item in video.get("side_data_list", [])
                     if "rotation" in item), 0)
    if rotation % 90 or video.get("sample_aspect_ratio", "1:1") not in ("1:1", "N/A", "0:1"):
        raise ValueError("normalize rotation and non-square pixels before using this clip")
    if rotation % 180:
        size = size[::-1]
    cmd = [ffmpeg, "-nostdin", "-v", "error", "-xerror", "-ss", str(start),
           "-protocol_whitelist", "file,pipe", "-i", str(path), "-an", "-map", "0:v:0",
           "-vf", f"fps={fps}", "-frames:v", str(count), "-f", "rawvideo", "-pix_fmt", "rgb24", "pipe:1"]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        try:
            for _ in range(count):
                n = size[0] * size[1] * 3
                data = proc.stdout.read(n)
                if len(data) != n:
                    raise ValueError(f"{path.name} ends before the requested cut")
                yield Image.frombytes("RGB", size, data)
            if proc.wait():
                raise ValueError("source video decode failed")
        finally:
            if proc.poll() is None:
                proc.kill()


def _source(shot, count, fps, ffmpeg, ffprobe):
    path = shot["asset"]
    if path.suffix.lower() in (".mp4", ".mov", ".webm", ".mkv"):
        yield from _clip(path, shot.get("start", 0), count, fps, ffmpeg, ffprobe)
    else:
        if "start" in shot:
            raise ValueError("a start time requires a video clip")
        with Image.open(path) as im:
            if getattr(im, "n_frames", 1) != 1:
                raise ValueError("use a video clip for moving assets")
            source = ImageOps.exif_transpose(im).convert("RGBA")
            frame = Image.new("RGB", source.size, "white")
            frame.paste(source, mask=source.getchannel("A"))
        for _ in range(count):
            yield frame

def _seconds(seconds, name):
    if type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds < 0:
        raise ValueError(f"invalid {name}")
    return Decimal(str(seconds))


def _target(shot, size, progress):
    if "focus" not in shot:
        return (0, 0, *size)
    focus = shot["focus"]
    if (not isinstance(focus, list) or len(focus) != 3 or
            any(type(x) not in (int, float) or not math.isfinite(x) for x in focus)):
        raise ValueError("focus expects [x fraction, y fraction, final zoom]")
    x, y, zoom = focus
    if not 0 <= x <= 1 or not 0 <= y <= 1 or zoom < 1:
        raise ValueError("invalid focus point or zoom")
    if zoom == 1:
        return (0, 0, *size)
    t = min(1, max(0, (progress - .13) / .55))
    extent = (1 - 1 / zoom) * t * t * (3 - 2 * t)
    left = extent * min(
        1, max(0, (x - .5 / zoom) / (1 - 1 / zoom)))
    top = extent * min(
        1, max(0, (y - .5 / zoom) / (1 - 1 / zoom)))
    w, h = size
    return (left * w, top * h, min(w, (left + 1 - extent) * w), min(h, (top + 1 - extent) * h))


def _asset(root, name):
    if not isinstance(name, str):
        raise ValueError("expected a local asset name")
    asset = (root / name).resolve(strict=True)
    if not asset.is_file():
        raise ValueError(f"missing local asset {name}")
    return asset


def _checked_type(font_path, pixels, text, max_width):
    if not isinstance(text, str) or not text.strip() or not text.isprintable():
        raise ValueError("captions must be short single lines")
    font = ImageFont.truetype(str(font_path), pixels)
    missing = bytes(font.getmask(chr(0x10ffff)))
    if missing and any(not c.isspace() and bytes(font.getmask(c)) == missing for c in set(text)):
        raise ValueError(f"check font coverage for {text}")
    if font.getlength(text) > max_width:
        raise ValueError(f"caption exceeds safe width, split the shot or shorten {text}")
    return font


def _compose(shot, size, count, fps, font_path, ffmpeg, ffprobe):
    w, h = size
    title, caption = shot.get("title"), shot.get("caption")
    poster = Image.new("RGB", (w, h), "#0D2029")
    draw = ImageDraw.Draw(poster)
    band = 0
    if title or caption:
        if not font_path:
            raise ValueError("choose a local font for titles and captions")
        band = round(h * (.205 if title and caption else .14))
        draw.line([(.045*w, h-band), (.955*w, h-band)], fill="#557880", width=max(1, round(h/540)))
        if title:
            face = _checked_type(font_path, round(min(h*.052,w*.066)), title, .906*w)
            y = h - band * (.66 if caption else .5)
            draw.text((.046*w, y), title, anchor="lm", font=face, fill="#F7F4ED")
        if caption:
            face = _checked_type(font_path, round(min(h*.034,w*.046)), caption, .906*w)
            y = h - band * (.26 if title else .5)
            draw.text((.046*w, y), caption, anchor="lm", font=face, fill="#B8DCD6")
    with closing(_source(shot, count, fps, ffmpeg, ffprobe)) as images:
        for i, im in enumerate(images):
            box = _target(shot, im.size, i / max(count-1, 1))
            scale = min(w / im.width, (h-band) / im.height)
            dest = (round(im.width * scale), round(im.height * scale))
            if dest == im.size and "focus" not in shot:
                part = im
            else:
                part = im.resize(dest, Image.Resampling.LANCZOS, box=box)
            if dest == size:
                yield part
            else:
                frame = poster.copy()
                frame.paste(part, ((w - dest[0])//2, (h - band - dest[1])//2))
                yield frame


def _unique(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"duplicate timeline key {key}")
        result[key] = value
    return result


def render(source, output, *, font=None, ffmpeg="ffmpeg", ffprobe="ffprobe"):
    """Seconds are rounded at cumulative boundaries to avoid per-shot drift."""
    source = Path(source).resolve()
    spec = json.loads(source.read_text(encoding="utf-8-sig"), object_pairs_hook=_unique)
    if not isinstance(spec, dict) or set(spec) - {"shots", "size", "fps", "narration"}:
        raise ValueError("expected shots and optional size, fps and narration")
    timeline = spec.get("shots")
    size = spec.get("size", [1920, 1080])
    fps = spec.get("fps", 30)
    if not isinstance(timeline, list) or not timeline or type(fps) is not int or fps <= 0:
        raise ValueError("provide a nonempty list of shots and positive integer fps")
    if not isinstance(size, list):
        raise ValueError("expected [width, height]")
    root = source.parent
    audio = _asset(root, spec["narration"]) if "narration" in spec else None
    inputs = {source, audio}
    if font:
        inputs.add(Path(font).resolve())
    elapsed, count, shots = Decimal(0), 0, []
    for shot in timeline:
        if not isinstance(shot, dict) or set(shot) - {"asset", "seconds", "title", "caption", "focus", "start"}:
            raise ValueError("unknown shot field")
        for key in ("title", "caption"):
            if key in shot and (not isinstance(shot[key], str) or not shot[key].strip()):
                raise ValueError(f"empty or invalid {key}")
        asset = _asset(root, shot.get("asset"))
        if asset.suffix.lower() not in (".mp4", ".mov", ".webm", ".mkv", ".png", ".jpg", ".jpeg", ".webp"):
            raise ValueError(f"unsupported asset {asset.name}")
        inputs.add(asset)
        _seconds(shot.get("start", 0), "start")
        elapsed += _seconds(shot.get("seconds"), "duration")
        stop = round(elapsed * fps)
        if stop <= count:
            raise ValueError("each shot needs at least one frame")
        shots.append((dict(shot, asset=asset), stop - count))
        count = stop
    if Path(output).resolve() in inputs:
        raise ValueError("output would replace an input")
    size = tuple(size)
    frames = (im for shot, n in shots for im in _compose(shot, size, n, fps, font, ffmpeg, ffprobe))
    with closing(frames):
        return encode(frames, output, size, fps, count, audio=audio, ffmpeg=ffmpeg, ffprobe=ffprobe)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("timeline", type=Path)
    parser.add_argument("movie", type=Path)
    parser.add_argument("--font", help="local TTF/OTF/TTC with caption glyphs")
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--ffprobe", default="ffprobe")
    args = parser.parse_args()
    try:
        print(json.dumps(render(args.timeline, args.movie, font=args.font,
                                ffmpeg=args.ffmpeg, ffprobe=args.ffprobe)))
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
