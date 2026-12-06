#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Universal word-timestamped Whisper transcription script for dsh-bilingual-subtitles.

Auto-selects the best available backend on Windows, Linux and macOS:
  1. NVIDIA CUDA via faster-whisper (float16), falling back to openai-whisper when the
     CUDA libraries faster-whisper links against are missing
  2. NVIDIA CUDA via openai-whisper (PyTorch)
  3. CPU via faster-whisper (int8) or openai-whisper (slow)

Outputs the standard whisper.json schema (with word-level timestamps) consumed directly
by scripts/make_skeleton.py. VAD is disabled by default so concert singing is never dropped.

Usage:
    python scripts/transcribe.py "video.mkv" --language ja -o "work/whisper.json"
    python scripts/transcribe.py "video.mkv" --backend cuda --language en -o "work/whisper.json"
    python scripts/transcribe.py "video.mkv" --start 120 --duration 45 --language de -o "work/sample.json"
"""
import argparse
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def _has_module(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def _has_cuda() -> bool:
    if _has_module("ctranslate2"):
        try:
            import ctranslate2
            if ctranslate2.get_cuda_device_count() > 0:
                return True
        except Exception:
            pass
    if _has_module("torch"):
        try:
            import torch
            if torch.cuda.is_available():
                return True
        except Exception:
            pass
    return False


def detect_backend(requested: str) -> str:
    if requested != "auto":
        return requested
    cuda = _has_cuda()
    if cuda and _has_module("faster_whisper"):
        return "cuda"
    if cuda and _has_module("whisper"):
        return "whisper"
    if _has_module("faster_whisper"):
        return "faster-whisper"
    if _has_module("whisper"):
        return "whisper"
    sys.exit(
        "Error: No Whisper backend installed. Install one of:\n"
        "  - NVIDIA CUDA / CPU (recommended): pip install faster-whisper\n"
        "  - PyTorch Whisper:                         pip install openai-whisper\n"
        "  - CPU only: pip install faster-whisper (int8, slow but works)"
    )


def _extract_wav(media: Path, wav_out: Path, start: float, duration: float | None) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        sys.exit("Error: ffmpeg not found in PATH.")
    cmd = [ffmpeg, "-v", "error", "-y"]
    if start > 0:
        cmd += ["-ss", str(start)]
    cmd += ["-i", str(media)]
    if duration and duration > 0:
        cmd += ["-t", str(duration)]
    cmd += ["-map", "0:a:0", "-ac", "1", "-ar", "16000", str(wav_out)]
    subprocess.run(cmd, check=True)


def _load_wav_float32(wav_path: Path):
    """Read 16kHz mono 16-bit PCM WAV directly into float32 numpy array (avoids PyAV version conflicts)."""
    import wave
    import numpy as np

    with wave.open(str(wav_path), "rb") as wf:
        frames = wf.readframes(wf.getnframes())
    return np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0


def run_faster_whisper(
    audio_path: Path,
    model_name: str,
    language: str | None,
    device: str,
    compute_type: str,
    offset: float,
    vad: bool,
) -> dict:
    from faster_whisper import WhisperModel

    t0 = time.time()
    audio = _load_wav_float32(audio_path)
    model = WhisperModel(model_name, device=device, compute_type=compute_type)
    seg_iter, info = model.transcribe(
        audio,
        language=language,
        word_timestamps=True,
        vad_filter=vad,
        condition_on_previous_text=False,
    )
    segments = []
    texts = []
    for seg in seg_iter:
        words = []
        for w in (seg.words or []):
            words.append({
                "word": w.word,
                "start": round(float(w.start) + offset, 3),
                "end": round(float(w.end) + offset, 3),
            })
        s_txt = (seg.text or "").strip()
        if s_txt:
            texts.append(s_txt)
        segments.append({
            "start": round(float(seg.start) + offset, 3),
            "end": round(float(seg.end) + offset, 3),
            "text": s_txt,
            "words": words,
        })
    return {
        "text": " ".join(texts),
        "language": getattr(info, "language", language or ""),
        "backend": f"faster-whisper:{device}:{compute_type}",
        "model": model_name,
        "elapsed_seconds": round(time.time() - t0, 2),
        "segments": segments,
    }


def run_openai_whisper(
    audio_path: Path,
    model_name: str,
    language: str | None,
    device: str,
    offset: float,
) -> dict:
    import whisper

    # openai-whisper names large-v3-turbo as "turbo"
    ow_model = "turbo" if model_name == "large-v3-turbo" else model_name
    t0 = time.time()
    audio = _load_wav_float32(audio_path)
    model = whisper.load_model(ow_model, device=device)
    res = model.transcribe(
        audio,
        language=language,
        word_timestamps=True,
        fp16=(device == "cuda"),
        condition_on_previous_text=False,
    )
    segments = []
    for seg in res.get("segments", []):
        words = [
            {
                "word": w.get("word", ""),
                "start": round(float(w["start"]) + offset, 3),
                "end": round(float(w["end"]) + offset, 3),
            }
            for w in (seg.get("words") or [])
        ]
        segments.append({
            "start": round(float(seg["start"]) + offset, 3),
            "end": round(float(seg["end"]) + offset, 3),
            "text": (seg.get("text") or "").strip(),
            "words": words,
        })
    return {
        "text": (res.get("text") or "").strip(),
        "language": res.get("language", language or ""),
        "backend": f"openai-whisper:{device}",
        "model": model_name,
        "elapsed_seconds": round(time.time() - t0, 2),
        "segments": segments,
    }


def main() -> None:
    p = argparse.ArgumentParser(description="Universal word-timestamped Whisper transcription (CUDA / CPU)")
    p.add_argument("media", help="Input audio or video file")
    p.add_argument("-o", "--output", required=True, help="Output whisper.json path")
    p.add_argument(
        "--backend",
        choices=["auto", "cuda", "faster-whisper", "whisper", "cpu"],
        default="auto",
        help="Execution backend (default: auto)",
    )
    p.add_argument("--model", default="large-v3-turbo", help="Whisper model name (default: large-v3-turbo)")
    p.add_argument("--language", default=None, help="ISO language code (e.g. en, ja, de, fr); recommended when known")
    p.add_argument("--start", type=float, default=0.0, help="Start offset in seconds")
    p.add_argument("--duration", type=float, default=None, help="Duration in seconds to transcribe")
    p.add_argument("--offset", type=float, default=0.0, help="seconds added to every timestamp (input is already a clip)")
    p.add_argument("--vad", action="store_true", help="Enable VAD filter (keep OFF for concerts/music)")
    args = p.parse_args()

    media = Path(args.media).resolve()
    if not media.is_file():
        sys.exit(f"Error: media file not found: {media}")
    out_path = Path(args.output).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)

    backend = detect_backend(args.backend)

    with tempfile.TemporaryDirectory(prefix="dsh_whisper_") as tmpdir:
        wav_path = Path(tmpdir) / "audio.wav"
        _extract_wav(media, wav_path, args.start, args.duration)

        if backend == "cuda":
            if _has_module("faster_whisper"):
                try:
                    data = run_faster_whisper(wav_path, args.model, args.language, "cuda", "float16", args.start + args.offset, args.vad)
                except Exception as e:  # missing libcublas/libcudnn surfaces as RuntimeError or OSError
                    if any(k in str(e).lower() for k in ("cublas", "cudnn", "libcu", "cuda")) and _has_module("whisper"):
                        print(f"[warn] faster-whisper CUDA lib mismatch ({e}); falling back to openai-whisper CUDA.", file=sys.stderr)
                        data = run_openai_whisper(wav_path, args.model, args.language, "cuda", args.start + args.offset)
                    else:
                        raise
            else:
                data = run_openai_whisper(wav_path, args.model, args.language, "cuda", args.start + args.offset)
        elif backend == "faster-whisper":
            dev = "cuda" if _has_cuda() else "cpu"
            ctype = "float16" if dev == "cuda" else "int8"
            data = run_faster_whisper(wav_path, args.model, args.language, dev, ctype, args.start + args.offset, args.vad)
        elif backend == "whisper":
            dev = "cuda" if _has_cuda() else "cpu"
            data = run_openai_whisper(wav_path, args.model, args.language, dev, args.start + args.offset)
        else:  # cpu
            if _has_module("faster_whisper"):
                data = run_faster_whisper(wav_path, args.model, args.language, "cpu", "int8", args.start + args.offset, args.vad)
            else:
                data = run_openai_whisper(wav_path, args.model, args.language, "cpu", args.start + args.offset)

    out_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(
        json.dumps(
            {
                "output": str(out_path),
                "backend": data["backend"],
                "model": data["model"],
                "language": data["language"],
                "segments": len(data["segments"]),
                "elapsed_seconds": data["elapsed_seconds"],
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
