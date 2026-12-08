#!/usr/bin/env python3
"""
produce_motion_explainer_pilot.py - Piloto de sia-motion-explainer (100% Código)
Combina: sia-explainer-kinetic + sia-manim-svg-traces + sia-spring-sequences
Tema: Criptografía Post-Cuántica e IA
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
TEMP_DIR = BASE_DIR / "scratch" / "motion_explainer_01"
NODE_PATH = r"C:\Carlos\nodejs"

TEMP_DIR.mkdir(parents=True, exist_ok=True)
REELS_DIR.mkdir(parents=True, exist_ok=True)
SPOTIFY_REELS_DIR.mkdir(parents=True, exist_ok=True)

VOICE = "es-MX-JorgeNeural"
RATE = "+5%"
OUTPUT_MP4 = "sIA_Motion_01_Criptografia_Post_Cuantica.mp4"

SEGMENTS = [
    "La inteligencia artificial y la computación cuántica están a punto de poner a prueba la seguridad de internet.",
    "Hoy tus cuentas bancarias dependen de números primos gigantes que una computadora normal tardaría siglos en factorizar.",
    "Pero un procesador cuántico con suficientes cúbits puede romper ese candado matemático en cuestión de horas.",
    "La respuesta ya existe: criptografía post-cuántica basada en redes geométricas de múltiples dimensiones imposibles de predecir."
]


def _dur(path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        stdout=subprocess.PIPE, text=True, check=True
    )
    return float(res.stdout.strip())


async def main():
    print("="*60)
    print("🎬 PILOTO sia-motion-explainer (100% CÓDIGO SVG + SPRING)")
    print("="*60)

    chunk_files = []
    timings = []
    cursor = 0.0
    for i, text in enumerate(SEGMENTS):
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
        f"[1:a]volume=0.028,afade=t=in:st=0:d=1.0[bg];"
        f"[0:a]apad=whole_dur={total_dur}[vox];"
        f"[vox][bg]amix=inputs=2:duration=first:dropout_transition=2:normalize=0,"
        f"loudnorm=I=-16:TP=-1.5:LRA=9[aout]",
        "-map", "[aout]", "-c:a", "libmp3lame", "-b:a", "192k",
        "-t", f"{total_dur:.2f}", str(clip_audio)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    # Secuencias spring + trazos SVG por segmento
    seq_css = []
    sub_divs = []
    for i, (st, en) in enumerate(timings):
        p_st = (st / total_dur) * 100.0
        p_in = ((st + 0.45) / total_dur) * 100.0
        p_en = (en / total_dur) * 100.0
        seq_css.append(
            f"      @keyframes seq{i} {{\n"
            f"        0%, {max(0.0, p_st - 0.1):.2f}% {{ opacity: 0; transform: scale(0.92) translateY(30px); }}\n"
            f"        {p_in:.2f}%, {p_en:.2f}% {{ opacity: 1; transform: scale(1.0) translateY(0); }}\n"
            f"        {min(100.0, p_en + 0.2):.2f}%, 100% {{ opacity: 0; transform: scale(1.04) translateY(-20px); }}\n"
            f"      }}\n"
            f"      #sc-{i}, #sub-{i} {{ animation: seq{i} {total_dur:.2f}s cubic-bezier(0.34, 1.56, 0.64, 1) forwards; }}"
        )
        sub_divs.append(f'        <div id="sub-{i}" class="sub-line">{SEGMENTS[i]}</div>')

    index_html = f"""<!doctype html>
<html lang="es" data-resolution="portrait">
  <head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
    <style>* {{ margin:0; padding:0; box-sizing:border-box; }} html, body, #root, .clip {{ width:1080px; height:1920px; overflow:hidden; background:#050507; position:relative; }} .clip {{ position:absolute; inset:0; }}</style>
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
      @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@700&family=JetBrains+Mono:wght@700;800&display=swap');
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      body {{ width: 1080px; height: 1920px; background: #050507; color: #ffffff; font-family: 'Space Grotesk', sans-serif; overflow: hidden; }}
      .grid-bg {{ position: absolute; inset: 0; background-image: linear-gradient(rgba(255,255,255,0.04) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,0.04) 1px, transparent 1px); background-size: 60px 60px; }}
      .scene-box {{ position: absolute; top: 200px; left: 60px; right: 60px; height: 1080px; opacity: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; }}
      .trace-line {{ stroke-dasharray: 1000; stroke-dashoffset: 1000; animation: drawTrace 2.4s ease-out infinite alternate; }}
      @keyframes drawTrace {{ to {{ stroke-dashoffset: 0; }} }}
      .sub-bar {{ position: absolute; bottom: 280px; left: 70px; right: 70px; min-height: 150px; background: rgba(10, 12, 18, 0.94); border: 2px solid rgba(255,255,255,0.2); border-radius: 18px; display: flex; align-items: center; justify-content: center; padding: 24px 32px; z-index: 20; }}
      .sub-line {{ position: absolute; left: 32px; right: 32px; text-align: center; font-size: 30px; font-weight: 700; line-height: 1.35; color: #ffffff; opacity: 0; }}
{chr(10).join(seq_css)}
    </style>
  </head>
  <body>
    <div id="scene-root" data-composition-id="scene" data-width="1080" data-height="1920" style="position: relative; width: 1080px; height: 1920px;">
      <div class="grid-bg"></div>

      <!-- ESCENA 0: Internet bajo amenaza -->
      <div id="sc-0" class="scene-box">
        <svg viewBox="0 0 900 900" width="900" height="900">
          <circle cx="450" cy="450" r="220" fill="none" stroke="#38bdf8" stroke-width="5" class="trace-line"/>
          <ellipse cx="450" cy="450" rx="220" ry="85" fill="none" stroke="#38bdf8" stroke-width="3" class="trace-line"/>
          <line x1="450" y1="120" x2="450" y2="230" stroke="#ef4444" stroke-width="6" class="trace-line"/>
          <text x="450" y="95" fill="#ef4444" font-family="JetBrains Mono" font-size="32" font-weight="800" text-anchor="middle">AMENAZA: IA + CUÁNTICA</text>
          <text x="450" y="460" fill="#ffffff" font-family="JetBrains Mono" font-size="36" font-weight="800" text-anchor="middle">INTERNET GLOBAL</text>
        </svg>
      </div>

      <!-- ESCENA 1: Banco + Números Primos -->
      <div id="sc-1" class="scene-box">
        <svg viewBox="0 0 900 900" width="900" height="900">
          <rect x="120" y="340" width="260" height="180" rx="16" fill="#0f172a" stroke="#facc15" stroke-width="5"/>
          <text x="250" y="440" fill="#facc15" font-family="JetBrains Mono" font-size="32" font-weight="800" text-anchor="middle">TU BANCO</text>
          <path d="M 380 430 L 520 430" stroke="#ffffff" stroke-width="6" class="trace-line"/>
          <rect x="520" y="340" width="280" height="180" rx="16" fill="#0f172a" stroke="#ffffff" stroke-width="5"/>
          <text x="660" y="420" fill="#ffffff" font-family="JetBrains Mono" font-size="28" font-weight="800" text-anchor="middle">PRIMOS RSA</text>
          <text x="660" y="465" fill="#94a3b8" font-family="JetBrains Mono" font-size="22" text-anchor="middle">(Siglos en PC)</text>
        </svg>
      </div>

      <!-- ESCENA 2: Ruptura Cuántica -->
      <div id="sc-2" class="scene-box">
        <svg viewBox="0 0 900 900" width="900" height="900">
          <rect x="100" y="340" width="260" height="180" rx="16" fill="#1e1b4b" stroke="#38bdf8" stroke-width="5"/>
          <text x="230" y="440" fill="#38bdf8" font-family="JetBrains Mono" font-size="30" font-weight="800" text-anchor="middle">⚛️ CÚBITS</text>
          <path d="M 360 430 L 520 430" stroke="#ef4444" stroke-width="8" class="trace-line"/>
          <rect x="520" y="340" width="280" height="180" rx="16" fill="#450a0a" stroke="#ef4444" stroke-width="5"/>
          <text x="660" y="420" fill="#fca5a5" font-family="JetBrains Mono" font-size="28" font-weight="800" text-anchor="middle">CANDADO ROTO</text>
          <text x="660" y="465" fill="#ef4444" font-family="JetBrains Mono" font-size="22" text-anchor="middle">(En solo horas)</text>
        </svg>
      </div>

      <!-- ESCENA 3: Redes Lattice -->
      <div id="sc-3" class="scene-box">
        <svg viewBox="0 0 900 900" width="900" height="900">
          <polygon points="450,180 700,320 700,580 450,720 200,580 200,320" fill="rgba(16,185,129,0.12)" stroke="#10b981" stroke-width="6" class="trace-line"/>
          <text x="450" y="435" fill="#34d399" font-family="JetBrains Mono" font-size="34" font-weight="800" text-anchor="middle">REDES LATTICE</text>
          <text x="450" y="485" fill="#ffffff" font-family="JetBrains Mono" font-size="24" text-anchor="middle">N-Dimensiones • Imposible de Predecir</text>
        </svg>
      </div>

      <div class="sub-bar">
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
    shutil.copy2(generated_mp4, Path(r"G:\Mi unidad\sIA_Hub\04_Reels") / OUTPUT_MP4)
    print(f"✅ Piloto sia-motion-explainer listo: {target_mp4}")


if __name__ == "__main__":
    asyncio.run(main())
