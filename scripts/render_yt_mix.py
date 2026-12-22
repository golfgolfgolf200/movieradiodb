#!/usr/bin/env python3
"""
Hart Avenue Radio — Automated YouTube Mix & Vertical Short Renderer
"""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(REPO_ROOT / ".env")
load_dotenv("/opt/gameradiodb/.env")

VISUALS_DIR = Path.home() / "Pictures" / "hart-avenue-visuals"

IMAGE_GROUPS = {
    "morning": [
        "01-sunrise-boulevard.jpeg",
        "01a-morning-drive.jpeg",
    ],
    "midmorning_pool": [
        "02-midmorning-pool-couple-1.jpeg",
        "03-midmorning-pool-couple-2.jpeg",
        "04-midmorning-pool-lounge-1.jpeg",
        "05-midmorning-pool-lounge-2.jpeg",
        "06-midmorning-pool-crowd-1.jpeg",
        "07-midmorning-pool-crowd-2.jpeg",
    ],
    "afternoon_drive": [
        "08-afternoon-beach-coast.jpeg",
        "08a-midday-hart-avenue.png",
    ],
    "evening": [
        "09-evening-sunset-drive.jpeg",
        "09a-evening-drive.jpeg",
        "10-evening-dusk-palms.jpeg",
        "10a-hart-avenue-pool-dusk.jpeg",
    ],
    "night": [
        "11-twilight-pool-neon-1.jpeg",
        "12-twilight-pool-neon-2.jpeg",
        "12a-hart-avenue-nightime.jpeg",
        "13-night-boulevard-neon.jpeg",
        "14-night-rain-street.jpeg",
    ],
    "dance_hall": [
        "15-dance-hall-floor.jpeg",
        "16-dance-hall-dj-booth.jpeg",
    ],
}

AUDIO_EXTS = {".mp3", ".wav", ".flac", ".m4a", ".ogg", ".aac"}


def run(cmd: list[str]):
    print("+", " ".join(str(c) for c in cmd))
    subprocess.run(cmd, check=True)


def probe_duration(path: Path) -> float:
    out = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        text=True,
    ).strip()
    return float(out)


def format_ts(seconds: float) -> str:
    total = int(round(seconds))
    hrs = total // 3600
    mins = (total % 3600) // 60
    secs = total % 60
    if hrs > 0:
        return f"{hrs}:{mins:02d}:{secs:02d}"
    return f"{mins:02d}:{secs:02d}"


def extract_track_num(filename: str, fallback_idx: int) -> int:
    m = re.match(r"^(\d+)", Path(filename).stem)
    return int(m.group(1)) if m else fallback_idx


def clean_track_title(filename: str) -> str:
    stem = Path(filename).stem
    stem = re.sub(r"^\d+[\s._-]+", "", stem)
    stem = stem.replace("_", " ").strip()
    return stem or filename


def get_block_key(track_num: int) -> str:
    if 1 <= track_num <= 8:
        return "morning"
    if 9 <= track_num <= 15:
        return "midmorning_pool"
    if 16 <= track_num <= 24:
        return "afternoon_drive"
    if 25 <= track_num <= 27:
        return "evening"
    if 28 <= track_num <= 33:
        return "night"
    return "dance_hall"


def build_master_audio(
    tracks: list[Path], out_wav: Path, crossfade_sec: float = 3.0
) -> tuple[list[tuple[float, str]], list[tuple[str, float]]]:
    temp_dir = out_wav.parent / "_tmp_norm"
    temp_dir.mkdir(parents=True, exist_ok=True)

    norm_files: list[Path] = []
    durations: list[float] = []
    chapters: list[tuple[float, str]] = []
    block_durations: list[tuple[str, float]] = []

    cursor = 0.0
    for idx, tr in enumerate(tracks):
        norm_path = temp_dir / f"norm_{idx:03d}.wav"
        run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(tr),
                "-af",
                "loudnorm=I=-14:TP=-1.5:LRA=11",
                "-ar",
                "48000",
                "-ac",
                "2",
                str(norm_path),
            ]
        )
        dur = probe_duration(norm_path)
        effective_dur = max(1.0, dur - (crossfade_sec if idx < len(tracks) - 1 else 0.0))
        chapters.append((max(0.0, cursor), clean_track_title(tr.name)))
        cursor += effective_dur

        tnum = extract_track_num(tr.name, idx + 1)
        bkey = get_block_key(tnum)
        if block_durations and block_durations[-1][0] == bkey:
            block_durations[-1] = (bkey, block_durations[-1][1] + effective_dur)
        else:
            block_durations.append((bkey, effective_dur))

        norm_files.append(norm_path)
        durations.append(dur)

    if len(norm_files) == 1:
        run(["cp", str(norm_files[0]), str(out_wav)])
        return chapters, block_durations

    inputs: list[str] = []
    for nf in norm_files:
        inputs.extend(["-i", str(nf)])

    filter_parts: list[str] = []
    prev_label = "[0:a]"
    for idx in range(1, len(norm_files)):
        out_label = f"[a{idx}]" if idx < len(norm_files) - 1 else "[aout]"
        cf = min(crossfade_sec, durations[idx - 1] * 0.25, durations[idx] * 0.25)
        filter_parts.append(
            f"{prev_label}[{idx}:a]acrossfade=d={cf:.2f}:c1=tri:c2=tri{out_label}"
        )
        prev_label = out_label

    run(
        [
            "ffmpeg",
            "-y",
            *inputs,
            "-filter_complex",
            ";".join(filter_parts),
            "-map",
            "[aout]",
            str(out_wav),
        ]
    )
    return chapters, block_durations


def build_visual_schedule(
    visuals_dir: Path, block_durations: list[tuple[str, float]], interval_sec: float = 180.0
) -> list[tuple[Path, float]]:
    schedule: list[tuple[Path, float]] = []
    for bkey, bdur in block_durations:
        pool = [visuals_dir / fname for fname in IMAGE_GROUPS[bkey] if (visuals_dir / fname).exists()]
        if not pool:
            sys.exit(f"No valid images found in {visuals_dir} for block '{bkey}'")
        remaining = bdur
        step = 0
        while remaining > 0.05:
            seg = min(interval_sec, remaining)
            if remaining - seg < 45.0 and remaining <= interval_sec + 45.0:
                seg = remaining
            img = pool[step % len(pool)]
            schedule.append((img, seg))
            remaining -= seg
            step += 1

    if schedule and "twilight-pool" in schedule[-1][0].name:
        fallback_night = visuals_dir / "14-night-rain-street.jpeg"
        if fallback_night.exists():
            schedule[-1] = (fallback_night, schedule[-1][1])

    return schedule


def render_long_mix(
    schedule: list[tuple[Path, float]], master_audio: Path, out_mp4: Path, fps: int = 30
):
    fade_dur = 4.0
    num_segments = len(schedule)

    inputs: list[str] = []
    filter_parts: list[str] = []

    for idx, (img, seg_dur) in enumerate(schedule):
        in_dur = seg_dur + (fade_dur if idx < num_segments - 1 else 0.0)
        inputs.extend(["-loop", "1", "-t", f"{in_dur:.2f}", "-i", str(img)])
        filter_parts.append(
            f"[{idx}:v]scale=2040:1148:force_original_aspect_ratio=increase,"
            f"crop=1920:1080:x='(in_w-1920)/2 + 24*sin(t*0.12+{idx})':y='(in_h-1080)/2',"
            f"setsar=1,fps={fps},format=yuv420p[v{idx}]"
        )

    prev = "[v0]"
    offset = schedule[0][1]
    for idx in range(1, num_segments):
        nxt = f"[xf{idx}]"
        filter_parts.append(
            f"{prev}[v{idx}]xfade=transition=fade:duration={fade_dur:.2f}:offset={offset:.2f}{nxt}"
        )
        prev = nxt
        offset += schedule[idx][1]

    hud_filter = (
        f"{prev}noise=alls=4:allf=t+u,"
        "drawbox=x=48:y=958:w=650:h=74:color=black@0.48:t=fill,"
        "drawtext=text='HART AVENUE FM  //  OCEAN DRIVE SYNTH ARCHIVE':"
        "fontcolor=0xFBBF24:fontsize=18:x=68:y=972,"
        "drawtext=text='GAMERADIODB.COM/TUNER':"
        "fontcolor=0xCBD5E1:fontsize=15:x=68:y=1001,format=yuv420p[vout]"
    )
    filter_parts.append(hud_filter)

    run(
        [
            "ffmpeg",
            "-y",
            *inputs,
            "-i",
            str(master_audio),
            "-filter_complex",
            ";".join(filter_parts),
            "-map",
            "[vout]",
            "-map",
            f"{num_segments}:a",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-preset",
            "veryfast",
            "-crf",
            "20",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(out_mp4),
        ]
    )


def render_vertical_short(
    hero_scene: Path, master_audio: Path, out_short: Path, start_sec: float = 35.0, duration: float = 25.0
):
    total_dur = probe_duration(master_audio)
    clip_start = min(start_sec, max(0.0, total_dur - duration - 1.0))

    filter_complex = (
        "[0:v]scale=-2:1920,crop=1080:1920:x='(in_w-1080)/2 + 120*sin(t*0.18)':y=0,"
        "noise=alls=5:allf=t+u,"
        "drawbox=x=60:y=1460:w=960:h=250:color=black@0.55:t=fill,"
        "drawtext=text='HART AVENUE RADIO':"
        "fontcolor=0xFBBF24:fontsize=42:x=96:y=1492,"
        "drawtext=text='1986 OCEAN DRIVE SYNTH  •  FULL MIX ON CHANNEL':"
        "fontcolor=0xE2E8F0:fontsize=24:x=96:y=1552[bg];"
        "[1:a]showwaves=s=888x84:mode=cline:rate=30:colors=0x38BDF8|0xF472B6,format=rgba[waves];"
        "[bg][waves]overlay=96:1600,format=yuv420p[vout]"
    )

    run(
        [
            "ffmpeg",
            "-y",
            "-loop",
            "1",
            "-t",
            f"{duration:.2f}",
            "-i",
            str(hero_scene),
            "-ss",
            f"{clip_start:.2f}",
            "-t",
            f"{duration:.2f}",
            "-i",
            str(master_audio),
            "-filter_complex",
            filter_complex,
            "-map",
            "[vout]",
            "-map",
            "1:a",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-preset",
            "fast",
            "-crf",
            "20",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-shortest",
            "-movflags",
            "+faststart",
            str(out_short),
        ]
    )


def write_metadata(out_txt: Path, title: str, chapters: list[tuple[float, str]]):
    amazon_tag = (os.getenv("AMAZON_PARTNER_TAG") or "gameradiodb-20").strip()
    supporter_url = (
        os.getenv("NEXT_PUBLIC_STRIPE_SUPPORTER_URL")
        or "https://buy.stripe.com/7sY6oIa7X3lR21V69Q8N20c"
    ).strip()
    sponsor_url = (
        os.getenv("NEXT_PUBLIC_STRIPE_INDIE_SPONSOR_URL")
        or "https://buy.stripe.com/fZu3cw6VL8Gb21V41I8N20b"
    ).strip()

    chapter_lines = "\n".join(f"{format_ts(ts)} {name}" for ts, name in chapters)

    body = f"""TITLE:
{title}

DESCRIPTION:
Late-night coastal drive, Art Deco neon, and analog 80s beach synth broadcast from Hart Avenue Radio.

🎧 Interactive 80s & Video Game Radio Tuner (Free):
https://gameradiodb.com/tuner

🖥️ Download Hart Avenue (Synthwave Desktop Browser):
https://hartavenue.dance (Free Synthwave Desktop Browser & Radio Hub)

💿 Shop Classic Game & Synthwave Vinyl Pressings:
- Amazon Vinyl & Soundtracks: https://www.amazon.com/s?k=synthwave+video+game+soundtrack+vinyl&tag={amazon_tag}
- Rare Pressings on Discogs: https://www.discogs.com/search/?q=video+game+soundtrack+vinyl&type=release

⚡ Support the Station / Sponsor a Broadcast:
- Supporter Pass: {supporter_url}
- Indie Sponsor Slot: {sponsor_url}

TRACKLIST / CHAPTERS:
{chapter_lines}

TAGS:
beach synth, synthwave mix, 80s night drive, vice city radio vibe, outrun synthwave, study beats, coding music, retro wave, hart avenue radio, gameradiodb

DISCLOSURE:
As an Amazon Associate I earn from qualifying purchases.
"""
    out_txt.write_text(body, encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Render Hart Avenue YouTube mix + vertical Short.")
    parser.add_argument("--audio-dir", required=True, help="Directory containing .mp3/.wav/.flac tracks")
    parser.add_argument("--out-dir", required=True, help="Output directory for rendered MP4s and metadata")
    parser.add_argument(
        "--visuals-dir",
        default=str(VISUALS_DIR),
        help="Directory containing Hart Avenue visual assets",
    )
    parser.add_argument(
        "--interval",
        type=float,
        default=180.0,
        help="Seconds between visual transitions within each time block (default: 180)",
    )
    parser.add_argument(
        "--title",
        default="Hart Avenue Radio — 1986 Ocean Drive Beach Synth & Night Drive Mix (2 Hours)",
        help="YouTube video title",
    )
    parser.add_argument("--crossfade", type=float, default=3.0, help="Audio crossfade seconds (default: 3.0)")
    args = parser.parse_args()

    audio_dir = Path(args.audio_dir).expanduser().resolve()
    out_dir = Path(args.out_dir).expanduser().resolve()
    visuals_dir = Path(args.visuals_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    if not audio_dir.is_dir():
        sys.exit(f"Audio directory not found: {audio_dir}")
    if not visuals_dir.is_dir():
        sys.exit(f"Visuals directory not found: {visuals_dir}")

    tracks = sorted(
        [p for p in audio_dir.iterdir() if p.is_file() and p.suffix.lower() in AUDIO_EXTS]
    )
    if not tracks:
        sys.exit(f"No audio files found in {audio_dir}")

    master_wav = out_dir / "master_mix.wav"
    long_mp4 = out_dir / "hart_avenue_mix_1080p.mp4"
    short_mp4 = out_dir / "hart_avenue_short_1080x1920.mp4"
    meta_txt = out_dir / "youtube_upload_metadata.txt"

    print(f"Found {len(tracks)} tracks in {audio_dir}.")
    chapters, block_durations = build_master_audio(tracks, master_wav, crossfade_sec=args.crossfade)
    schedule = build_visual_schedule(visuals_dir, block_durations, interval_sec=args.interval)

    print(f"Generated {len(schedule)} time-of-day visual segments ({args.interval:.0f}s rotation):")
    for idx, (img, seg) in enumerate(schedule, 1):
        print(f"  [{idx:02d}] {img.name} ({seg:.1f}s)")

    render_long_mix(schedule, master_wav, long_mp4)
    hero_night = visuals_dir / "13-night-boulevard-neon.jpeg"
    render_vertical_short(hero_night if hero_night.exists() else schedule[-1][0], master_wav, short_mp4)
    write_metadata(meta_txt, args.title, chapters)

    print("\nRender complete:")
    print(f"  1) Long-form YouTube Mix : {long_mp4}")
    print(f"  2) Vertical 9:16 Short   : {short_mp4}")
    print(f"  3) Chapters & Affiliates : {meta_txt}")


if __name__ == "__main__":
    main()
