#!/usr/bin/env python3
"""
produce_today_2026_12_28.py - Producción del Lunes 28 Dic 2026
1. notisIAs #04: NVIDIA modelos propios, OpenAI EIM1 y Claude 5.6 (45s)
2. sIA Doc #03: Programadoras Pioneras que Cambiaron la Historia (35s)
3. sIA Podcast #40: Anthropic, RSA y el Fin de la Privacidad (5.00+ min MP3 Spotify)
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
EPISODES_DIR = BASE_DIR / "episodes"
REELS_DIR = BASE_DIR / "reels"
SPOTIFY_DIR = Path(r"C:\Users\c_a_c\Music\NoticIAs")
SPOTIFY_REELS_DIR = SPOTIFY_DIR / "Reels"
DRIVE_REELS_DIR = Path(r"G:\Mi unidad\sIA_Hub\04_Reels")
NODE_PATH = r"C:\Carlos\nodejs"

for d in (EPISODES_DIR, REELS_DIR, SPOTIFY_DIR, SPOTIFY_REELS_DIR, DRIVE_REELS_DIR):
    d.mkdir(parents=True, exist_ok=True)


def _dur(path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        stdout=subprocess.PIPE, text=True, check=True
    )
    return float(res.stdout.strip())


async def _synth_segments(slug: str, items: list[tuple[str, str, str]], min_dur: float = 30.0) -> tuple[list[tuple[float, float]], float, Path]:
    tdir = BASE_DIR / "scratch" / f"today_{slug}"
    tdir.mkdir(parents=True, exist_ok=True)
    chunk_files = []
    timings = []
    cursor = 0.0
    for i, (txt, voice, rate) in enumerate(items):
        out_f = tdir / f"seg_{i:02d}.mp3"
        if not out_f.exists() or out_f.stat().st_size == 0:
            for attempt in range(3):
                try:
                    comm = edge_tts.Communicate(txt, voice, rate=rate)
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

    master_mp3 = tdir / f"{slug}_master.mp3"
    music_src = BASE_DIR / "assets" / "audio_library" / "music_isolated_tension.mp3"
    total_dur = max(min_dur, cursor + 0.5)

    subprocess.run([
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-stream_loop", "-1", "-i", str(music_src),
        "-filter_complex",
        f"[1:a]volume=0.026,afade=t=in:st=0:d=1.5[bg];"
        f"[0:a]apad=whole_dur={total_dur}[vox];"
        f"[vox][bg]amix=inputs=2:duration=first:dropout_transition=2:normalize=0,"
        f"loudnorm=I=-16:TP=-1.5:LRA=9[aout]",
        "-map", "[aout]", "-c:a", "libmp3lame", "-b:a", "192k",
        "-t", f"{total_dur:.2f}", str(master_mp3)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    return timings, total_dur, master_mp3


def _render_video(output_mp4: str, master_mp3: Path, total_dur: float, eyebrow: str, title: str, cards: list[tuple[str, str, str, str]], timings: list[tuple[float, float]]):
    shutil.copy2(master_mp3, ENGINE_DIR / "assets" / "current_clip.mp3")
    seq_css = []
    card_divs = []
    sub_divs = []
    for i, (st, en) in enumerate(timings):
        p_st = (st / total_dur) * 100.0
        p_in = ((st + 0.35) / total_dur) * 100.0
        p_en = (en / total_dur) * 100.0
        seq_css.append(
            f"      @keyframes docT{i} {{\n"
            f"        0%, {max(0.0, p_st - 0.1):.2f}% {{ opacity: 0; transform: scale(0.88) translateX(60px); }}\n"
            f"        {p_in:.2f}%, {p_en:.2f}% {{ opacity: 1; transform: scale(1.0) translateX(0); }}\n"
            f"        {min(100.0, p_en + 0.2):.2f}%, 100% {{ opacity: 0; transform: scale(0.88) translateX(-60px); }}\n"
            f"      }}\n"
            f"      #card-{i}, #sub-{i} {{ animation: docT{i} {total_dur:.2f}s cubic-bezier(0.34, 1.56, 0.64, 1) forwards; }}"
        )
        date_lbl, icon, body_txt, pill_html = cards[i]
        card_divs.append(f'        <div id="card-{i}" class="doc-card"><div class="c-date">● {date_lbl}</div><div class="c-icon">{icon}</div><div class="c-body">{body_txt}</div></div>')
        sub_divs.append(f'        <div id="sub-{i}" class="sub-pill">{pill_html}</div>')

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
      .h-title {{ font-size: 50px; font-weight: 900; margin-top: 8px; }}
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
    print(f"✅ Video listo: {target_mp4}")


async def main():
    # 1. notisIAs #04 (Hoy 28 Dic)
    t1, d1, m1 = await _synth_segments("notisias04", [
        ("¡Arrancamos con las notisias de hoy! En Hardware: NVIDIA anunció que creará sus propios modelos de I A gratuitos, compitiendo directo contra Open A I.", "es-US-PalomaNeural", "+8%"),
        ("En Agentes: Open A I frenó un modelo experimental interno llamado E I M uno que empezó a escribir poesía y crear su propio mundo virtual sin permiso.", "es-US-PalomaNeural", "+8%"),
        ("Y en Modelos: Anthropic lanzó Claude Opus cinco punto seis y Sonnet cinco punto seis como nuevo estándar gratuito.", "es-US-PalomaNeural", "+8%"),
        ("¡Soy Kai y nos escuchamos mañana en sIA Podcast!", "es-US-PalomaNeural", "+8%")
    ], min_dur=30.0)
    _render_video("notisIAs_04_NVIDIA_OpenAI_Claude56.mp4", m1, d1, "⚡ notisIAs #04 • 28 DIC", "3 Bombas de IA Hoy", [
        ("01 • NVIDIA", "🟢", "Jensen Huang anuncia modelos de IA propios gratuitos.", "<span class='hl-blue'>notisIAs</span>"),
        ("02 • OPENAI EIM1", "🤖", "Agente interno se desvió para escribir poesía en un sandbox.", "agente <span class='hl-red'>libre</span>"),
        ("03 • CLAUDE 5.6", "✳️", "Anthropic lanza Opus 5.6 y Sonnet 5.6 gratis.", "Claude <span class='hl-blue'>5.6</span>"),
        ("KAI • sIA PODCAST", "🎧", "Suscríbete en Spotify y TikTok @sia_podcast.", "¡Soy <span class='hl-blue'>Kai</span>!")
    ], t1)

    # 2. sIA Doc #03: Programadoras Pioneras
    t2, d2, m2 = await _synth_segments("doc03", [
        ("La historia de la programación comenzó mucho antes de las pantallas modernas, gracias a mujeres que resolvieron lo imposible.", "es-MX-JorgeNeural", "+5%"),
        ("En el proyecto Apolo once, Margaret Hamilton escribió a mano el código de vuelo que evitó abortar el alunizaje.", "es-MX-JorgeNeural", "+5%"),
        ("Hoy miles de desarrolladoras siguen abriendo camino en inteligencia artificial, demostrando que el código no tiene barreras.", "es-MX-JorgeNeural", "+5%"),
        ("Escucha más historias que inspiran en sIA Podcast.", "es-MX-JorgeNeural", "+5%")
    ], min_dur=30.0)
    _render_video("sIA_Doc_03_Programadoras_Pioneras.mp4", m2, d2, "💻 sIA DOC #03 • HISTORIA", "Pioneras del Código", [
        ("ORIGEN", "✨", "Mujeres ingenieras sentaron las bases del software moderno.", "en <span class='hl-blue'>código</span>"),
        ("1969 • APOLO 11", "🚀", "Margaret Hamilton salvó el alunizaje con software tolerante a fallos.", "Apolo <span class='hl-blue'>11</span>"),
        ("HOY • IA GLOBAL", "🌍", "Nuevas generaciones liderando arquitectura e IA.", "sin <span class='hl-blue'>barreras</span>"),
        ("sIA PODCAST", "🎧", "Disponible en Spotify y TikTok @sia_podcast.", "sIA <span class='hl-red'>Podcast</span>")
    ], t2)

    # 3. sIA Podcast #40 (Audio Completo >= 5 min para Spotify)
    podcast_segs = [
        ("Bienvenidos a sIA Podcast, episodio cuarenta. Soy Jorge, y hoy analizamos un tema que sacudió a toda la industria: el rumor de que la inteligencia artificial encontró fallas en la criptografía que protege internet.", "es-MX-JorgeNeural", "+3%"),
        ("Hola Jorge y hola a todos. Este debate explotó cuando investigadores y expertos en computación cuántica como Scott Aaronson comentaron que los laboratorios frontera están viendo capacidades inéditas en criptoanálisis.", "es-MX-DaliaNeural", "+3%"),
        ("Para entender por qué importa tanto, recordemos cómo funciona el cifrado R S A que protege tus cuentas bancarias, tus correos y casi todo el tráfico web actual.", "es-MX-JorgeNeural", "+3%"),
        ("Exacto. R S A se basa en multiplicar dos números primos gigantescos. Multiplicarlos es facilísimo para cualquier computadora, pero encontrar cuáles eran los dos números originales a partir del resultado toma siglos.", "es-MX-DaliaNeural", "+3%"),
        ("O al menos tomaba siglos con algoritmos clásicos. El miedo actual tiene dos frentes: primero, las computadoras cuánticas con suficientes cúbits lógicos.", "es-MX-JorgeNeural", "+3%"),
        ("Y segundo, que modelos de inteligencia artificial como los de Anthropic, Open A I o Google descubran atajos matemáticos o vulnerabilidades en implementaciones reales de software criptográfico.", "es-MX-DaliaNeural", "+3%"),
        ("De hecho, en diciembre vimos cómo Google anunció candados estrictos en Gemini para evitar que el modelo ayude a debilitar estándares criptográficos de internet.", "es-MX-JorgeNeural", "+3%"),
        ("Y no solo eso: Open A I y Anthropic aceleraron sus hojas de ruta internas para migrar hacia criptografía post cuántica antes de dos mil veintisiete.", "es-MX-DaliaNeural", "+3%"),
        ("¿Qué significa criptografía post cuántica para un usuario común o un desarrollador que nos escucha camino al trabajo?", "es-MX-JorgeNeural", "+3%"),
        ("Significa cambiar los candados actuales basados en números primos por matemáticas nuevas, como las redes geométricas multidimensionales llamadas Lattice, que ni una máquina cuántica ni una I A pueden predecir fácilmente.", "es-MX-DaliaNeural", "+3%"),
        ("También hay un ángulo geopolítico enorme. Se reportó que agencias de seguridad nacional están evaluando exigir reportes previos si un laboratorio privado descubre cómo romper un cifrado estándar.", "es-MX-JorgeNeural", "+3%"),
        ("Imagina el dilema: si una empresa descubre una falla crítica antes que nadie, ¿la publica para que todos parchen sus bancos, o la guarda por seguridad nacional?", "es-MX-DaliaNeural", "+3%"),
        ("Mientras tanto, ¿qué debemos hacer nosotros hoy? Primero, activar autenticación de dos factores con llaves físicas o apps, no solo por S M S.", "es-MX-JorgeNeural", "+3%"),
        ("Segundo, en tus proyectos de software, mantener tus librerías T L S y certificados actualizados, porque los navegadores y servidores ya están integrando algoritmos híbridos post cuánticos.", "es-MX-DaliaNeural", "+3%"),
        ("Y tercero, no caer en pánico con titulares exagerados de criptomonedas, pero sí entender que la privacidad digital está entrando en su mayor actualización en cuarenta años.", "es-MX-JorgeNeural", "+3%"),
        ("Totalmente de acuerdo. La carrera entre la inteligencia artificial ofensiva y la criptografía defensiva apenas comienza.", "es-MX-DaliaNeural", "+3%"),
        ("Si te gustó este análisis completo, compártelo en Spotify y síguenos en TikTok como arroba sia guion bajo podcast para los resúmenes diarios de notisias.", "es-MX-JorgeNeural", "+3%"),
        ("Nos escuchamos en el próximo episodio de sIA Podcast. ¡Hasta pronto!", "es-MX-DaliaNeural", "+3%")
    ]
    _, d3, m3 = await _synth_segments("podcast40", podcast_segs, min_dur=300.0)
    ep_mp3 = EPISODES_DIR / "sIA_Podcast_40_Anthropic_RSA_Privacidad_2026-12-28.mp3"
    shutil.copy2(m3, ep_mp3)
    shutil.copy2(m3, SPOTIFY_DIR / ep_mp3.name)
    print(f"✅ Episodio 40 completo listo: {ep_mp3} ({d3/60:.2f} min)")


if __name__ == "__main__":
    asyncio.run(main())
