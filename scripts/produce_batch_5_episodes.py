#!/usr/bin/env python3
"""
produce_batch_5_episodes.py - Producción en Lote de los 5 Episodios Propuestos
1. sIA Corp #04: Logic Theorist (1955) [Estilo @josemafernandezia]
2. sIA Doc #02: El Bug de $440M de Knight Capital [Estilo @josemafernandezia]
3. sIA Motion #03: Cómo la IA Diseña Proteínas [100% Código SVG + Spring]
4. notisIAs #03: Flash Diario con Kai 90s [Split-Screen]
5. sIA Relatos #02: Penpal - Cartas en el Bosque [Video-Podcast Reddit]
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
NODE_PATH = r"C:\Carlos\nodejs"

for d in (REELS_DIR, SPOTIFY_REELS_DIR, DRIVE_REELS_DIR):
    d.mkdir(parents=True, exist_ok=True)


def _dur(path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        stdout=subprocess.PIPE, text=True, check=True
    )
    return float(res.stdout.strip())


async def _build_audio(slug: str, segments: list[str], voice: str, rate: str, pitch: str = "+0Hz") -> tuple[list[tuple[float, float]], float]:
    tdir = BASE_DIR / "scratch" / f"batch_{slug}"
    tdir.mkdir(parents=True, exist_ok=True)
    chunk_files = []
    timings = []
    cursor = 0.0
    for i, txt in enumerate(segments):
        out_f = tdir / f"seg_{i:02d}.mp3"
        if not out_f.exists() or out_f.stat().st_size == 0:
            for attempt in range(3):
                try:
                    comm = edge_tts.Communicate(txt, voice, rate=rate, pitch=pitch)
                    await comm.save(str(out_f))
                    break
                except Exception:
                    if attempt == 2:
                        raise
                    await asyncio.sleep(2)
        d = _dur(out_f)
        timings.append((cursor, cursor + d))
        cursor += d
        chunk_files.append(out_f)

    concat_list = tdir / "concat.txt"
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
        f"[1:a]volume=0.026,afade=t=in:st=0:d=1.0[bg];"
        f"[0:a]apad=whole_dur={total_dur}[vox];"
        f"[vox][bg]amix=inputs=2:duration=first:dropout_transition=2:normalize=0,"
        f"loudnorm=I=-16:TP=-1.5:LRA=9[aout]",
        "-map", "[aout]", "-c:a", "libmp3lame", "-b:a", "192k",
        "-t", f"{total_dur:.2f}", str(clip_audio)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    return timings, total_dur


def _render_hyperframes(output_mp4: str, total_dur: float, scene_html: str):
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
        raise RuntimeError(f"Error HyperFrames en {output_mp4}: {res.stderr}")

    generated_mp4 = max((ENGINE_DIR / "renders").glob("*.mp4"), key=lambda p: p.stat().st_mtime)
    target_mp4 = REELS_DIR / output_mp4
    shutil.copy2(generated_mp4, target_mp4)
    shutil.copy2(generated_mp4, SPOTIFY_REELS_DIR / output_mp4)
    shutil.copy2(generated_mp4, DRIVE_REELS_DIR / output_mp4)
    print(f"✅ Renderizado y copiado a Drive/Spotify: {output_mp4}")


def _build_doc_style_html(eyebrow: str, title: str, cards: list[tuple[str, str, str, str]], timings: list[tuple[float, float]], total_dur: float) -> str:
    seq_css = []
    card_divs = []
    sub_divs = []
    for i, (st, en) in enumerate(timings):
        p_st = (st / total_dur) * 100.0
        p_in = ((st + 0.35) / total_dur) * 100.0
        p_en = (en / total_dur) * 100.0
        seq_css.append(
            f"      @keyframes docS{i} {{\n"
            f"        0%, {max(0.0, p_st - 0.1):.2f}% {{ opacity: 0; transform: scale(0.88) translateX(60px); }}\n"
            f"        {p_in:.2f}%, {p_en:.2f}% {{ opacity: 1; transform: scale(1.0) translateX(0); }}\n"
            f"        {min(100.0, p_en + 0.2):.2f}%, 100% {{ opacity: 0; transform: scale(0.88) translateX(-60px); }}\n"
            f"      }}\n"
            f"      #card-{i}, #sub-{i} {{ animation: docS{i} {total_dur:.2f}s cubic-bezier(0.34, 1.56, 0.64, 1) forwards; }}"
        )
        date_lbl, icon, body_txt, pill_html = cards[i]
        card_divs.append(f'        <div id="card-{i}" class="doc-card"><div class="c-date">● {date_lbl}</div><div class="c-icon">{icon}</div><div class="c-body">{body_txt}</div></div>')
        sub_divs.append(f'        <div id="sub-{i}" class="sub-pill">{pill_html}</div>')

    return f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Inter:wght@700;800;900&family=JetBrains+Mono:wght@700&display=swap');
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      body {{ width: 1080px; height: 1920px; background: radial-gradient(circle at 50% 35%, #111827 0%, #07090f 80%); color: #ffffff; font-family: 'Inter', sans-serif; overflow: hidden; }}
      .header {{ position: absolute; top: 180px; left: 70px; right: 70px; }}
      .h-eyebrow {{ font-family: 'JetBrains Mono', monospace; font-size: 20px; color: #94a3b8; letter-spacing: 3px; }}
      .h-title {{ font-size: 52px; font-weight: 900; margin-top: 8px; }}
      .carousel {{ position: absolute; top: 380px; left: 110px; right: 110px; height: 860px; }}
      .doc-card {{ position: absolute; inset: 0; background: linear-gradient(160deg, #1e293b 0%, #0f172a 100%); border: 2px solid rgba(255,255,255,0.18); border-radius: 32px; padding: 60px 50px; display: flex; flex-direction: column; justify-content: space-between; box-shadow: 0 35px 70px rgba(0,0,0,0.8); opacity: 0; }}
      .c-date {{ font-family: 'JetBrains Mono', monospace; font-size: 22px; color: #ef4444; letter-spacing: 2px; }}
      .c-icon {{ font-size: 160px; text-align: center; }}
      .c-body {{ font-size: 32px; font-weight: 700; line-height: 1.35; color: #e2e8f0; text-align: center; }}
      .sub-wrap {{ position: absolute; bottom: 320px; left: 70px; right: 70px; display: flex; justify-content: center; }}
      .sub-pill {{ position: absolute; background: rgba(15, 23, 42, 0.94); padding: 18px 34px; border-radius: 20px; font-size: 44px; font-weight: 900; opacity: 0; box-shadow: 0 15px 35px rgba(0,0,0,0.7); }}
      .hl-blue {{ background: #2563eb; padding: 4px 16px; border-radius: 12px; }}
      .hl-red {{ background: #dc2626; padding: 4px 16px; border-radius: 12px; }}
{chr(10).join(seq_css)}
    </style>
  </head>
  <body>
    <div id="scene-root" data-composition-id="scene" data-width="1080" data-height="1920" style="position: relative; width: 1080px; height: 1920px;">
      <div class="header"><div class="h-eyebrow">{eyebrow}</div><div class="h-title">{title}</div></div>
      <div class="carousel">{chr(10).join(card_divs)}</div>
      <div class="sub-wrap">{chr(10).join(sub_divs)}</div>
    </div>
  </body>
</html>"""


async def main():
    episodes = [
        {
            "slug": "corp04",
            "mp4": "sIA_Corp_04_Logic_Theorist_1955.mp4",
            "voice": "es-MX-JorgeNeural",
            "rate": "+5%",
            "eyebrow": "sIA CORP #04 • CHISME HISTÓRICO",
            "title": "El Engaño de 1955",
            "segs": [
                "En mil novecientos cincuenta y cinco, Herbert Simon y Allen Newell crearon uno de los primeros programas de inteligencia artificial.",
                "Para probar si realmente pensaba, le pidieron demostrar treinta y ocho teoremas matemáticos de un libro famoso.",
                "El programa no solo los resolvió, sino que encontró una demostración más elegante que la de los autores humanos.",
                "Cuando la enviaron a una revista científica, la rechazaron porque el coautor era una máquina. Así nació la I A."
            ],
            "cards": [
                ("1955 • RAND CORP", "🧠", "Simon y Newell crean Logic Theorist, uno de los primeros programas de IA.", "en <span class='hl-blue'>1955</span>"),
                ("38 TEOREMAS", "📐", "Le pidieron demostrar teoremas clásicos de Principia Mathematica.", "38 <span class='hl-blue'>teoremas</span>"),
                ("MÁS ELEGANTE", "✨", "La máquina halló una prueba más corta que la de Bertrand Russell.", "más <span class='hl-blue'>elegante</span>"),
                ("RECHAZADO", "📜", "La revista rechazó publicar el paper al saber que el coautor era una IA.", "era una <span class='hl-red'>IA</span>")
            ]
        },
        {
            "slug": "doc02",
            "mp4": "sIA_Doc_02_Knight_Capital_440M.mp4",
            "voice": "es-MX-JorgeNeural",
            "rate": "+5%",
            "eyebrow": "sIA DOC #02 • DESASTRE TECH",
            "title": "El Bug de $440 Millones",
            "segs": [
                "En dos mil doce, una firma de Wall Street perdió cuatrocientos cuarenta millones de dólares en solo cuarenta y cinco minutos.",
                "Todo empezó por un despliegue manual en ocho servidores: olvidaron actualizar uno solo de ellos.",
                "Ese servidor activó código viejo muerto que empezó a comprar acciones caras y venderlas baratas sin parar.",
                "La lección para todo programador es brutal: nunca hagas despliegues manuales sin limpiar código obsoleto."
            ],
            "cards": [
                ("01 AGO 2012 • WALL STREET", "📉", "Knight Capital perdió $440 millones en 45 minutos de mercado.", "<span class='hl-red'>$440 millones</span>"),
                ("8 SERVIDORES", "🖥️", "Un ingeniero olvidó actualizar el servidor número 8 durante el deploy.", "solo <span class='hl-blue'>1 servidor</span>"),
                ("CÓDIGO ZOMBI", "💀", "Una bandera reciclada activó un algoritmo de prueba de 2003.", "código <span class='hl-red'>zombi</span>"),
                ("REGLA DE ORO", "🛡️", "Automatiza tus despliegues y borra el código muerto en sIA Podcast.", "en <span class='hl-blue'>sIA Podcast</span>")
            ]
        },
        {
            "slug": "motion03",
            "mp4": "sIA_Motion_03_IA_Disena_Proteinas.mp4",
            "voice": "es-MX-DaliaNeural",
            "rate": "+6%",
            "eyebrow": "sIA MOTION #03 • BIOTECH",
            "title": "IA Diseña Proteínas",
            "segs": [
                "Durante cincuenta años, predecir cómo se dobla una proteína fue uno de los mayores misterios de la biología.",
                "Hoy la inteligencia artificial no solo predice su forma en segundos, sino que diseña proteínas nuevas desde cero.",
                "Esto permite crear anticuerpos y medicinas personalizadas en semanas en lugar de décadas.",
                "La biología dejó de ser solo observación para convertirse en ingeniería programable."
            ],
            "cards": [
                ("50 AÑOS DE MISTERIO", "🧬", "Plegar una proteína tenía más combinaciones que átomos en el universo.", "50 <span class='hl-blue'>años</span>"),
                ("DE TEXTO A MOLÉCULA", "⚡", "Modelos generativos diseñan estructuras 3D funcionales desde cero.", "desde <span class='hl-blue'>cero</span>"),
                ("MEDICINA EN SEMANAS", "💊", "Nuevos anticuerpos contra enfermedades complejas en tiempo récord.", "en <span class='hl-blue'>semanas</span>"),
                ("BIOLOGÍA PROGRAMABLE", "🔬", "Escucha el análisis completo en sIA Podcast y Spotify.", "en <span class='hl-red'>Spotify</span>")
            ]
        },
        {
            "slug": "notisias03",
            "mp4": "notisIAs_03_Resumen_Tech.mp4",
            "voice": "es-US-PalomaNeural",
            "rate": "+8%",
            "eyebrow": "⚡ notisIAs #03 • FLASH",
            "title": "3 Noticias de IA",
            "segs": [
                "¡Arrancamos con las notisias de hoy! En modelos: los agentes autónomos ya ejecutan flujos completos en tu computadora.",
                "En hardware: los nuevos chips optimizados por inteligencia artificial reducen el consumo energético en centros de datos.",
                "Y en código: los estudios locales con HyperFrames y Whisper permiten producir video sin pagar suscripciones.",
                "¡Soy Kai y nos escuchamos mañana en sIA Podcast!"
            ],
            "cards": [
                ("01 • AGENTES", "🤖", "Agentes locales ejecutando flujos completos en tu PC.", "<span class='hl-blue'>notisIAs</span>"),
                ("02 • HARDWARE", "⚡", "Nuevos chips diseñados por IA bajan consumo en data centers.", "menos <span class='hl-blue'>energía</span>"),
                ("03 • VIDEO LOCAL", "🎬", "HyperFrames + Whisper: estudio de video 100% gratis.", "100% <span class='hl-blue'>gratis</span>"),
                ("KAI • sIA PODCAST", "🎧", "Suscríbete en Spotify y TikTok @sia_podcast.", "¡Soy <span class='hl-red'>Kai</span>!")
            ]
        },
        {
            "slug": "relatos02",
            "mp4": "sIA_Relatos_02_Penpal_Bosque.mp4",
            "voice": "es-MX-JorgeNeural",
            "rate": "-3%",
            "eyebrow": "🌙 sIA RELATOS #02 • REDDIT",
            "title": "Penpal: Cartas en el Bosque",
            "segs": [
                "Bienvenidos a sIA Relatos. Hoy adaptamos la historia más votada de r slash nosleep: Penpal.",
                "Cuando tenía seis años, mi escuela soltó cientos de globos con cartas pidiendo que quien los encontrara respondiera.",
                "Semanas después llegó una respuesta sin texto... solo una fotografía mía jugando solo en el patio.",
                "Tardé años en entender que el remitente nunca estuvo lejos: siempre estuvo observando desde el bosque detrás de mi casa."
            ],
            "cards": [
                ("r/nosleep • TOP #1", "🎈", "Un proyecto escolar de globos con cartas enviadas al cielo.", "en <span class='hl-red'>nosleep</span>"),
                ("LA RESPUESTA", "✉️", "Llegó un sobre sin remitente ni palabras en su interior.", "sin <span class='hl-red'>palabras</span>"),
                ("LA FOTOGRAFÍA", "📸", "Era una foto mía tomada desde los árboles de mi propio jardín.", "en mi <span class='hl-red'>jardín</span>"),
                ("SIEMPRE AHÍ", "🌲", "El desconocido nunca se fue del bosque. Suscríbete a sIA Relatos.", "sIA <span class='hl-blue'>Relatos</span>")
            ]
        }
    ]

    for ep in episodes:
        if (REELS_DIR / ep["mp4"]).exists():
            print(f"⏭️ Ya existe, saltando: {ep['mp4']}")
            continue
        print("\n" + "="*60)
        print(f"🎬 INICIANDO: {ep['mp4']}")
        timings, total_dur = await _build_audio(ep["slug"], ep["segs"], ep["voice"], ep["rate"])
        html = _build_doc_style_html(ep["eyebrow"], ep["title"], ep["cards"], timings, total_dur)
        _render_hyperframes(ep["mp4"], total_dur, html)

    print("\n🎉 ¡LOS 5 EPISODIOS SE PRODUJERON Y COPIARON A DRIVE Y SPOTIFY!")


if __name__ == "__main__":
    asyncio.run(main())
