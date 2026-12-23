#!/usr/bin/env python3
"""
produce_ui_studio_pilot.py - Piloto Estilo @iamasiva ("sIA UI Studio")
Mockups macOS animados 100% en HTML/CSS + HyperFrames GPU + Edge-TTS + FFmpeg (-16 LUFS)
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
TEMP_DIR = BASE_DIR / "scratch" / "ui_studio_01"
NODE_PATH = r"C:\Carlos\nodejs"

for d in (TEMP_DIR, REELS_DIR, SPOTIFY_REELS_DIR, DRIVE_REELS_DIR):
    d.mkdir(parents=True, exist_ok=True)

VOICE = "es-MX-JorgeNeural"
RATE = "+6%"
OUTPUT_MP4 = "sIA_UI_Studio_01_Claude_vs_Gemini.mp4"

SEGMENTS = [
    "¿Cuál es mejor para programar en tu computadora: Claude o Gemini?",
    "En lugar de elegir uno solo, puedes abrir dos carpetas en tu escritorio con reglas claras.",
    "Una ventana corre Claude para arquitectura limpia, y la otra corre Gemini en Antigravity.",
    "Así comparas código en tiempo real y eliges la mejor solución sin pagar de más.",
    "Escucha más episodios técnicos en sIA Podcast y en escucha guion sia punto github punto io."
]


def _dur(path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        stdout=subprocess.PIPE, text=True, check=True
    )
    return float(res.stdout.strip())


async def main():
    print("="*60)
    print("💻 PRODUCIENDO: sIA UI Studio #01 (Estilo @iamasiva)")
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
            f"      @keyframes uiSeq{i} {{\n"
            f"        0%, {max(0.0, p_st - 0.1):.2f}% {{ opacity: 0; transform: scale(0.94) translateY(24px); }}\n"
            f"        {p_in:.2f}%, {p_en:.2f}% {{ opacity: 1; transform: scale(1.0) translateY(0); }}\n"
            f"        {min(100.0, p_en + 0.2):.2f}%, 100% {{ opacity: 0; transform: scale(1.03) translateY(-16px); }}\n"
            f"      }}\n"
            f"      #ui-{i}, #sub-{i} {{ animation: uiSeq{i} {total_dur:.2f}s cubic-bezier(0.34, 1.56, 0.64, 1) forwards; }}"
        )
        sub_divs.append(f'        <div id="sub-{i}" class="sub-line">{SEGMENTS[i]}</div>')

    index_html = f"""<!doctype html>
<html lang="es" data-resolution="portrait">
  <head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
    <style>* {{ margin:0; padding:0; box-sizing:border-box; }} html, body, #root, .clip {{ width:1080px; height:1920px; overflow:hidden; background:#090b10; position:relative; }} .clip {{ position:absolute; inset:0; }}</style>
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
      @import url('https://fonts.googleapis.com/css2?family=Inter:wght@600;700;800&family=JetBrains+Mono:wght@600;700&display=swap');
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      body {{ width: 1080px; height: 1920px; background: #090b10; color: #ffffff; font-family: 'Inter', sans-serif; overflow: hidden; }}
      .diag-bg {{ position: absolute; inset: 0; background: linear-gradient(102deg, #090b10 49.8%, rgba(255,255,255,0.08) 50%, #0d111a 50.2%); }}
      .ui-stage {{ position: absolute; top: 240px; left: 60px; right: 60px; height: 1000px; display: flex; align-items: center; justify-content: center; opacity: 0; }}
      .pill {{ display: inline-block; padding: 10px 24px; border-radius: 999px; font-weight: 800; font-size: 22px; letter-spacing: 1px; box-shadow: 0 0 25px rgba(56,189,248,0.35); }}
      .pill-orange {{ background: #ea580c; color: #fff; box-shadow: 0 0 25px rgba(234,88,12,0.45); }}
      .pill-blue {{ background: #2563eb; color: #fff; box-shadow: 0 0 25px rgba(37,99,235,0.45); }}
      .mac-win {{ width: 100%; background: #ffffff; color: #0f172a; border-radius: 22px; overflow: hidden; box-shadow: 0 30px 60px rgba(0,0,0,0.75); }}
      .mac-bar {{ background: #f1f5f9; padding: 16px 22px; display: flex; align-items: center; gap: 10px; border-bottom: 1px solid #e2e8f0; }}
      .dot {{ width: 14px; height: 14px; border-radius: 50%; }}
      .mac-body {{ padding: 36px; }}
      .prompt-box {{ background: #f8fafc; border: 2px solid #cbd5e1; border-radius: 14px; padding: 20px; font-family: 'JetBrains Mono', monospace; font-size: 22px; color: #334155; margin-top: 20px; }}
      .cursor {{ display: inline-block; width: 10px; height: 24px; background: #0f172a; vertical-align: middle; animation: blink 0.8s infinite; }}
      @keyframes blink {{ 0%, 50% {{ opacity: 1; }} 51%, 100% {{ opacity: 0; }} }}
      .sub-clean {{ position: absolute; bottom: 300px; left: 80px; right: 80px; text-align: center; z-index: 20; }}
      .sub-line {{ position: absolute; left: 0; right: 0; font-size: 36px; font-weight: 800; line-height: 1.3; color: #ffffff; text-shadow: 0 4px 18px rgba(0,0,0,0.9); opacity: 0; }}
{chr(10).join(seq_css)}
    </style>
  </head>
  <body>
    <div id="scene-root" data-composition-id="scene" data-width="1080" data-height="1920" style="position: relative; width: 1080px; height: 1920px;">
      <div class="diag-bg"></div>

      <div id="ui-0" class="ui-stage" style="gap: 40px;">
        <div style="text-align:center;">
          <div style="width:220px; height:220px; background:#fff; border-radius:42px; display:flex; align-items:center; justify-content:center; font-size:90px; box-shadow:0 0 40px rgba(234,88,12,0.5);">✳️</div>
          <div class="pill pill-orange" style="margin-top:24px;">CLAUDE</div>
        </div>
        <div style="font-size:96px; font-weight:800; color:#facc15;">?</div>
        <div style="text-align:center;">
          <div style="width:220px; height:220px; background:#fff; border-radius:42px; display:flex; align-items:center; justify-content:center; font-size:90px; box-shadow:0 0 40px rgba(37,99,235,0.5);">✦</div>
          <div class="pill pill-blue" style="margin-top:24px;">GEMINI</div>
        </div>
      </div>

      <div id="ui-1" class="ui-stage" style="flex-direction:column; gap:20px;">
        <div class="pill pill-blue">💻 TU COMPUTADOR</div>
        <div class="mac-win" style="background:#0f172a; color:#fff; border:2px solid #334155;">
          <div class="mac-bar" style="background:#1e293b; border-color:#334155;">
            <div class="dot" style="background:#ef4444;"></div><div class="dot" style="background:#facc15;"></div><div class="dot" style="background:#22c55e;"></div>
            <span style="margin-left:12px; font-size:18px; color:#94a3b8;">Finder • Escritorio</span>
          </div>
          <div class="mac-body" style="display:flex; justify-content:space-around; padding:70px 30px;">
            <div style="text-align:center;"><div style="font-size:110px;">📁</div><div class="pill pill-orange" style="margin-top:12px;">PRUEBA CLAUDE</div></div>
            <div style="text-align:center;"><div style="font-size:110px;">📁</div><div class="pill pill-blue" style="margin-top:12px;">PRUEBA GEMINI</div></div>
          </div>
        </div>
      </div>

      <div id="ui-2" class="ui-stage" style="gap: 20px;">
        <div class="mac-win" style="flex:1;">
          <div class="mac-bar"><div class="dot" style="background:#ef4444;"></div><div class="dot" style="background:#facc15;"></div><div class="dot" style="background:#22c55e;"></div><span style="margin-left:8px; font-weight:700;">Claude</span></div>
          <div class="mac-body">
            <div style="font-size:48px; text-align:center;">✳️</div>
            <div class="prompt-box">Lee REGLAS.md completo...<span class="cursor"></span></div>
          </div>
        </div>
        <div class="mac-win" style="flex:1;">
          <div class="mac-bar"><div class="dot" style="background:#ef4444;"></div><div class="dot" style="background:#facc15;"></div><div class="dot" style="background:#22c55e;"></div><span style="margin-left:8px; font-weight:700;">Antigravity</span></div>
          <div class="mac-body">
            <div style="font-size:48px; text-align:center;">✦</div>
            <div class="prompt-box">Lee REGLAS.md completo...<span class="cursor"></span></div>
          </div>
        </div>
      </div>

      <div id="ui-3" class="ui-stage" style="flex-direction:column; gap:28px;">
        <div class="pill pill-blue" style="font-size:28px; padding:14px 34px;">⚡ FLUJO EN TIEMPO REAL</div>
        <div class="mac-win" style="background:#0f172a; color:#fff; border:2px solid #22c55e; padding:50px; text-align:center;">
          <div style="font-size:42px; font-weight:800; color:#4ade80;">100% LOCAL Y GRATIS</div>
          <div style="font-size:26px; color:#cbd5e1; margin-top:16px;">sIA Podcast • Antigravity Studio</div>
        </div>
      </div>

      <div id="ui-4" class="ui-stage" style="flex-direction:column; gap:24px;">
        <div class="pill pill-orange" style="font-size:28px; padding:14px 34px;">🎧 sIA PODCAST</div>
        <div class="mac-win" style="background:#0f172a; color:#fff; border:2px solid #38bdf8; padding:50px; text-align:center;">
          <div style="font-size:38px; font-weight:800; color:#38bdf8;">escucha-sia.github.io</div>
          <div style="font-size:26px; color:#cbd5e1; margin-top:16px;">Spotify • TikTok • @sia_podcast</div>
        </div>
      </div>

      <div class="sub-clean">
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

    verify_res = subprocess.run([sys.executable, str(BASE_DIR / "scripts" / "verify_reel.py"), str(target_mp4)])
    if verify_res.returncode != 0:
        raise RuntimeError("Fallo la validación DoD en verify_reel.py")
    print(f"✅ Piloto sIA UI Studio listo: {target_mp4}")


if __name__ == "__main__":
    asyncio.run(main())
