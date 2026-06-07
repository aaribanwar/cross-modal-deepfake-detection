#!/usr/bin/env python3
"""Thin CLI wrapper around the multimodal detector.

Usage:
    python analyze_video.py <video_path> [--video-checkpoint PATH] [--audio-checkpoint PATH] [--sample-frames N] [--json]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from api.multimodal_detect import (
    MultimodalConfig,
    MultimodalDetectionError,
    analyze_video_file,
)


def _build_cli() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Detect deepfake manipulation in a video using the multimodal EfficientNet-B0 model."
    )
    parser.add_argument("video_path", type=Path, help="Path to the video file to analyze.")
    parser.add_argument(
        "--video-checkpoint",
        type=Path,
        default=None,
        help="Path to the visual model checkpoint. Defaults to best_corrected_model.pt in the repo root.",
    )
    parser.add_argument(
        "--audio-checkpoint",
        type=Path,
        default=None,
        help="Path to the audio model checkpoint. Defaults to best_audio_model.pt in the repo root.",
    )
    parser.add_argument(
        "--sample-frames",
        type=int,
        default=20,
        help="Number of frames to sample from the video (default: 20).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print the full result as JSON instead of a human-readable summary.",
    )
    return parser


def _resolve_checkpoint(cli_value: Path | None, env_var: str, default_name: str) -> Path | None:
    if cli_value is not None:
        return cli_value
    env_value = __import__("os").environ.get(env_var)
    if env_value:
        return Path(env_value)
    candidate = Path(__file__).resolve().parent / default_name
    return candidate if candidate.exists() else None


def main() -> int:
    parser = _build_cli()
    args = parser.parse_args()

    if not args.video_path.exists():
        print(f"Error: video file not found at {args.video_path}", file=sys.stderr)
        return 1

    video_checkpoint = _resolve_checkpoint(
        args.video_checkpoint, "CHECKPOINT_MULTIMODAL_VIDEO", "best_corrected_model.pt"
    )
    audio_checkpoint = _resolve_checkpoint(
        args.audio_checkpoint, "CHECKPOINT_MULTIMODAL_AUDIO", "best_audio_model.pt"
    )

    if video_checkpoint is None:
        print("Error: no video checkpoint available. Set CHECKPOINT_MULTIMODAL_VIDEO or place best_corrected_model.pt at repo root.", file=sys.stderr)
        return 1

    config = MultimodalConfig(
        video_checkpoint=video_checkpoint,
        audio_checkpoint=audio_checkpoint,
        sample_frames=args.sample_frames,
    )

    try:
        result = analyze_video_file(args.video_path, config)
    except MultimodalDetectionError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps({
            "video_score": result.video_score,
            "audio_score": result.audio_score,
            "fused_score": result.fused_score,
            "classification": result.classification,
            "alert_level": result.alert_level,
            "audio_available": result.audio_available,
            "warnings": result.warnings,
            "frame_count": len(result.frame_scores),
        }, indent=2))
    else:
        print(f"Video Score: {result.video_score:.4f}")
        print(f"Audio Score: {result.audio_score:.4f}" if result.audio_score is not None else "Audio Score: N/A (visual-only)")
        print(f"Fused Score: {result.fused_score:.4f}")
        print(f"Classification: {result.classification}")
        print(f"Alert Level: {result.alert_level}")
        if result.warnings:
            print("Warnings:")
            for w in result.warnings:
                print(f"  - {w}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
