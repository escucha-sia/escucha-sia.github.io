#!/usr/bin/env python3
"""
produce_doc_pilot.py - Piloto Estilo @josemafernandezia (Documental Tech en HyperFrames)
Carrusel de tarjetas en perspectiva + subtítulos con pastilla de color + -16 LUFS.
"""

import os
import sys
import shutil
import asyncio
import subprocess
from pathlib import Path
import edge_tts

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = Path(r"C:\Carlos\noticias_podcast")
ENGINE_DIR = BASE_DIR / "sia_tiktok_batch_engine"
REELS_DIR = BASE_DIR / "reels"
SPOTIFY_REELS_DIR = Path(r"C:\Users\c_a_c\Music\NoticIAs\Reels")
DRIVE_REELS_DIR = Path(r"G:\Mi unidad\sIA_Hub\04_Reels")
TEMP_DIR = BASE_DIR / "scratch" / "doc_pilot_01"
NODE_PATH = r"C:\Carlos\nodejs"

for d in (TEMP_DIR, REELS_DIR, SPOTIFY_REELS_DIR, DRIVE_REELS_DIR):
    d.mkdir(parents=True, exist_ok=True)

VOICE = "es-MX-JorgeNeural"
RATE = "+5%"
OUTPUT_MP4 = "sIA_Doc_01_Historia_Internet.mp4"

SEGMENTS = [
    ("29 OCT 1969 • UCLA", "El primer mensaje de internet solo tuvo dos letras: L O, antes de que la red se cayera por completo.", "primer <span class='hl-blue'>mensaje</span>"),
    ("1983 • PROTOCOLO TCP/IP", "Años después nació el lenguaje universal que permitió conectar computadoras distintas en todo el planeta.", "lenguaje <span class='hl-blue'>universal</span>"),
    ("1991 • WORLD WIDE WEB", "Tim Berners-Lee liberó la web gratis para todos, cambiando la historia humana para siempre.", "historia <span class='hl-red'>humana</span>"),
    ("HOY • sIA PODCAST", "La próxima gran revolución ya está aquí con agentes autónomos. Escúchalo completo en sIA Podcast.", "en <span class='hl-blue'>sIA Podcast</span>")
]


def _dur(path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        stdout=subprocess.PIPE, text=True, check=True
    )
    return float(res.stdout.strip())


async def main():
    print("="*60)
    print("🎞️ PRODUCIENDO: sIA Doc #01 (Estilo @josemafernandezia)")
    print("="*60)

    chunk_files = []
    timings = []
    cursor = 0.0
    for i, (_, text, _) in enumerate(SEGMENTS):
        out_f = TEMP_DIR / f"seg_{i:02d}.mp3"
        comm = edge_tts.Communicate(text, VOICE, rate=RATE)
        await comm.save(str(out_f))
        d = _dur(out_f)
        timings.append((cursor, cursor + d))
        cursor += d
        chunk_files.append(out_f)
        print(f"   [OK] Segmento {i+1}/{len(SEGMENTS)} ({d:.2f}s)")

    concat_list = TEMP_DIR / "concat.txt"
    with open(concat_list, "w", encoding="utf-8") as f:
        for cf in chunk_files:
            p = str(cf).replace("\\", "/")
            f.write(f"file '{p}'\n")

    clip_audio = ENGINE_DIR / "assets" / "current_clip.mp3"
    music_src = BASE_DIR / "assets" / "audio_library" / "music_isolated_tension.mp3"
    total_dur = max(30.0, cursor + 0.5)

    subprocess.run([
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-stream_loop", "-1", "-i", str(music_src),
        "-filter_complex",
        f"[1:a]volume=0.025,afade=t=in:st=0:d=1.0[bg];"
        f"[0:a]apad=whole_dur={total_dur}[vox];"
        f"[vox][bg]amix=inputs=2:duration=first:dropout_transition=2:normalize=0,"
        f"loudnorm=I=-16:TP=-1.5:LRA=9[aout]",
        "-map", "[aout]", "-c:a", "libmp3lame", "-b:a", "192k",
        "-t", f"{total_dur:.2f}", str(clip_audio)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    seq_css = []
    sub_divs = []
    for i, (st, en) in enumerate(timings):
        p_st = (st / total_dur) * 100.0
        p_in = ((st + 0.35) / total_dur) * 100.0
        p_en = (en / total_dur) * 100.0
        seq_css.append(
            f"      @keyframes docSeq{i} {{\n"
            f"        0%, {max(0.0, p_st - 0.1):.2f}% {{ opacity: 0; transform: scale(0.88) translateX(60px); }}\n"
            f"        {p_in:.2f}%, {p_en:.2f}% {{ opacity: 1; transform: scale(1.0) translateX(0); }}\n"
            f"        {min(100.0, p_en + 0.2):.2f}%, 100% {{ opacity: 0; transform: scale(0.88) translateX(-60px); }}\n"
            f"      }}\n"
            f"      #card-{i}, #sub-{i} {{ animation: docSeq{i} {total_dur:.2f}s cubic-bezier(0.34, 1.56, 0.64, 1) forwards; }}"
        )
        sub_divs.append(f'        <div id="sub-{i}" class="sub-pill">{SEGMENTS[i][2]}</div>')

    index_html = f"""<!doctype html>
<html lang="es" data-resolution="portrait">
  <head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
    <style>* {{ margin:0; padding:0; box-sizing:border-box; }} html, body, #root, .clip {{ width:1080px; height:1920px; overflow:hidden; background:#07090f; position:relative; }} .clip {{ position:absolute; inset:0; }}</style>
  </head>
  <body>
    <div id="root" data-composition-id="sia_reel_factory" data-no-timeline data-start="0" data-duration="{total_dur:.2f}" data-width="1080" data-height="1920">
      <audio id="bg-audio" class="clip" data-start="0" data-duration="{total_dur:.2f}" data-track-index="0" data-volume="1.0" src="assets/current_clip.mp3"></audio>
      <div id="main-scene" class="clip" data-composition-id="scene" data-composition-src="compositions/scene.html" data-start="0" data-duration="{total_dur:.2f}" data-track-index="1"></div>
    </div>
  </body>
</html>"""
    (ENGINE_DIR / "index.html").write_text(index_html, encoding="utf-8")

    scene_html = f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Inter:wght@700;800;900&family=JetBrains+Mono:wght@700&display=swap');
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      body {{ width: 1080px; height: 1920px; background: radial-gradient(circle at 50% 35%, #111827 0%, #07090f 80%); color: #ffffff; font-family: 'Inter', sans-serif; overflow: hidden; }}
      .header {{ position: absolute; top: 180px; left: 70px; right: 70px; }}
      .h-eyebrow {{ font-family: 'JetBrains Mono', monospace; font-size: 20px; color: #94a3b8; letter-spacing: 3px; }}
      .h-title {{ font-size: 56px; font-weight: 900; margin-top: 8px; }}
      .carousel {{ position: absolute; top: 380px; left: 110px; right: 110px; height: 860px; }}
      .doc-card {{ position: absolute; inset: 0; background: linear-gradient(160deg, #1e293b 0%, #0f172a 100%); border: 2px solid rgba(255,255,255,0.18); border-radius: 32px; padding: 60px 50px; display: flex; flex-direction: column; justify-content: space-between; box-shadow: 0 35px 70px rgba(0,0,0,0.8); opacity: 0; }}
      .c-date {{ font-family: 'JetBrains Mono', monospace; font-size: 22px; color: #ef4444; letter-spacing: 2px; }}
      .c-icon {{ font-size: 160px; text-align: center; filter: drop-shadow(0 0 30px rgba(56,189,248,0.4)); }}
      .c-body {{ font-size: 32px; font-weight: 700; line-height: 1.35; color: #e2e8f0; text-align: center; }}
      .sub-wrap {{ position: absolute; bottom: 320px; left: 70px; right: 70px; display: flex; justify-content: center; }}
      .sub-pill {{ position: absolute; background: rgba(15, 23, 42, 0.94); padding: 18px 34px; border-radius: 20px; font-size: 46px; font-weight: 900; opacity: 0; box-shadow: 0 15px 35px rgba(0,0,0,0.7); }}
      .hl-blue {{ background: #2563eb; padding: 4px 16px; border-radius: 12px; }}
      .hl-red {{ background: #dc2626; padding: 4px 16px; border-radius: 12px; }}
{chr(10).join(seq_css)}
    </style>
  </head>
  <body>
    <div id="scene-root" data-composition-id="scene" data-width="1080" data-height="1920" style="position: relative; width: 1080px; height: 1920px;">
      <div class="header">
        <div class="h-eyebrow">HECHO CON ANTIGRAVITY</div>
        <div class="h-title">01 Documental Tech</div>
      </div>

      <div class="carousel">
        <div id="card-0" class="doc-card"><div class="c-date">● {SEGMENTS[0][0]}</div><div class="c-icon">🖥️</div><div class="c-body">{SEGMENTS[0][1]}</div></div>
        <div id="card-1" class="doc-card"><div class="c-date">● {SEGMENTS[1][0]}</div><div class="c-icon">🌐</div><div class="c-body">{SEGMENTS[1][1]}</div></div>
        <div id="card-2" class="doc-card"><div class="c-date">● {SEGMENTS[2][0]}</div><div class="c-icon">🕸️</div><div class="c-body">{SEGMENTS[2][1]}</div></div>
        <div id="card-3" class="doc-card"><div class="c-date">● {SEGMENTS[3][0]}</div><div class="c-icon">🎧</div><div class="c-body">{SEGMENTS[3][1]}</div></div>
      </div>

      <div class="sub-wrap">
{chr(10).join(sub_divs)}
      </div>
    </div>
  </body>
</html>"""
    (ENGINE_DIR / "compositions" / "scene.html").write_text(scene_html, encoding="utf-8")

    renders_dir = ENGINE_DIR / "renders"
    if renders_dir.exists():
        for f in renders_dir.glob("*.mp4"):
            try: f.unlink()
            except Exception: pass

    env = os.environ.copy()
    env["PATH"] = f"{NODE_PATH};" + env.get("PATH", "")
    cmd = ["cmd.exe", "/c", f"set PATH={NODE_PATH};%PATH% && cd /d {ENGINE_DIR} && npx hyperframes render --gpu"]
    res = subprocess.run(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Error HyperFrames: {res.stderr}\n{res.stdout}")

    generated_mp4 = max((ENGINE_DIR / "renders").glob("*.mp4"), key=lambda p: p.stat().st_mtime)
    target_mp4 = REELS_DIR / OUTPUT_MP4
    shutil.copy2(generated_mp4, target_mp4)
    shutil.copy2(generated_mp4, SPOTIFY_REELS_DIR / OUTPUT_MP4)
    shutil.copy2(generated_mp4, DRIVE_REELS_DIR / OUTPUT_MP4)

    poster_path = REELS_DIR / f"{OUTPUT_MP4[:-4]}_poster.jpg"
    subprocess.run([
        "ffmpeg", "-y", "-ss", "00:00:02", "-i", str(target_mp4),
        "-vframes", "1", "-q:v", "2", str(poster_path)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print(f"✅ Piloto Documental listo: {target_mp4}")


if __name__ == "__main__":
    asyncio.run(main())
