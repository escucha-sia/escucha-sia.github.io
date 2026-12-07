#!/usr/bin/env python3
"""
voice_to_podcast.py - "Oídos" locales soberanos para sIA Podcast
Convierte cualquier nota de voz o video (MP3/M4A/WAV/MP4) en transcripción
limpia y borrador de escaleta usando FFmpeg + faster-whisper 100% offline.
"""

import sys
import argparse
import subprocess
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = Path(r"C:\Carlos\noticias_podcast")
SCRATCH_DIR = BASE_DIR / "scratch" / "voice_to_podcast"
SCRATCH_DIR.mkdir(parents=True, exist_ok=True)


def extract_wav_16k(input_media: Path, out_wav: Path):
    cmd = [
        "ffmpeg", "-y", "-i", str(input_media),
        "-ac", "1", "-ar", "16000", "-vn",
        str(out_wav)
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)


def transcribe_local(wav_path: Path, model_size: str = "small", language: str = "es") -> list[dict]:
    from faster_whisper import WhisperModel
    model = WhisperModel(model_size, device="cpu", compute_type="int8")
    segments, _ = model.transcribe(str(wav_path), language=language, vad_filter=True)
    results = []
    for seg in segments:
        results.append({
            "start": round(seg.start, 2),
            "end": round(seg.end, 2),
            "text": seg.text.strip()
        })
    return results


def main():
    parser = argparse.ArgumentParser(description="Convierte audio/video en guion base para sIA Podcast.")
    parser.add_argument("--input", required=True, help="Ruta al archivo de audio o video")
    parser.add_argument("--model", default="small", help="Modelo faster-whisper (tiny, base, small)")
    parser.add_argument("--out", default="", help="Ruta opcional del archivo Markdown de salida")
    args = parser.parse_args()

    src = Path(args.input)
    if not src.exists():
        print(f"❌ No existe el archivo: {src}")
        sys.exit(1)

    wav_path = SCRATCH_DIR / f"{src.stem}_16k.wav"
    print(f"🎧 Extrayendo audio 16kHz de: {src.name}...")
    extract_wav_16k(src, wav_path)

    print(f"🧠 Transcribiendo offline con faster-whisper ({args.model})...")
    segs = transcribe_local(wav_path, model_size=args.model)

    full_text = " ".join(s["text"] for s in segs)
    out_md = Path(args.out) if args.out else (SCRATCH_DIR / f"{src.stem}_guion_base.md")

    lines = [
        f"# 🎙️ Borrador Voice-to-Podcast: {src.stem}",
        "",
        "## 📝 Transcripción Completa",
        full_text,
        "",
        "## ⏱️ Segmentos con Marcas de Tiempo",
    ]
    for s in segs:
        lines.append(f"- `[{s['start']:06.2f}s - {s['end']:06.2f}s]` {s['text']}")

    out_md.write_text("\n".join(lines), encoding="utf-8")
    print(f"✅ Transcripción lista ({len(segs)} segmentos): {out_md}")


if __name__ == "__main__":
    main()
