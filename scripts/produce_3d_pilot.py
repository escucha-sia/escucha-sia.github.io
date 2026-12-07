#!/usr/bin/env python3
"""
produce_3d_pilot.py - Piloto 3D WebGL (Three.js + HyperFrames GPU)
Tema: Criptografía Post-Cuántica e IA
Motor: sia-reel-factory (1080x1920, 30fps, -16 LUFS)
"""

import os
import sys
import json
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
TEMP_DIR = BASE_DIR / "scratch" / "pilot_3d_01"
NODE_PATH = r"C:\Carlos\nodejs"

TEMP_DIR.mkdir(parents=True, exist_ok=True)
REELS_DIR.mkdir(parents=True, exist_ok=True)
SPOTIFY_REELS_DIR.mkdir(parents=True, exist_ok=True)

VOICE = "es-MX-JorgeNeural"
RATE = "+5%"
OUTPUT_MP4 = "sIA_Hybrid_01_Criptografia_Post_Cuantica.mp4"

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


def _extract_rms_30fps(wav_path: Path, total_dur: float) -> list[float]:
    import wave, struct, math
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    samples = struct.unpack(f"<{len(raw)//2}h", raw)
    fps = 30
    win = int(sr / fps)
    n_frames = int(total_dur * fps) + 1
    out = []
    for i in range(n_frames):
        s_idx = i * win
        e_idx = min(s_idx + win, len(samples))
        if s_idx >= len(samples):
            out.append(0.0)
        else:
            seg = samples[s_idx:e_idx]
            rms = math.sqrt(sum(x * x for x in seg) / max(1, len(seg)))
            out.append(round(min(1.0, rms / 6000.0), 3))
    return out


async def main():
    print("="*60)
    print("🧊 GENERANDO PILOTO 3D (THREE.JS + HYPERFRAMES GPU)")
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

    voice_wav = TEMP_DIR / "voice_only.wav"
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-ac", "1", "-ar", "16000", "-t", f"{total_dur:.2f}", str(voice_wav)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    rms_data = _extract_rms_30fps(voice_wav, total_dur)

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

    sub_css = []
    sub_divs = []
    for i, (st, en) in enumerate(timings):
        p_st = (st / total_dur) * 100.0
        p_en = (en / total_dur) * 100.0
        sub_css.append(
            f"      @keyframes subT{i} {{\n"
            f"        0%, {max(0.0, p_st - 0.1):.2f}% {{ opacity: 0; }}\n"
            f"        {p_st:.2f}%, {p_en:.2f}% {{ opacity: 1; }}\n"
            f"        {min(100.0, p_en + 0.1):.2f}%, 100% {{ opacity: 0; }}\n"
            f"      }}\n"
            f"      #sub-{i} {{ animation: subT{i} {total_dur:.2f}s linear forwards; }}"
        )
        sub_divs.append(f'        <div id="sub-{i}" class="sub-line">{SEGMENTS[i]}</div>')

    index_html = f"""<!doctype html>
<html lang="es" data-resolution="portrait">
  <head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
    <style>* {{ margin:0; padding:0; box-sizing:border-box; }} html, body, #root, .clip {{ width:1080px; height:1920px; overflow:hidden; background:#030408; position:relative; }} .clip {{ position:absolute; inset:0; }}</style>
  </head>
  <body>
    <div id="root" data-composition-id="sia_reel_factory" data-no-timeline data-start="0" data-duration="{total_dur:.2f}" data-width="1080" data-height="1920">
      <audio id="bg-audio" class="clip" data-start="0" data-duration="{total_dur:.2f}" data-track-index="0" data-volume="1.0" src="assets/current_clip.mp3"></audio>
      <div id="main-scene" class="clip" data-composition-id="scene" data-composition-src="compositions/scene.html" data-start="0" data-duration="{total_dur:.2f}" data-track-index="1"></div>
    </div>
  </body>
</html>"""
    (ENGINE_DIR / "index.html").write_text(index_html, encoding="utf-8")

    rms_json = json.dumps(rms_data)
    timings_json = json.dumps(timings)

    diagram_css = []
    for i, (st, en) in enumerate(timings):
        p_st = (st / total_dur) * 100.0
        p_en = (en / total_dur) * 100.0
        diagram_css.append(
            f"      @keyframes diagK{i} {{\n"
            f"        0%, {max(0.0, p_st - 0.1):.2f}% {{ opacity: 0; transform: translateY(16px); }}\n"
            f"        {p_st:.2f}%, {p_en:.2f}% {{ opacity: 1; transform: translateY(0); }}\n"
            f"        {min(100.0, p_en + 0.1):.2f}%, 100% {{ opacity: 0; transform: translateY(-16px); }}\n"
            f"      }}\n"
            f"      #diag-{i} {{ animation: diagK{i} {total_dur:.2f}s linear forwards; }}"
        )

    bg_css = []
    bg_divs = []
    for i, (st, en) in enumerate(timings):
        p_st = (st / total_dur) * 100.0
        p_en = (en / total_dur) * 100.0
        bg_css.append(
            f"      @keyframes bgK{i} {{\n"
            f"        0%, {max(0.0, p_st - 0.1):.2f}% {{ opacity: 0; transform: scale(1.0); }}\n"
            f"        {p_st:.2f}% {{ opacity: 1; transform: scale(1.02); }}\n"
            f"        {p_en:.2f}% {{ opacity: 1; transform: scale(1.10); }}\n"
            f"        {min(100.0, p_en + 0.1):.2f}%, 100% {{ opacity: 0; transform: scale(1.12); }}\n"
            f"      }}\n"
            f"      #bg-{i} {{ animation: bgK{i} {total_dur:.2f}s linear forwards; }}"
        )
        bg_divs.append(f'      <img id="bg-{i}" class="bg-img" src="../assets/crypto_{i+1}.jpg" />')

    scene_html = f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@700&family=JetBrains+Mono:wght@700;800&display=swap');
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      body {{ width: 1080px; height: 1920px; background: #030408; color: #ffffff; font-family: 'Space Grotesk', sans-serif; overflow: hidden; }}
      .bg-img {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; opacity: 0; }}
      .vignette {{ position: absolute; inset: 0; background: linear-gradient(180deg, rgba(3,4,8,0.65) 0%, rgba(3,4,8,0.1) 45%, rgba(3,4,8,0.85) 100%); z-index: 5; }}
      .diag-layer {{ position: absolute; top: 180px; left: 60px; right: 60px; display: flex; flex-direction: column; align-items: center; gap: 22px; z-index: 15; opacity: 0; }}
      .diag-tag {{ font-family: 'JetBrains Mono', monospace; font-size: 22px; font-weight: 800; padding: 10px 24px; border-radius: 999px; border: 2px solid #38bdf8; background: rgba(2, 132, 199, 0.35); letter-spacing: 2px; }}
      .diag-flow {{ display: flex; align-items: center; justify-content: center; gap: 18px; width: 100%; margin-top: 10px; }}
      .diag-box {{ background: rgba(15, 23, 42, 0.90); border: 2px solid #ffffff; border-radius: 16px; padding: 18px 24px; font-family: 'JetBrains Mono', monospace; font-size: 24px; font-weight: 800; text-align: center; min-width: 240px; }}
      .diag-arrow {{ font-size: 36px; font-weight: 900; color: #facc15; }}
      .sub-bar {{ position: absolute; bottom: 290px; left: 70px; right: 70px; min-height: 140px; background: rgba(6, 8, 14, 0.92); border: 1px solid rgba(56, 189, 248, 0.35); border-radius: 16px; display: flex; align-items: center; justify-content: center; padding: 24px 32px; z-index: 20; }}
      .sub-line {{ position: absolute; left: 32px; right: 32px; text-align: center; font-size: 30px; font-weight: 700; line-height: 1.35; color: #ffffff; opacity: 0; }}
{chr(10).join(bg_css)}
{chr(10).join(sub_css)}
{chr(10).join(diagram_css)}
    </style>
  </head>
  <body>
    <div id="scene-root" data-composition-id="scene" data-width="1080" data-height="1920" style="position: relative; width: 1080px; height: 1920px;">
{chr(10).join(bg_divs)}
      <div class="vignette"></div>

      <div id="diag-0" class="diag-layer">
        <div class="diag-tag">01 • AMENAZA GLOBAL</div>
        <div class="diag-flow">
          <div class="diag-box" style="border-color:#38bdf8;">🌐 INTERNET</div>
          <div class="diag-arrow">⚡▶</div>
          <div class="diag-box" style="border-color:#ef4444; color:#fca5a5;">IA + CUÁNTICA</div>
        </div>
      </div>

      <div id="diag-1" class="diag-layer">
        <div class="diag-tag" style="border-color:#facc15; color:#facc15;">02 • CRIPTOGRAFÍA ACTUAL (RSA)</div>
        <div class="diag-flow">
          <div class="diag-box" style="border-color:#facc15;">🏦 TU BANCO</div>
          <div class="diag-arrow">🔑▶</div>
          <div class="diag-box">NÚMEROS PRIMOS<br/><span style="font-size:18px; color:#94a3b8;">(Siglos en PC normal)</span></div>
        </div>
      </div>

      <div id="diag-2" class="diag-layer">
        <div class="diag-tag" style="border-color:#ef4444; color:#fca5a5;">03 • RUPTURA CUÁNTICA</div>
        <div class="diag-flow">
          <div class="diag-box" style="border-color:#ef4444;">⚛️ CÚBITS</div>
          <div class="diag-arrow" style="color:#ef4444;">💥▶</div>
          <div class="diag-box" style="border-color:#ef4444; color:#fca5a5;">CANDADO ROTO<br/><span style="font-size:18px;">(En solo horas)</span></div>
        </div>
      </div>

      <div id="diag-3" class="diag-layer">
        <div class="diag-tag" style="border-color:#10b981; color:#34d399;">04 • SOLUCIÓN POST-CUÁNTICA</div>
        <div class="diag-flow">
          <div class="diag-box" style="border-color:#10b981;">🧊 REDES LATTICE</div>
          <div class="diag-arrow" style="color:#10b981;">🛡️▶</div>
          <div class="diag-box" style="border-color:#10b981; color:#34d399;">LLAVE SEGURA<br/><span style="font-size:18px;">(N-Dimensiones)</span></div>
        </div>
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
    print(f"✅ Piloto 3D listo: {target_mp4}")


if __name__ == "__main__":
    asyncio.run(main())
