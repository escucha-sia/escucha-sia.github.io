#!/usr/bin/env python3
"""
produce_noir_ascii_episode.py - Estilo @alexdc1 ("Noir ASCII Motion")
Tema: Cómo darle oídos a una IA en tu propia PC (sin nube)
Motor: sia-reel-factory (HyperFrames GPU + Edge-TTS + FFmpeg -16 LUFS)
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
TEMP_DIR = BASE_DIR / "scratch" / "noir_ascii_01"
NODE_PATH = r"C:\Carlos\nodejs"

TEMP_DIR.mkdir(parents=True, exist_ok=True)
REELS_DIR.mkdir(parents=True, exist_ok=True)
SPOTIFY_REELS_DIR.mkdir(parents=True, exist_ok=True)

VOICE = "es-MX-JorgeNeural"
RATE = "+4%"
OUTPUT_MP4 = "sIA_Noir_01_Oidos_Para_Tu_IA_Local.mp4"

SEGMENTS = [
    "Tu computadora puede escuchar y entender tu voz sin enviar un solo byte a internet.",
    "Cuando hablas frente a un micrófono, el sonido entra como una onda analógica de presión en el aire.",
    "El primer paso es muestrear esa onda dieciséis mil veces por segundo para convertirla en números.",
    "Después, un espectrograma transforma esas frecuencias en un mapa visual de energía acústica.",
    "Un modelo local como Whisper lee ese mapa y predice cada sílaba directamente en tu procesador.",
    "Sin servidores externos, sin suscripciones, y con privacidad absoluta para tu podcast o tus agentes."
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
    print("🖤 GENERANDO EPISODIO NOIR ASCII VIVO (CANVAS 30FPS)")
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
    total_dur = max(45.0, cursor + 0.5)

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

    # Keyframes de subtítulos minimalistas estilo @alexdc1
    sub_css = []
    sub_divs = []
    for i, (st, en) in enumerate(timings):
        p_st = (st / total_dur) * 100.0
        p_en = (en / total_dur) * 100.0
        sub_css.append(
            f"      @keyframes subN{i} {{\n"
            f"        0%, {max(0.0, p_st - 0.1):.2f}% {{ opacity: 0; }}\n"
            f"        {p_st:.2f}%, {p_en:.2f}% {{ opacity: 1; }}\n"
            f"        {min(100.0, p_en + 0.1):.2f}%, 100% {{ opacity: 0; }}\n"
            f"      }}\n"
            f"      #sub-{i} {{ animation: subN{i} {total_dur:.2f}s linear forwards; }}"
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

    import json
    rms_json = json.dumps(rms_data)
    timings_json = json.dumps(timings)
    scene_html = f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600;700&family=JetBrains+Mono:wght@700&display=swap');
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      body {{ width: 1080px; height: 1920px; background: #050507; color: #ffffff; font-family: 'Space Grotesk', sans-serif; overflow: hidden; }}
      #noir-canvas {{ position: absolute; inset: 0; width: 1080px; height: 1920px; }}
      .sub-bar {{ position: absolute; bottom: 290px; left: 70px; right: 70px; min-height: 140px; background: rgba(8, 8, 12, 0.90); border: 1px solid rgba(255,255,255,0.25); border-radius: 16px; display: flex; align-items: center; justify-content: center; padding: 24px 32px; z-index: 10; }}
      .sub-line {{ position: absolute; left: 32px; right: 32px; text-align: center; font-size: 30px; font-weight: 700; line-height: 1.35; color: #ffffff; opacity: 0; }}
{chr(10).join(sub_css)}
    </style>
  </head>
  <body>
    <div id="scene-root" data-composition-id="scene" data-width="1080" data-height="1920" style="position: relative; width: 1080px; height: 1920px;">
      <canvas id="noir-canvas" width="1080" height="1920"></canvas>
      <div class="sub-bar">
{chr(10).join(sub_divs)}
      </div>
    </div>
    <script>
      const RMS = {rms_json};
      const TIMINGS = {timings_json};
      const TOTAL = {total_dur:.2f};
      const canvas = document.getElementById('noir-canvas');
      const ctx = canvas.getContext('2d');
      const chars = '01A7F39CE48B2D';
      const t0 = performance.now();

      function drawScene0(t, p, rms) {{
        // Escena 1: Laptop aislada + paquete chocando contra escudo local
        ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 4;
        ctx.strokeRect(320, 420, 440, 260);
        ctx.beginPath(); ctx.moveTo(270, 710); ctx.lineTo(810, 710); ctx.stroke();
        // Escudo
        ctx.strokeStyle = '#10b981'; ctx.lineWidth = 5;
        ctx.beginPath(); ctx.arc(540, 550, 290 + rms * 15, -Math.PI * 0.8, Math.PI * 0.8); ctx.stroke();
        // Paquete intentando salir hacia la nube (bloqueado)
        const px = 540 + Math.sin(t * 4) * 240;
        ctx.fillStyle = px > 730 ? '#ef4444' : '#facc15';
        ctx.fillRect(px - 14, 536, 28, 28);
        ctx.fillStyle = '#ffffff'; ctx.font = 'bold 26px "JetBrains Mono"'; ctx.textAlign = 'center';
        ctx.fillText('LOCAL ONLY • 0 BYTES ENVIADOS', 540, 920);
      }}

      function drawScene1(t, p, rms) {{
        // Escena 2: Micrófono + ondas de presión expandiéndose al ritmo del RMS
        ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 5;
        ctx.strokeRect(495, 430, 90, 170);
        ctx.beginPath(); ctx.moveTo(540, 600); ctx.lineTo(540, 700); ctx.moveTo(470, 700); ctx.lineTo(610, 700); ctx.stroke();
        for (let w = 0; w < 5; w++) {{
          const r = 110 + ((t * 140 + w * 70) % 340);
          const alpha = Math.max(0, 1 - r / 450);
          ctx.strokeStyle = `rgba(250, 204, 21, ${{alpha * (0.4 + rms)}})`;
          ctx.lineWidth = 3 + rms * 4;
          ctx.beginPath(); ctx.arc(540, 515, r, 0, Math.PI * 2); ctx.stroke();
        }}
        ctx.fillStyle = '#ffffff'; ctx.font = 'bold 26px "JetBrains Mono"'; ctx.textAlign = 'center';
        ctx.fillText('ONDA ACÚSTICA DE PRESIÓN', 540, 920);
      }}

      function drawScene2(t, p, rms) {{
        // Escena 3: Muestreo 16,000 Hz (onda continua -> barras discretas + 01)
        ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 3;
        ctx.beginPath();
        for (let x = 140; x <= 940; x += 10) {{
          const y = 560 + Math.sin(x * 0.025 + t * 6) * (90 + rms * 110);
          if (x === 140) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }}
        ctx.stroke();
        for (let x = 160; x <= 920; x += 36) {{
          const y = 560 + Math.sin(x * 0.025 + t * 6) * (90 + rms * 110);
          ctx.strokeStyle = '#facc15'; ctx.lineWidth = 4;
          ctx.beginPath(); ctx.moveTo(x, 560); ctx.lineTo(x, y); ctx.stroke();
          ctx.fillStyle = '#ffffff'; ctx.beginPath(); ctx.arc(x, y, 5, 0, Math.PI * 2); ctx.fill();
        }}
        ctx.fillStyle = '#facc15'; ctx.font = 'bold 28px "JetBrains Mono"'; ctx.textAlign = 'center';
        ctx.fillText('MUESTREO: 16,000 Hz', 540, 920);
      }}

      function drawScene3(t, p, rms) {{
        // Escena 4: Espectrograma de frecuencias bailando en tiempo real
        const bars = 24;
        for (let b = 0; b < bars; b++) {{
          const h = 40 + Math.abs(Math.sin(t * 7 + b * 0.6)) * (260 * (0.35 + rms));
          const x = 150 + b * 33;
          ctx.fillStyle = h > 210 ? '#ef4444' : (h > 140 ? '#facc15' : '#ffffff');
          ctx.fillRect(x, 700 - h, 22, h);
        }}
        ctx.fillStyle = '#ffffff'; ctx.font = 'bold 26px "JetBrains Mono"'; ctx.textAlign = 'center';
        ctx.fillText('ESPECTROGRAMA DE ENERGÍA', 540, 920);
      }}

      function drawScene4(t, p, rms) {{
        // Escena 5: Red neuronal Whisper con pulsos de luz viajando entre nodos
        const layers = [[340, 480, 620, 760], [410, 550, 690], [480, 620]];
        const xs = [260, 540, 820];
        for (let l = 0; l < layers.length - 1; l++) {{
          for (let i = 0; i < layers[l].length; i++) {{
            for (let j = 0; j < layers[l+1].length; j++) {{
              const pulse = (Math.sin(t * 6 + i + j) + 1) / 2;
              ctx.strokeStyle = `rgba(255,255,255,${{0.15 + pulse * 0.5}})`;
              ctx.lineWidth = 2;
              ctx.beginPath(); ctx.moveTo(xs[l], layers[l][i]); ctx.lineTo(xs[l+1], layers[l+1][j]); ctx.stroke();
            }}
          }}
        }}
        for (let l = 0; l < layers.length; l++) {{
          for (let i = 0; i < layers[l].length; i++) {{
            ctx.fillStyle = (l === 2) ? '#facc15' : '#ffffff';
            ctx.beginPath(); ctx.arc(xs[l], layers[l][i], 18 + rms * 8, 0, Math.PI * 2); ctx.fill();
          }}
        }}
        ctx.fillStyle = '#ffffff'; ctx.font = 'bold 26px "JetBrains Mono"'; ctx.textAlign = 'center';
        ctx.fillText('WHISPER LOCAL • CPU / NPU', 540, 920);
      }}

      function drawScene5(t, p, rms) {{
        // Escena 6: Candado ASCII blindado cerrándose con destello
        const lockY = 460 + Math.sin(t * 3) * 6;
        ctx.strokeStyle = '#10b981'; ctx.lineWidth = 10;
        ctx.beginPath(); ctx.arc(540, lockY, 90, Math.PI, 0); ctx.stroke();
        ctx.fillStyle = 'rgba(16, 185, 129, 0.15)';
        ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 5;
        ctx.fillRect(390, lockY, 300, 230);
        ctx.strokeRect(390, lockY, 300, 230);
        ctx.fillStyle = '#facc15'; ctx.font = 'bold 24px "JetBrains Mono"'; ctx.textAlign = 'center';
        ctx.fillText('100% PRIVADO', 540, lockY + 125);
        ctx.fillStyle = '#10b981'; ctx.font = 'bold 26px "JetBrains Mono"';
        ctx.fillText('CERO NUBE • SOBERANÍA TOTAL', 540, 920);
      }}

      function draw() {{
        const t = (performance.now() - t0) / 1000;
        const idx = Math.min(RMS.length - 1, Math.max(0, Math.floor(t * 30)));
        const rms = RMS[idx] || 0;

        ctx.fillStyle = '#050507';
        ctx.fillRect(0, 0, 1080, 1920);

        // Lluvia ASCII sutil de fondo
        ctx.font = 'bold 18px "JetBrains Mono", monospace';
        for (let c = 0; c < 24; c++) {{
          const x = c * 46 + 16;
          const y = (t * (90 + (c % 4) * 30) + c * 150) % 1920;
          ctx.fillStyle = 'rgba(255,255,255,0.06)';
          ctx.fillText(chars[(c + Math.floor(t * 5)) % chars.length], x, y);
        }}

        // Determinar escena activa según TIMINGS reales
        let sc = TIMINGS.length - 1;
        for (let i = 0; i < TIMINGS.length; i++) {{
          if (t >= TIMINGS[i][0] && t < TIMINGS[i][1]) {{ sc = i; break; }}
        }}
        const p = Math.min(1, Math.max(0, (t - TIMINGS[sc][0]) / Math.max(0.1, TIMINGS[sc][1] - TIMINGS[sc][0])));

        if (sc === 0) drawScene0(t, p, rms);
        else if (sc === 1) drawScene1(t, p, rms);
        else if (sc === 2) drawScene2(t, p, rms);
        else if (sc === 3) drawScene3(t, p, rms);
        else if (sc === 4) drawScene4(t, p, rms);
        else drawScene5(t, p, rms);

        requestAnimationFrame(draw);
      }}
      requestAnimationFrame(draw);
    </script>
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
    print(f"✅ Episodio Noir ASCII listo: {target_mp4}")


if __name__ == "__main__":
    asyncio.run(main())
