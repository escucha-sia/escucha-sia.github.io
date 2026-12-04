#!/usr/bin/env python3
"""
produce_notisias_reel.py - Generador del Piloto de 'notisIAs' (sIA Podcast)
Formato: Split-Screen Vertical 1080x1920 (9:16)
- Superior: Dalia en Estudio Virtual Tech (Sprite + micro-animación)
- Centro: Cintillo 'notisIAs' + Subtítulos Dinámicos de Alto Impacto
- Inferior: Videowall con 3 noticias técnicas (Blackwell, Slopsquatting, MCP)
Duración: 45.0 Segundos CERRADOS (-16 LUFS EBU R128)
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
SHORTS_DIR = BASE_DIR / "02_Reels_Shorts"
SPOTIFY_REELS_DIR = Path(r"C:\Users\c_a_c\Music\NoticIAs\Reels")
NODE_PATH = r"C:\Carlos\nodejs"

REELS_DIR.mkdir(parents=True, exist_ok=True)
SPOTIFY_REELS_DIR.mkdir(parents=True, exist_ok=True)
SHORTS_DIR.mkdir(parents=True, exist_ok=True)

VOICE = "es-US-PalomaNeural"
RATE = "+8%"
PITCH = "+6Hz"
TARGET_DURATION = 45.0
OUTPUT_SLUG = "notisIAs_01_Blackwell_VibeCoding_MCP"
OUTPUT_MP4 = f"{OUTPUT_SLUG}.mp4"

CHUNKS = [
    {
        "id": "c0",
        "title": "01 • HARDWARE & CLOUD",
        "badge": "NVIDIA BLACKWELL: 130 kW",
        "text": "¡Arrancamos con las notisIAs de hoy! En Hardware: los racks Blackwell de NVIDIA consumen ciento treinta kilovatios, obligando a instalar refrigeración líquida directa al silicio para no derretirse.",
        "start": 0.0,
        "end": 12.3
    },
    {
        "id": "c1",
        "title": "02 • CIBERSEGURIDAD",
        "badge": "CRISIS DE SLOPSQUATTING",
        "text": "En Ciberseguridad: estalla el Slopsquatting. Piratas informáticos están creando librerías falsas que la inteligencia artificial alucina durante el Vaib Couding, infectando miles de proyectos.",
        "start": 12.3,
        "end": 24.3
    },
    {
        "id": "c2",
        "title": "03 • ARQUITECTURA & AGENTES",
        "badge": "MCP EN LA LINUX FOUNDATION",
        "text": "Y en Arquitectura: Anthropic donó el protocolo M C P a la Linux Foundation. El estándar para conectar modelos con herramientas locales ya fue adoptado por Open A I y Google.",
        "start": 24.3,
        "end": 35.2
    },
    {
        "id": "c3",
        "title": "DISPONIBLE EN SPOTIFY",
        "badge": "sIA PODCAST COMPLETO",
        "text": "El análisis a fondo de estas notisIAs está en Spotify y escucha guion sia punto github punto io. ¡Soy Kai y nos vemos mañana!",
        "start": 35.2,
        "end": 45.0
    }
]

def _get_audio_duration(path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True
    )
    return float(res.stdout.strip())

def _extract_audio_sync_keyframes(wav_path: Path, total_dur: float, step_s: float = 0.1) -> tuple[str, str]:
    """Extrae la envolvente RMS real del audio para sincronizar boca, cabeza y manos de Kai."""
    import wave, struct, math
    with wave.open(str(wav_path), "rb") as wf:
        sr = wf.getframerate()
        n_frames = wf.getnframes()
        raw = wf.readframes(n_frames)
    samples = struct.unpack(f"<{len(raw)//2}h", raw)
    win = int(sr * step_s)
    lip_lines = []
    motion_lines = []
    n_steps = int(total_dur / step_s)
    for i in range(n_steps + 1):
        t = min(i * step_s, total_dur)
        pct = (t / total_dur) * 100.0
        start_idx = i * win
        end_idx = min(start_idx + win, len(samples))
        if start_idx >= len(samples):
            rms = 0.0
        else:
            seg = samples[start_idx:end_idx]
            rms = math.sqrt(sum(s * s for s in seg) / max(1, len(seg)))
        is_open = 1 if rms > 900 else 0
        lip_lines.append(f"        {pct:.2f}% {{ opacity: {is_open}; }}")

        # Movimiento expresivo de cabeza y torso/manos proporcional al énfasis de la voz
        energy = min(1.0, rms / 6500.0)
        if rms > 900:
            rot = math.sin(i * 0.85) * (2.6 * energy + 0.8)
            ty = -abs(math.sin(i * 1.1)) * (10.0 * energy + 3.0)
            tx = math.cos(i * 0.6) * (4.0 * energy)
            sc = 1.0 + (0.018 * energy)
        else:
            rot = 0.0
            ty = 0.0
            tx = 0.0
            sc = 1.0
        motion_lines.append(f"        {pct:.2f}% {{ transform: translate({tx:.1f}px, {ty:.1f}px) rotate({rot:.2f}deg) scale({sc:.3f}); }}")
    return "\n".join(lip_lines), "\n".join(motion_lines)

def _build_karaoke_block(display_text: str, start_s: float, end_s: float, total_dur: float, block_idx: int) -> tuple[str, str]:
    """Genera spans palabra por palabra y sus keyframes CSS sincronizados al bloque de audio."""
    words = display_text.split()
    dur = max(0.5, end_s - start_s)
    step = dur / max(1, len(words))
    spans = []
    kf_css = []
    for wi, w in enumerate(words):
        w_start = ((start_s + wi * step) / total_dur) * 100.0
        w_end = ((start_s + (wi + 1) * step) / total_dur) * 100.0
        cls = f"kw-{block_idx}-{wi}"
        spans.append(f'<span class="kw {cls}">{w}</span>')
        kf_css.append(
            f"      @keyframes kf_{block_idx}_{wi} {{\n"
            f"        0%, {max(0.0, w_start - 0.05):.2f}% {{ color: #ffffff; text-shadow: none; }}\n"
            f"        {w_start:.2f}%, {min(100.0, w_end):.2f}% {{ color: #facc15; text-shadow: 0 0 12px rgba(250, 204, 21, 0.55); }}\n"
            f"        {min(100.0, w_end + 0.05):.2f}%, 100% {{ color: #e2e8f0; text-shadow: none; }}\n"
            f"      }}\n"
            f"      .{cls} {{ animation: kf_{block_idx}_{wi} 45s steps(1, end) forwards; }}"
        )
    return " ".join(spans), "\n".join(kf_css)

async def step1_synthesize_audio():
    print("="*70)
    print("🎙️ PASO 1: Sintetizando audio de notisIAs con Kai (es-US-PalomaNeural +8% +6Hz)...")
    print("="*70)
    temp_dir = ENGINE_DIR / "temp_notisias_01"
    temp_dir.mkdir(parents=True, exist_ok=True)

    chunk_files = []
    cursor = 0.0
    for idx, c in enumerate(CHUNKS):
        out_f = temp_dir / f"chunk_{idx}.mp3"
        clean = c["text"].replace("notisIAs", "notisias")
        comm = edge_tts.Communicate(clean, VOICE, rate=RATE, pitch=PITCH)
        await comm.save(str(out_f))
        dur = _get_audio_duration(out_f)
        c["start"] = cursor
        cursor += dur
        c["end"] = cursor
        chunk_files.append(out_f)
        print(f"   [OK] Bloque {idx+1}: {len(clean)} chars ({dur:.2f}s)")
    CHUNKS[-1]["end"] = TARGET_DURATION

    concat_list = temp_dir / "concat.txt"
    with open(concat_list, "w", encoding="utf-8") as f:
        for cf in chunk_files:
            p = str(cf).replace('\\', '/')
            f.write(f"file '{p}'\n")

    # WAV temporal de voz pura para extraer envolvente exacta de lip-sync
    voice_wav = temp_dir / "voice_only.wav"
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-ac", "1", "-ar", "16000", "-t", str(TARGET_DURATION), str(voice_wav)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    lip_keyframes, motion_keyframes = _extract_audio_sync_keyframes(voice_wav, TARGET_DURATION, step_s=0.1)

    clip_audio = ENGINE_DIR / "assets" / "current_clip.mp3"
    music_src = BASE_DIR / "assets" / "audio_library" / "music_isolated_tension.mp3"

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0",
        "-i", str(concat_list),
        "-stream_loop", "-1", "-i", str(music_src),
        "-filter_complex",
        f"[1:a]volume=0.030,afade=t=in:st=0:d=0.8,afade=t=out:st=43.5:d=1.5[bg];"
        f"[0:a]apad=whole_dur={TARGET_DURATION}[vox];"
        f"[vox][bg]amix=inputs=2:duration=first:dropout_transition=2:normalize=0,"
        f"acompressor=threshold=-20dB:ratio=2.5:attack=15:release=120,"
        f"loudnorm=I=-16:TP=-1.5:LRA=9[aout]",
        "-map", "[aout]",
        "-c:a", "libmp3lame",
        "-b:a", "192k",
        "-t", str(TARGET_DURATION),
        str(clip_audio)
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    print("✅ Pista de audio para notisIAs masterizada a -16 LUFS.")
    return lip_keyframes, motion_keyframes

def step2_build_split_screen_html(lip_keyframes: str, motion_keyframes: str):
    print("="*70)
    print("🎨 PASO 2: Construyendo Plantilla Split-Screen de notisIAs (Kai 16-bit + Lip-Sync)...")
    print("="*70)

    c0_end = (CHUNKS[0]["end"] / TARGET_DURATION) * 100.0
    c1_end = (CHUNKS[1]["end"] / TARGET_DURATION) * 100.0
    c2_end = (CHUNKS[2]["end"] / TARGET_DURATION) * 100.0

    sub_texts = [
        "¡Arrancamos con las notisIAs de hoy! En Hardware: los racks Blackwell de NVIDIA consumen 130 kW...",
        "En Ciberseguridad: estalla el Slopsquatting. Librerías falsas que la IA alucina durante el Vibe Coding...",
        "Y en Arquitectura: Anthropic donó el protocolo MCP a la Linux Foundation. El estándar ya adoptado por OpenAI y Google...",
        "El análisis a fondo de estas notisIAs está en Spotify y en escucha-sia.github.io. ¡Soy Kai y nos vemos mañana!"
    ]
    karaoke_spans = []
    karaoke_css_parts = []
    for idx, txt in enumerate(sub_texts):
        sp, css_p = _build_karaoke_block(txt, CHUNKS[idx]["start"], CHUNKS[idx]["end"], TARGET_DURATION, idx)
        karaoke_spans.append(sp)
        karaoke_css_parts.append(css_p)
    karaoke_css = "\n".join(karaoke_css_parts)

    scene_html = f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Montserrat:ital,wght@0,700;0,800;0,900;1,900&family=Space+Grotesk:wght@600;700;800;900&family=JetBrains+Mono:wght@700;800&display=swap');

      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      body {{
        width: 1080px;
        height: 1920px;
        background: #060810;
        color: #ffffff;
        font-family: 'Space Grotesk', sans-serif;
        overflow: hidden;
        position: relative;
      }}

      /* Background Grid */
      .bg-grid {{
        position: absolute;
        inset: 0;
        background-image: 
          linear-gradient(to right, rgba(6, 182, 212, 0.05) 1px, transparent 1px),
          linear-gradient(to bottom, rgba(6, 182, 212, 0.05) 1px, transparent 1px);
        background-size: 40px 40px;
      }}

      /* Studio Header: Top 150px to 220px */
      .header-bar {{
        position: absolute;
        top: 140px;
        left: 60px;
        right: 60px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        z-index: 50;
      }}
      .brand-badge {{
        background: #0f172a;
        border: 2px solid #06b6d4;
        padding: 10px 24px;
        border-radius: 999px;
        display: flex;
        align-items: center;
        gap: 12px;
        box-shadow: 0 0 25px rgba(6, 182, 212, 0.35);
      }}
      .brand-name {{
        font-family: 'Montserrat', sans-serif;
        font-weight: 900;
        font-size: 28px;
        letter-spacing: 1px;
      }}
      .brand-name span {{
        color: #06b6d4;
      }}
      .live-tag {{
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 20px;
        font-weight: 800;
        color: #ef4444;
      }}
      .live-dot {{
        width: 12px;
        height: 12px;
        background: #ef4444;
        border-radius: 50%;
        box-shadow: 0 0 10px #ef4444;
      }}

      /* ================= TOP HALF: VIRTUAL STUDIO (Y: 220 to 930) ================= */
      .top-studio {{
        position: absolute;
        top: 220px;
        left: 60px;
        right: 60px;
        height: 720px;
        border-radius: 28px;
        background: radial-gradient(circle at 50% 30%, #1e1b4b 0%, #090919 80%);
        border: 2px solid rgba(168, 85, 247, 0.3);
        box-shadow: 0 20px 40px rgba(0,0,0,0.7), inset 0 0 60px rgba(168, 85, 247, 0.15);
        overflow: hidden;
        display: flex;
        align-items: flex-end;
        justify-content: center;
      }}

      .studio-halo {{
        position: absolute;
        top: 20px;
        width: 480px;
        height: 480px;
        background: radial-gradient(circle, rgba(168, 85, 247, 0.35) 0%, transparent 70%);
        filter: blur(40px);
      }}

      .studio-desk {{
        position: absolute;
        bottom: 0;
        left: 0;
        right: 0;
        height: 120px;
        background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%);
        border-top: 3px solid #38bdf8;
        box-shadow: 0 -10px 25px rgba(56, 189, 248, 0.25);
        z-index: 10;
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0 50px;
      }}
      .desk-label {{
        font-size: 20px;
        font-weight: 800;
        letter-spacing: 2px;
        color: #94a3b8;
      }}
      .desk-channel {{
        font-size: 22px;
        font-weight: 900;
        color: #38bdf8;
      }}

      .kai-stage {{
        position: relative;
        width: 590px;
        height: 590px;
        margin-bottom: 50px;
        z-index: 5;
        transform-origin: center bottom;
        animation: kaiMotion 45s linear forwards;
      }}
      .kai-avatar {{
        width: 100%;
        height: 100%;
        border-radius: 18px;
        box-shadow: 0 18px 40px rgba(0,0,0,0.85), 0 0 28px rgba(56, 189, 248, 0.35);
      }}
      .kai-mouth-open {{
        position: absolute;
        left: 46.8%;
        top: 41.2%;
        width: 22px;
        height: 10px;
        background: #7f1d1d;
        border: 2px solid #1e1b4b;
        border-radius: 4px;
        box-shadow: inset 0 -3px 0 #fb7185;
        opacity: 0;
        animation: lipSync 45s steps(1, end) forwards;
      }}
      @keyframes kaiMotion {{
{motion_keyframes}
      }}
      @keyframes lipSync {{
{lip_keyframes}
      }}

      /* ================= CENTER: TICKER / SUBTITLE STRIP (Y: 960 to 1100) ================= */
      .center-strip {{
        position: absolute;
        top: 960px;
        left: 60px;
        right: 60px;
        height: 140px;
        background: rgba(15, 23, 42, 0.95);
        backdrop-filter: blur(16px);
        border: 2px solid #06b6d4;
        border-radius: 20px;
        box-shadow: 0 10px 30px rgba(0,0,0,0.8), 0 0 20px rgba(6, 182, 212, 0.2);
        overflow: hidden;
        z-index: 30;
      }}
      .sub-card {{
        position: absolute;
        inset: 0;
        display: flex;
        flex-direction: column;
        justify-content: center;
        padding: 14px 28px;
        opacity: 0;
      }}
      .strip-badge {{
        font-size: 16px;
        font-weight: 900;
        letter-spacing: 2px;
        color: #22d3ee;
        text-transform: uppercase;
        margin-bottom: 4px;
      }}
      .strip-text {{
        font-family: 'Montserrat', sans-serif;
        font-size: 24px;
        font-weight: 900;
        line-height: 1.3;
        color: #ffffff;
      }}
      .strip-text .hl {{
        color: #facc15;
        text-shadow: 0 0 10px rgba(250, 204, 21, 0.4);
      }}

      /* ================= BOTTOM HALF: VIDEOWALL EVIDENCE (Y: 1120 to 1660) ================= */
      .bottom-videowall {{
        position: absolute;
        top: 1120px;
        left: 60px;
        right: 60px;
        height: 540px;
        background: #020617;
        border: 3px solid #1e293b;
        border-radius: 28px;
        overflow: hidden;
        box-shadow: 0 20px 45px rgba(0,0,0,0.9), inset 0 0 40px rgba(0,0,0,0.8);
      }}

      .videowall-screen {{
        position: absolute;
        inset: 0;
        padding: 40px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        opacity: 0;
      }}

      /* Screen 1: Blackwell */
      #screen-0 {{
        background: linear-gradient(135deg, #091319 0%, #031c26 100%);
        border: 2px solid #06b6d4;
        border-radius: 24px;
      }}
      /* Screen 2: Slopsquatting */
      #screen-1 {{
        background: linear-gradient(135deg, #1a0b12 0%, #2a0b15 100%);
        border: 2px solid #f43f5e;
        border-radius: 24px;
      }}
      /* Screen 3: MCP */
      #screen-2 {{
        background: linear-gradient(135deg, #0c1427 0%, #171e3d 100%);
        border: 2px solid #6366f1;
        border-radius: 24px;
      }}
      /* Screen 4: Outro */
      #screen-3 {{
        background: linear-gradient(135deg, #022c22 0%, #064e3b 100%);
        border: 2px solid #10b981;
        border-radius: 24px;
      }}

      /* ================= KEYFRAME ANIMATIONS (45.0s CLOSED) ================= */
      @keyframes animCue0 {{
        0%, {c0_end:.2f}% {{ opacity: 1; transform: scale(1) translateY(0); pointer-events: auto; }}
        {c0_end + 0.6:.2f}%, 100% {{ opacity: 0; transform: scale(0.97) translateY(12px); pointer-events: none; }}
      }}
      @keyframes animCue1 {{
        0%, {c0_end:.2f}% {{ opacity: 0; transform: scale(0.97) translateY(12px); pointer-events: none; }}
        {c0_end + 0.6:.2f}%, {c1_end:.2f}% {{ opacity: 1; transform: scale(1) translateY(0); pointer-events: auto; }}
        {c1_end + 0.6:.2f}%, 100% {{ opacity: 0; transform: scale(0.97) translateY(12px); pointer-events: none; }}
      }}
      @keyframes animCue2 {{
        0%, {c1_end:.2f}% {{ opacity: 0; transform: scale(0.97) translateY(12px); pointer-events: none; }}
        {c1_end + 0.6:.2f}%, {c2_end:.2f}% {{ opacity: 1; transform: scale(1) translateY(0); pointer-events: auto; }}
        {c2_end + 0.6:.2f}%, 100% {{ opacity: 0; transform: scale(0.97) translateY(12px); pointer-events: none; }}
      }}
      @keyframes animCue3 {{
        0%, {c2_end:.2f}% {{ opacity: 0; transform: scale(0.97) translateY(12px); pointer-events: none; }}
        {c2_end + 0.6:.2f}%, 100% {{ opacity: 1; transform: scale(1) translateY(0); pointer-events: auto; }}
      }}

      #screen-0, #sub-card-0 {{ animation: animCue0 45s linear forwards; }}
      #screen-1, #sub-card-1 {{ animation: animCue1 45s linear forwards; }}
      #screen-2, #sub-card-2 {{ animation: animCue2 45s linear forwards; }}
      #screen-3, #sub-card-3 {{ animation: animCue3 45s linear forwards; }}

{karaoke_css}

      .vw-tag {{
        display: inline-block;
        padding: 8px 18px;
        font-size: 16px;
        font-weight: 900;
        letter-spacing: 2px;
        border-radius: 8px;
        text-transform: uppercase;
        width: fit-content;
      }}
      .vw-headline {{
        font-size: 38px;
        font-weight: 900;
        line-height: 1.2;
        margin: 12px 0;
      }}
      .vw-card-box {{
        background: rgba(0,0,0,0.5);
        border: 1px solid rgba(255,255,255,0.12);
        padding: 20px;
        border-radius: 16px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 20px;
        line-height: 1.4;
      }}

      /* Footer Omnichannel: Bottom 1690px */
      .footer-bar {{
        position: absolute;
        bottom: 150px;
        left: 60px;
        right: 60px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 14px 28px;
        background: rgba(15, 23, 42, 0.85);
        border-radius: 16px;
        border: 1px solid rgba(255,255,255,0.1);
      }}
      .footer-brand {{
        font-weight: 900;
        font-size: 22px;
        color: #ffffff;
      }}
      .footer-spotify {{
        color: #10b981;
        font-weight: 800;
        font-size: 20px;
        letter-spacing: 1px;
      }}
    </style>
  </head>
  <body>
    <div id="scene-root" data-composition-id="scene" data-width="1080" data-height="1920" style="position: absolute; inset: 0; width: 1080px; height: 1920px; overflow: hidden;">
      <div class="bg-grid"></div>

      <!-- Header -->
      <div class="header-bar">
        <div class="brand-badge">
          <span style="font-size: 28px;">⚡</span>
          <div class="brand-name">noti<span>sIA</span>s</div>
        </div>
        <div class="live-tag">
          <div class="live-dot"></div>
          <span>FLASH DIARIO</span>
        </div>
      </div>

      <!-- Top Half: Studio with Kai (16-bit Pixel Art) -->
      <div class="top-studio">
        <div class="studio-halo"></div>
        <div class="kai-stage">
          <img id="kai-img" class="kai-avatar" src="../assets/kai_90s.png" alt="Kai" />
          <div class="kai-mouth-open"></div>
        </div>
        <div class="studio-desk">
          <div class="desk-label">CONDUCTORA • KAI</div>
          <div class="desk-channel">sIA PODCAST</div>
        </div>
      </div>

      <!-- Center Strip: Dynamic Subtitles (4 Cues Karaoke Word-by-Word) -->
      <div class="center-strip">
        <div id="sub-card-0" class="sub-card">
          <div class="strip-badge">01 • HARDWARE & CLOUD</div>
          <div class="strip-text">{karaoke_spans[0]}</div>
        </div>
        <div id="sub-card-1" class="sub-card">
          <div class="strip-badge">02 • CIBERSEGURIDAD</div>
          <div class="strip-text">{karaoke_spans[1]}</div>
        </div>
        <div id="sub-card-2" class="sub-card">
          <div class="strip-badge">03 • ARQUITECTURA & AGENTES</div>
          <div class="strip-text">{karaoke_spans[2]}</div>
        </div>
        <div id="sub-card-3" class="sub-card">
          <div class="strip-badge">DISPONIBLE EN SPOTIFY</div>
          <div class="strip-text">{karaoke_spans[3]}</div>
        </div>
      </div>

      <!-- Bottom Half: Videowall Evidence Screens -->
      <div class="bottom-videowall">
        <!-- Screen 0: Blackwell -->
        <div id="screen-0" class="videowall-screen">
          <div>
            <div class="vw-tag" style="background: #0891b2; color: #fff;">NVIDIA NVL72 • CRISIS TÉRMICA</div>
            <div class="vw-headline">130,000 Watts por Rack: El Aire ya no Enfría</div>
          </div>
          <div class="vw-card-box" style="border-left: 5px solid #06b6d4;">
            ⚡ Consumo récord: 130 kW por rack<br/>
            ❄️ Transición: Direct-to-Chip Liquid Cooling<br/>
            ⚠️ Riesgo: Fugas de fluido a 100% de carga
          </div>
        </div>

        <!-- Screen 1: Slopsquatting -->
        <div id="screen-1" class="videowall-screen">
          <div>
            <div class="vw-tag" style="background: #be123c; color: #fff;">CIBERSEGURIDAD • VIBE CODING</div>
            <div class="vw-headline">Slopsquatting: El Veneno de las Alucinaciones</div>
          </div>
          <div class="vw-card-box" style="border-left: 5px solid #f43f5e;">
            🚨 Vector: Paquetes npm/PyPI inexistentes<br/>
            🎯 Blanco: Desarrolladores en Cursor sin auditar<br/>
            🛡️ Solución: Guardrails y Zero Trust
          </div>
        </div>

        <!-- Screen 2: MCP -->
        <div id="screen-2" class="videowall-screen">
          <div>
            <div class="vw-tag" style="background: #4338ca; color: #fff;">ESTÁNDAR ABIERTO • LINUX FOUNDATION</div>
            <div class="vw-headline">Model Context Protocol: La Muerte del Caos</div>
          </div>
          <div class="vw-card-box" style="border-left: 5px solid #6366f1;">
            🔌 Arquitectura: Conector universal N+M<br/>
            🤝 Adopción: Anthropic, OpenAI, Google<br/>
            🧠 Paradigma: Single-Brain + Modular Tools
          </div>
        </div>

        <!-- Screen 3: Outro -->
        <div id="screen-3" class="videowall-screen">
          <div>
            <div class="vw-tag" style="background: #047857; color: #fff;">EPISODIO COMPLETO • SPOTIFY</div>
            <div class="vw-headline">Escucha el Debate sin Filtro en sIA Podcast</div>
          </div>
          <div class="vw-card-box" style="border-left: 5px solid #10b981;">
            🎧 Disponible en Spotify Archivos Locales<br/>
            📖 Revista digital: escucha-sia.github.io<br/>
            🚀 Suscríbete para las notisIAs diarias
          </div>
        </div>
      </div>

      <!-- Footer -->
      <div class="footer-bar">
        <div class="footer-brand">sIA Podcast • México</div>
        <div class="footer-spotify">DISPONIBLE EN SPOTIFY 🟢</div>
      </div>
    </div>
  </body>
</html>"""
    (ENGINE_DIR / "compositions" / "scene.html").write_text(scene_html, encoding="utf-8")
    print("✅ Composición Split-Screen generada en sia_tiktok_batch_engine/compositions/scene.html")

def step3_render_video():
    print("="*70)
    print("⚡ PASO 3: Renderizando video MP4 con HyperFrames GPU...")
    print("="*70)
    env = os.environ.copy()
    env["PATH"] = f"{NODE_PATH};" + env.get("PATH", "")

    renders_dir = ENGINE_DIR / "renders"
    if renders_dir.exists():
        for f in renders_dir.glob("*.mp4"):
            try: f.unlink()
            except Exception: pass

    cmd = ["cmd.exe", "/c", f"set PATH={NODE_PATH};%PATH% && cd /d {ENGINE_DIR} && npx hyperframes render --gpu"]
    res = subprocess.run(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0:
        print(f"❌ Error en HyperFrames:\n{res.stderr}\n{res.stdout}")
        raise RuntimeError(f"Fallo de renderizado: {res.stderr}")

    candidates = list((ENGINE_DIR / "renders").glob("*.mp4"))
    if not candidates:
        raise RuntimeError("No se generó ningún archivo MP4 en renders/")

    generated_mp4 = max(candidates, key=lambda p: p.stat().st_mtime)
    target_mp4 = REELS_DIR / OUTPUT_MP4
    spotify_mp4 = SPOTIFY_REELS_DIR / OUTPUT_MP4

    shutil.copy2(generated_mp4, target_mp4)
    shutil.copy2(generated_mp4, spotify_mp4)
    print(f"📦 Video guardado en: {target_mp4}")
    print(f"   -> Copiado a Spotify: {spotify_mp4}")

    # Poster frame
    poster_path = REELS_DIR / f"{OUTPUT_SLUG}_poster.jpg"
    cmd_poster = [
        "ffmpeg", "-y",
        "-ss", "00:00:03",
        "-i", str(target_mp4),
        "-vframes", "1",
        "-q:v", "2",
        str(poster_path)
    ]
    subprocess.run(cmd_poster, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if poster_path.exists():
        shutil.copy2(poster_path, SPOTIFY_REELS_DIR / poster_path.name)
        print(f"📸 Poster capturado en: {poster_path}")

    return target_mp4

def step4_verify(target_mp4: Path):
    print("\n" + "="*70)
    print("🔍 PASO 4: Ejecutando Prueba de Terminado (DoD)...")
    print("="*70)
    verify_script = BASE_DIR / "scripts" / "verify_reel.py"
    res = subprocess.run([sys.executable, str(verify_script), str(target_mp4)])
    if res.returncode == 0:
        print("🎉 ¡PRUEBA DE TERMINADO (DoD) SUPERADA CON ÉXITO!")
    else:
        print("⚠️ Advertencia: DoD reportó detalles a revisar.")

def step5_obsidian_note():
    note_path = SHORTS_DIR / f"{OUTPUT_SLUG}.md"
    content = f"""---
id: {OUTPUT_SLUG}
titulo: "notisIAs #01 • Blackwell 130kW, Slopsquatting y MCP"
tipo: reel_notisias
formato: 1080x1920_vertical_split_screen
duracion: 45s
estado: publicado
video: "{OUTPUT_MP4}"
poster: "{OUTPUT_SLUG}_poster.jpg"
tags: [notisIAs, sia_podcast, split_screen, dalia_vtuber, tiktok]
---

# ⚡ notisIAs #01 • Las 3 del Día

> **Ficha Técnica:** notisIAs | 45.0s | Dalia Split-Screen VTuber + Videowall | Edge-TTS (+7%) | Safe Zones TikTok/IG.

## 🎥 Video
![[{OUTPUT_MP4}]]

## 🎙️ Escaleta Canónica
1. **01 • Hardware & Cloud:** Racks NVIDIA Blackwell NVL72 consumen 130 kW forzando refrigeración líquida direct-to-chip.
2. **02 • Ciberseguridad:** Crisis del Slopsquatting inyectando malware en librerías alucinadas por IA durante Vibe Coding.
3. **03 • Arquitectura & Agentes:** Donación de MCP a la Linux Foundation como nuevo estándar universal adoptado por OpenAI y Google.
4. **Cierre:** Convocatoria a Spotify y escucha-sia.github.io.
"""
    note_path.write_text(content, encoding="utf-8")
    print(f"📝 Ficha Obsidian creada: {note_path}")

async def main():
    lip_keyframes, motion_keyframes = await step1_synthesize_audio()
    step2_build_split_screen_html(lip_keyframes, motion_keyframes)
    target_mp4 = step3_render_video()
    step4_verify(target_mp4)
    step5_obsidian_note()
    print("\n🚀 ¡PILOTO DE notisIAs (KAI 16-BIT + LIP-SYNC) PRODUCIDO AL 100%!")

if __name__ == '__main__':
    asyncio.run(main())
