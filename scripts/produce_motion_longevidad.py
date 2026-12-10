#!/usr/bin/env python3
"""
produce_motion_longevidad.py - Episodio sia-motion-explainer (100% Código)
Tema: IA y Longevidad (Reprogramación Celular / Retro Biosciences / OpenAI)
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
TEMP_DIR = BASE_DIR / "scratch" / "motion_longevidad_02"
NODE_PATH = r"C:\Carlos\nodejs"

for d in (TEMP_DIR, REELS_DIR, SPOTIFY_REELS_DIR, DRIVE_REELS_DIR):
    d.mkdir(parents=True, exist_ok=True)

VOICE = "es-MX-JorgeNeural"
RATE = "+5%"
OUTPUT_MP4 = "sIA_Motion_02_IA_y_Longevidad.mp4"

SEGMENTS = [
    "Sam Altman invirtió ciento ochenta millones de dólares para intentar revertir el envejecimiento usando inteligencia artificial.",
    "La clave está en la reprogramación celular: resetear células viejas para que vuelvan a comportarse como células jóvenes.",
    "Modelos de I A diseñan proteínas llamadas factores de Yamanaka mil veces más rápido que cualquier laboratorio humano.",
    "Pero hay un límite peligroso: si borras demasiada memoria celular, la célula pierde su identidad y puede volverse cancerosa.",
    "El reto real de la longevidad no es vivir para siempre, sino reparar el reloj biológico sin romper el código de la vida."
]


def _dur(path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        stdout=subprocess.PIPE, text=True, check=True
    )
    return float(res.stdout.strip())


async def main():
    print("="*60)
    print("🧬 PRODUCIENDO: sIA Motion #02 - IA y Longevidad")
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

    seq_css = []
    sub_divs = []
    for i, (st, en) in enumerate(timings):
        p_st = (st / total_dur) * 100.0
        p_in = ((st + 0.4) / total_dur) * 100.0
        p_en = (en / total_dur) * 100.0
        seq_css.append(
            f"      @keyframes seq{i} {{\n"
            f"        0%, {max(0.0, p_st - 0.1):.2f}% {{ opacity: 0; transform: scale(0.92) translateY(28px); }}\n"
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
      .trace-line {{ stroke-dasharray: 1000; stroke-dashoffset: 1000; animation: drawTrace 2.2s ease-out infinite alternate; }}
      @keyframes drawTrace {{ to {{ stroke-dashoffset: 0; }} }}
      .sub-bar {{ position: absolute; bottom: 280px; left: 70px; right: 70px; min-height: 150px; background: rgba(10, 12, 18, 0.94); border: 2px solid rgba(255,255,255,0.2); border-radius: 18px; display: flex; align-items: center; justify-content: center; padding: 24px 32px; z-index: 20; }}
      .sub-line {{ position: absolute; left: 32px; right: 32px; text-align: center; font-size: 30px; font-weight: 700; line-height: 1.35; color: #ffffff; opacity: 0; }}
{chr(10).join(seq_css)}
    </style>
  </head>
  <body>
    <div id="scene-root" data-composition-id="scene" data-width="1080" data-height="1920" style="position: relative; width: 1080px; height: 1920px;">
      <div class="grid-bg"></div>

      <!-- ESCENA 0: Inversión $180M -->
      <div id="sc-0" class="scene-box">
        <svg viewBox="0 0 900 900" width="900" height="900">
          <circle cx="450" cy="450" r="230" fill="rgba(250,204,21,0.08)" stroke="#facc15" stroke-width="6" class="trace-line"/>
          <text x="450" y="420" fill="#facc15" font-family="JetBrains Mono" font-size="76" font-weight="800" text-anchor="middle">$180M</text>
          <text x="450" y="490" fill="#ffffff" font-family="JetBrains Mono" font-size="28" font-weight="700" text-anchor="middle">SAM ALTMAN • LONGEVIDAD + IA</text>
        </svg>
      </div>

      <!-- ESCENA 1: Reprogramación Celular -->
      <div id="sc-1" class="scene-box">
        <svg viewBox="0 0 900 900" width="900" height="900">
          <circle cx="220" cy="450" r="110" fill="#1e293b" stroke="#94a3b8" stroke-width="5"/>
          <text x="220" y="460" fill="#94a3b8" font-family="JetBrains Mono" font-size="26" font-weight="800" text-anchor="middle">VIEJA</text>
          <path d="M 340 450 L 560 450" stroke="#38bdf8" stroke-width="8" class="trace-line"/>
          <circle cx="680" cy="450" r="110" fill="#064e3b" stroke="#10b981" stroke-width="6"/>
          <text x="680" y="460" fill="#34d399" font-family="JetBrains Mono" font-size="26" font-weight="800" text-anchor="middle">JOVEN</text>
          <text x="450" y="250" fill="#38bdf8" font-family="JetBrains Mono" font-size="30" font-weight="800" text-anchor="middle">REPROGRAMACIÓN CELULAR</text>
        </svg>
      </div>

      <!-- ESCENA 2: Factores de Yamanaka 1000x -->
      <div id="sc-2" class="scene-box">
        <svg viewBox="0 0 900 900" width="900" height="900">
          <polygon points="450,180 710,450 450,720 190,450" fill="rgba(56,189,248,0.1)" stroke="#38bdf8" stroke-width="6" class="trace-line"/>
          <text x="450" y="430" fill="#ffffff" font-family="JetBrains Mono" font-size="48" font-weight="800" text-anchor="middle">1000x</text>
          <text x="450" y="490" fill="#38bdf8" font-family="JetBrains Mono" font-size="26" font-weight="700" text-anchor="middle">FACTORES DE YAMANAKA POR IA</text>
        </svg>
      </div>

      <!-- ESCENA 3: Riesgo de Cáncer -->
      <div id="sc-3" class="scene-box">
        <svg viewBox="0 0 900 900" width="900" height="900">
          <polygon points="450,190 720,660 180,660" fill="rgba(239,68,68,0.14)" stroke="#ef4444" stroke-width="7" class="trace-line"/>
          <text x="450" y="510" fill="#ef4444" font-family="JetBrains Mono" font-size="88" font-weight="800" text-anchor="middle">!</text>
          <text x="450" y="610" fill="#fca5a5" font-family="JetBrains Mono" font-size="28" font-weight="800" text-anchor="middle">RIESGO: PÉRDIDA DE IDENTIDAD</text>
        </svg>
      </div>

      <!-- ESCENA 4: Reloj Biológico -->
      <div id="sc-4" class="scene-box">
        <svg viewBox="0 0 900 900" width="900" height="900">
          <circle cx="450" cy="450" r="220" fill="none" stroke="#10b981" stroke-width="6" class="trace-line"/>
          <line x1="450" y1="450" x2="450" y2="280" stroke="#ffffff" stroke-width="6"/>
          <line x1="450" y1="450" x2="570" y2="450" stroke="#facc15" stroke-width="6"/>
          <text x="450" y="740" fill="#34d399" font-family="JetBrains Mono" font-size="28" font-weight="800" text-anchor="middle">REPARAR EL RELOJ BIOLÓGICO</text>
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
    shutil.copy2(generated_mp4, DRIVE_REELS_DIR / OUTPUT_MP4)
    print(f"✅ Episodio listo: {target_mp4}")


if __name__ == "__main__":
    asyncio.run(main())
