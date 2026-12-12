#!/usr/bin/env python3
"""
produce_datonauta_pilot.py - Piloto Estilo Caricatura 2D + Datos (100% Código SVG + Spring)
Personaje 2D animado por código con rebote rítmico, lip-sync RMS y cambios de expresión.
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
TEMP_DIR = BASE_DIR / "scratch" / "datonauta_01"
NODE_PATH = r"C:\Carlos\nodejs"

for d in (TEMP_DIR, REELS_DIR, SPOTIFY_REELS_DIR, DRIVE_REELS_DIR):
    d.mkdir(parents=True, exist_ok=True)

VOICE = "es-MX-JorgeNeural"
RATE = "+6%"
OUTPUT_MP4 = "sIA_Datonauta_01_Datos_IA.mp4"

SEGMENTS = [
    "¡Hola datonautas! Tres datos rápidos de inteligencia artificial que parecen ciencia ficción, pero ya pasan hoy.",
    "Dato uno: tu teléfono puede reconocer tu estado de ánimo solo por la velocidad a la que tecleas en la pantalla.",
    "Dato dos: existen modelos de voz que clonan tu timbre con apenas tres segundos de audio de cualquier nota de voz.",
    "Dato tres: las inteligencias artificiales ya entrenan a otras inteligencias artificiales sin intervención humana.",
    "¿Cuál de estos tres datos te sorprendió más? Suscríbete a sIA Podcast para más cápsulas."
]


def _dur(path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        stdout=subprocess.PIPE, text=True, check=True
    )
    return float(res.stdout.strip())


def _extract_rms_sync(wav_path: Path, total_dur: float, step_s: float = 0.1) -> tuple[str, str]:
    import wave, struct, math
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    samples = struct.unpack(f"<{len(raw)//2}h", raw)
    win = int(sr * step_s)
    lip_lines = []
    bounce_lines = []
    n_steps = int(total_dur / step_s)
    for i in range(n_steps + 1):
        t = min(i * step_s, total_dur)
        pct = (t / total_dur) * 100.0
        s_idx = i * win
        e_idx = min(s_idx + win, len(samples))
        rms = math.sqrt(sum(x * x for x in samples[s_idx:e_idx]) / max(1, e_idx - s_idx)) if s_idx < len(samples) else 0.0
        is_open = 1 if rms > 900 else 0
        lip_lines.append(f"        {pct:.2f}% {{ opacity: {is_open}; }}")
        if rms > 900:
            ty = -abs(math.sin(i * 1.2)) * 14.0
            rot = math.sin(i * 0.7) * 3.0
        else:
            ty = 0.0
            rot = 0.0
        bounce_lines.append(f"        {pct:.2f}% {{ transform: translateY({ty:.1f}px) rotate({rot:.2f}deg); }}")
    return "\n".join(lip_lines), "\n".join(bounce_lines)


async def main():
    print("="*60)
    print("🚀 PRODUCIENDO: sIA Datonauta #01 (2D Caricatura SVG + Lip-Sync)")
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
    lip_kf, bounce_kf = _extract_rms_sync(voice_wav, total_dur)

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

    cards = [
        ("🚀 DATOS DE IA", "3 Curiosidades Reales"),
        ("📱 DATO #1", "Tu teclado revela tu estado de ánimo"),
        ("🎙️ DATO #2", "Clonan tu voz con 3 segundos"),
        ("🤖 DATO #3", "IAs entrenando a otras IAs"),
        ("🎧 sIA PODCAST", "Suscríbete para más cápsulas")
    ]
    seq_css = []
    card_divs = []
    sub_divs = []
    for i, (st, en) in enumerate(timings):
        p_st = (st / total_dur) * 100.0
        p_in = ((st + 0.35) / total_dur) * 100.0
        p_en = (en / total_dur) * 100.0
        seq_css.append(
            f"      @keyframes seqD{i} {{\n"
            f"        0%, {max(0.0, p_st - 0.1):.2f}% {{ opacity: 0; transform: scale(0.92) translateY(20px); }}\n"
            f"        {p_in:.2f}%, {p_en:.2f}% {{ opacity: 1; transform: scale(1.0) translateY(0); }}\n"
            f"        {min(100.0, p_en + 0.2):.2f}%, 100% {{ opacity: 0; transform: scale(1.03) translateY(-15px); }}\n"
            f"      }}\n"
            f"      #card-{i}, #sub-{i} {{ animation: seqD{i} {total_dur:.2f}s cubic-bezier(0.34, 1.56, 0.64, 1) forwards; }}"
        )
        card_divs.append(f'      <div id="card-{i}" class="top-card"><div class="c-tag">{cards[i][0]}</div><div class="c-title">{cards[i][1]}</div></div>')
        sub_divs.append(f'        <div id="sub-{i}" class="sub-line">{SEGMENTS[i]}</div>')

    index_html = f"""<!doctype html>
<html lang="es" data-resolution="portrait">
  <head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
    <style>* {{ margin:0; padding:0; box-sizing:border-box; }} html, body, #root, .clip {{ width:1080px; height:1920px; overflow:hidden; background:#090d16; position:relative; }} .clip {{ position:absolute; inset:0; }}</style>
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
      @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@800;900&family=Space+Grotesk:wght@700&display=swap');
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      body {{ width: 1080px; height: 1920px; background: radial-gradient(circle at 50% 45%, #172554 0%, #090d16 75%); color: #ffffff; font-family: 'Space Grotesk', sans-serif; overflow: hidden; }}
      .top-card {{ position: absolute; top: 190px; left: 70px; right: 70px; background: rgba(15, 23, 42, 0.92); border: 3px solid #38bdf8; border-radius: 24px; padding: 28px 34px; text-align: center; opacity: 0; box-shadow: 0 18px 40px rgba(0,0,0,0.6); }}
      .c-tag {{ font-size: 24px; font-weight: 900; color: #facc15; letter-spacing: 2px; margin-bottom: 8px; }}
      .c-title {{ font-family: 'Montserrat', sans-serif; font-size: 40px; font-weight: 900; line-height: 1.15; }}
      .char-wrap {{ position: absolute; top: 520px; left: 50%; margin-left: -260px; width: 520px; height: 640px; transform-origin: center bottom; animation: charBounce {total_dur:.2f}s linear forwards; }}
      .mouth-open {{ opacity: 0; animation: lipSync {total_dur:.2f}s steps(1, end) forwards; }}
      .sub-bar {{ position: absolute; bottom: 290px; left: 70px; right: 70px; min-height: 150px; background: rgba(10, 12, 18, 0.94); border: 2px solid rgba(255,255,255,0.22); border-radius: 18px; display: flex; align-items: center; justify-content: center; padding: 24px 32px; z-index: 20; }}
      .sub-line {{ position: absolute; left: 32px; right: 32px; text-align: center; font-size: 30px; font-weight: 700; line-height: 1.35; color: #ffffff; opacity: 0; }}
      @keyframes lipSync {{
{lip_kf}
      }}
      @keyframes charBounce {{
{bounce_kf}
      }}
{chr(10).join(seq_css)}
    </style>
  </head>
  <body>
    <div id="scene-root" data-composition-id="scene" data-width="1080" data-height="1920" style="position: relative; width: 1080px; height: 1920px;">
{chr(10).join(card_divs)}

      <!-- Personaje Caricatura 2D (Datonauta SVG) -->
      <div class="char-wrap">
        <svg viewBox="0 0 520 640" width="520" height="640">
          <!-- Antena -->
          <line x1="260" y1="30" x2="260" y2="95" stroke="#38bdf8" stroke-width="10" stroke-linecap="round"/>
          <circle cx="260" cy="24" r="16" fill="#facc15" stroke="#000" stroke-width="5"/>
          <!-- Casco / Cabeza -->
          <rect x="110" y="95" width="300" height="260" rx="70" fill="#e2e8f0" stroke="#000000" stroke-width="10"/>
          <!-- Visor oscuro -->
          <rect x="145" y="140" width="230" height="150" rx="40" fill="#0f172a" stroke="#38bdf8" stroke-width="6"/>
          <!-- Ojos expresivos -->
          <circle cx="215" cy="195" r="22" fill="#38bdf8"/>
          <circle cx="222" cy="188" r="7" fill="#ffffff"/>
          <circle cx="305" cy="195" r="22" fill="#38bdf8"/>
          <circle cx="312" cy="188" r="7" fill="#ffffff"/>
          <!-- Boca cerrada -->
          <line x1="230" y1="252" x2="290" y2="252" stroke="#facc15" stroke-width="8" stroke-linecap="round"/>
          <!-- Boca abierta sincronizada al RMS -->
          <ellipse class="mouth-open" cx="260" cy="252" rx="28" ry="18" fill="#ef4444" stroke="#facc15" stroke-width="5"/>
          <!-- Cuerpo traje espacial -->
          <rect x="145" y="365" width="230" height="210" rx="45" fill="#0284c7" stroke="#000000" stroke-width="10"/>
          <rect x="200" y="420" width="120" height="75" rx="16" fill="#0f172a" stroke="#38bdf8" stroke-width="4"/>
          <text x="260" y="467" fill="#facc15" font-family="Montserrat" font-size="28" font-weight="900" text-anchor="middle">sIA</text>
          <!-- Brazos -->
          <rect x="75" y="385" width="60" height="140" rx="28" fill="#e2e8f0" stroke="#000" stroke-width="8"/>
          <rect x="385" y="385" width="60" height="140" rx="28" fill="#e2e8f0" stroke="#000" stroke-width="8"/>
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

    # Poster frame + Validación DoD obligatoria
    poster_path = REELS_DIR / f"{OUTPUT_MP4[:-4]}_poster.jpg"
    subprocess.run([
        "ffmpeg", "-y", "-ss", "00:00:02", "-i", str(target_mp4),
        "-vframes", "1", "-q:v", "2", str(poster_path)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    verify_res = subprocess.run([sys.executable, str(BASE_DIR / "scripts" / "verify_reel.py"), str(target_mp4)])
    if verify_res.returncode != 0:
        raise RuntimeError("Fallo la validación DoD en verify_reel.py")
    print(f"✅ Capítulo Datonauta validado y listo: {target_mp4}")


if __name__ == "__main__":
    asyncio.run(main())
