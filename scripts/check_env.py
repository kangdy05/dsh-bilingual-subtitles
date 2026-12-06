#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""One-click environment check for dsh-bilingual-subtitles.

Checks required and optional CLI tools and Python packages across Windows/macOS/Linux,
printing a structured JSON or human-readable report with install hints.

Usage:
    python scripts/check_env.py
    python scripts/check_env.py --json
"""
import argparse
import importlib.util
import json
import platform
import shutil
import subprocess
import sys


def _version_line(cmd: list[str]) -> str:
    try:
        out = subprocess.check_output(
            cmd, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace", timeout=8
        )
        for line in out.splitlines():
            line = line.strip()
            if line:
                return line[:120]
    except Exception:
        pass
    return "installed"


def check_tool(name: str, version_args: list[str], required: bool, purpose: str, install_hint: dict) -> dict:
    path = shutil.which(name)
    os_key = platform.system().lower()
    hint = install_hint.get(os_key) or install_hint.get("default", "")
    return {
        "name": name,
        "required": required,
        "installed": bool(path),
        "path": path or "",
        "version": _version_line([path, *version_args]) if path else "",
        "purpose": purpose,
        "install_hint": "" if path else hint,
    }


def check_py_pkg(module: str, required: bool, purpose: str, pip_pkg: str) -> dict:
    found = importlib.util.find_spec(module) is not None
    return {
        "name": f"python:{pip_pkg}",
        "required": required,
        "installed": found,
        "path": sys.executable if found else "",
        "version": "installed" if found else "",
        "purpose": purpose,
        "install_hint": "" if found else f"pip install {pip_pkg}",
    }


def _spec(name: str) -> bool:
    return importlib.util.find_spec(name) is not None


def cuda_available() -> bool:
    if _spec("torch"):
        try:
            import torch
            if torch.cuda.is_available():
                return True
        except Exception:
            pass
    if _spec("ctranslate2"):
        try:
            import ctranslate2
            return ctranslate2.get_cuda_device_count() > 0
        except Exception:
            pass
    return False


def run_checks() -> dict:
    py_ok = sys.version_info >= (3, 10)
    tools = [
        {
            "name": "python3",
            "required": True,
            "installed": py_ok,
            "path": sys.executable,
            "version": f"Python {platform.python_version()}",
            "purpose": "Run all subtitle processing and QA scripts (>= 3.10)",
            "install_hint": "" if py_ok else "Install Python 3.10+ from https://www.python.org/",
        },
        check_tool(
            "ffmpeg",
            ["-version"],
            required=True,
            purpose="Mux soft-sub MKV, extract audio, and sample frames for hardsub check",
            install_hint={
                "windows": "winget install Gyan.FFmpeg",
                "darwin": "brew install ffmpeg",
                "default": "sudo apt install ffmpeg",
            },
        ),
        check_tool(
            "ffprobe",
            ["-version"],
            required=True,
            purpose="Inspect video resolution, aspect ratio, duration, and streams",
            install_hint={
                "windows": "Included with FFmpeg (winget install Gyan.FFmpeg)",
                "darwin": "Included with FFmpeg (brew install ffmpeg)",
                "default": "Included with FFmpeg (sudo apt install ffmpeg)",
            },
        ),
        check_tool(
            "yt-dlp",
            ["--version"],
            required=False,
            purpose="Download videos and subtitles from YouTube, Bilibili, and other sites",
            install_hint={
                "windows": "winget install yt-dlp.yt-dlp  (or: pip install -U yt-dlp)",
                "darwin": "brew install yt-dlp",
                "default": "pip install -U yt-dlp",
            },
        ),
        check_tool(
            "mkvmerge",
            ["--version"],
            required=False,
            purpose="Fallback MKV remuxer if FFmpeg packet interleaving places subtitle packets at tail",
            install_hint={
                "windows": "winget install MoritzBunkus.MKVToolNix",
                "darwin": "brew install mkvtoolnix",
                "default": "sudo apt install mkvtoolnix",
            },
        ),
        {
            "name": "js-runtime",
            "required": False,
            "installed": bool(shutil.which("deno") or shutil.which("node")),
            "path": shutil.which("deno") or shutil.which("node") or "",
            "version": "",
            "purpose": "YouTube extraction in yt-dlp needs deno or node",
            "install_hint": "" if (shutil.which("deno") or shutil.which("node")) else
            {"windows": "winget install DenoLand.Deno", "darwin": "brew install deno"}.get(
                platform.system().lower(), "curl -fsSL https://deno.land/install.sh | sh"),
        },
        check_py_pkg("faster_whisper", required=False,
                     purpose="Local ASR on an NVIDIA GPU (scripts/transcribe.py)", pip_pkg="faster-whisper"),
        check_py_pkg("whisper", required=False,
                     purpose="Local ASR via PyTorch (scripts/transcribe.py)", pip_pkg="openai-whisper"),
        check_py_pkg("bilibili_api", required=False,
                     purpose="Bilibili QR login and video upload (scripts/bili.py)",
                     pip_pkg="bilibili-api-python aiohttp"),
    ]

    missing_required = [t["name"] for t in tools if t["required"] and not t["installed"]]
    missing_optional = [t["name"] for t in tools if not t["required"] and not t["installed"]]
    local_cuda = cuda_available()
    return {
        "local_asr": "cuda" if local_cuda and (_spec("faster_whisper") or _spec("whisper")) else "cpu (slow: about real time with faster-whisper int8)",
        "platform": platform.platform(),
        "ready": len(missing_required) == 0,
        "missing_required": missing_required,
        "missing_optional": missing_optional,
        "items": tools,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Check environment for dsh-bilingual-subtitles")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    result = run_checks()
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        sys.exit(0 if result["ready"] else 1)

    print(f"Platform: {result['platform']}")
    print("-" * 64)
    for item in result["items"]:
        tag = "OK  " if item["installed"] else ("MISS" if item["required"] else "OPT ")
        req = "required" if item["required"] else "optional"
        print(f"[{tag}] {item['name']:22s} ({req:8s}) - {item['purpose']}")
        if item["installed"] and item["version"]:
            print(f"       {item['version']}")
        elif item["install_hint"]:
            print(f"       Install: {item['install_hint']}")
    print("-" * 64)
    print(f"Transcription: {result['local_asr']}")
    if result["ready"]:
        print("Status: READY (all required tools are installed).")
    else:
        print(f"Status: NOT READY - missing required: {', '.join(result['missing_required'])}")
    sys.exit(0 if result["ready"] else 1)


if __name__ == "__main__":
    main()
