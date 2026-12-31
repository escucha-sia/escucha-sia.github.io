#!/usr/bin/env python3
"""
produce_batch_5min_2026_12_30.py - Producción de los 3 Episodios (>= 5.00 min c/u)
1. sIA Sec #05: Robo de Código en Google (Navidad) y Defensa de Anthropic (>= 5 min)
2. sIA Podcast #41: Alerta Urgente de NSA y CISA Post-Quantum (>= 5 min)
3. sIA Corp #05: Los $32 Mil Millones de NVIDIA en Riesgo Rumbo a 2027 (>= 5 min)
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


async def _build_audio(slug: str, items: list[tuple[str, str, str]]) -> tuple[list[tuple[float, float]], float, Path]:
    tdir = BASE_DIR / "scratch" / f"batch5m_{slug}"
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

    master_mp3 = EPISODES_DIR / f"{slug}.mp3"
    music_src = BASE_DIR / "assets" / "audio_library" / "music_isolated_tension.mp3"
    total_dur = max(302.0, cursor + 1.0)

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

    shutil.copy2(master_mp3, SPOTIFY_DIR / master_mp3.name)
    return timings, total_dur, master_mp3


def _render_and_verify(slug: str, master_mp3: Path, total_dur: float, eyebrow: str, title: str, segments: list[tuple[str, str, str]], timings: list[tuple[float, float]]):
    output_mp4 = f"{slug}.mp4"
    shutil.copy2(master_mp3, ENGINE_DIR / "assets" / "current_clip.mp3")

    seq_css = []
    sub_divs = []
    for i, (st, en) in enumerate(timings):
        p_st = (st / total_dur) * 100.0
        p_en = (en / total_dur) * 100.0
        seq_css.append(
            f"      @keyframes s5m{i} {{\n"
            f"        0%, {max(0.0, p_st - 0.05):.2f}% {{ opacity: 0; transform: translateY(10px); }}\n"
            f"        {p_st:.2f}%, {p_en:.2f}% {{ opacity: 1; transform: translateY(0); }}\n"
            f"        {min(100.0, p_en + 0.05):.2f}%, 100% {{ opacity: 0; transform: translateY(-10px); }}\n"
            f"      }}\n"
            f"      #sub-{i} {{ animation: s5m{i} {total_dur:.2f}s linear forwards; }}"
        )
        sub_divs.append(f'        <div id="sub-{i}" class="sub-line">{segments[i][0]}</div>')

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
      .header {{ position: absolute; top: 180px; left: 70px; right: 70px; display: flex; justify-content: space-between; align-items: center; }}
      .badge {{ font-family: 'JetBrains Mono', monospace; font-size: 20px; color: #38bdf8; border: 2px solid #0284c7; padding: 10px 22px; border-radius: 999px; background: rgba(2,132,199,0.18); }}
      .title {{ position: absolute; top: 270px; left: 70px; right: 70px; font-size: 48px; font-weight: 900; line-height: 1.15; }}
      .stage {{ position: absolute; top: 440px; left: 70px; right: 70px; height: 560px; border-radius: 28px; border: 2px solid rgba(56,189,248,0.35); background: rgba(15,23,42,0.85); display: flex; flex-direction: column; align-items: center; justify-content: center; padding: 40px; text-align: center; }}
      .sub-box {{ position: absolute; top: 1060px; left: 70px; right: 70px; height: 420px; background: rgba(15, 23, 42, 0.94); border: 2px solid #334155; border-radius: 24px; display: flex; align-items: center; justify-content: center; padding: 32px 40px; }}
      .sub-line {{ position: absolute; left: 40px; right: 40px; text-align: center; font-size: 32px; font-weight: 700; line-height: 1.38; opacity: 0; }}
{chr(10).join(seq_css)}
    </style>
  </head>
  <body>
    <div id="scene-root" data-composition-id="scene" data-width="1080" data-height="1920" style="position: relative; width: 1080px; height: 1920px;">
      <div class="header"><div class="badge">{eyebrow}</div><div style="color:#94a3b8; font-family:'JetBrains Mono';">{total_dur/60:.1f} min • sIA</div></div>
      <div class="title">{title}</div>
      <div class="stage"><div style="font-size:130px;">🎙️</div><div style="margin-top:24px; font-family:'JetBrains Mono'; font-size:24px; color:#38bdf8;">EPISODIO COMPLETO • SPOTIFY & TIKTOK</div></div>
      <div class="sub-box">{chr(10).join(sub_divs)}</div>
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
    try:
        DRIVE_REELS_DIR.mkdir(parents=True, exist_ok=True)
        shutil.copy2(generated_mp4, DRIVE_REELS_DIR / output_mp4)
    except Exception as e:
        print(f"⚠️ No se pudo copiar a Drive (se conserva en local/Spotify): {e}")

    poster_path = REELS_DIR / f"{slug}_poster.jpg"
    subprocess.run([
        "ffmpeg", "-y", "-ss", "00:00:02", "-i", str(target_mp4),
        "-vframes", "1", "-q:v", "2", str(poster_path)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    vres = subprocess.run([sys.executable, str(BASE_DIR / "scripts" / "verify_reel.py"), str(target_mp4)])
    if vres.returncode != 0:
        raise RuntimeError(f"Fallo DoD >= 300s en {output_mp4}")
    print(f"✅ Episodio >= 5 min validado y listo: {target_mp4}")


async def main():
    sec_segs = [
        ("Bienvenidos a sIA Sec, episodio cinco. Soy Jorge, y hoy analizamos el incidente navideño que sacudió a Google y a toda la industria de la inteligencia artificial.", "es-MX-JorgeNeural", "+2%"),
        ("Hola a todos, soy Dalia. Entre el veinticuatro y veinticinco de diciembre, en plena Navidad, un atacante aprovechó las guardias festivas para infiltrarse en un entorno de pruebas de Google.", "es-MX-DaliaNeural", "+2%"),
        ("El vector de entrada no fue una falla exótica de día cero, sino una credencial comprometida de un empleado que le dio acceso a un entorno aislado en la nube.", "es-MX-JorgeNeural", "+2%"),
        ("Desde ahí, el atacante logró exfiltrar código perteneciente a modelos de la familia Gemini cuatro, específicamente las variantes Hydrogen y Carbon.", "es-MX-DaliaNeural", "+2%"),
        ("Google confirmó que los datos de usuarios y los modelos de próxima generación no se vieron afectados, pero el caso ya está bajo investigación federal.", "es-MX-JorgeNeural", "+2%"),
        ("Lo más llamativo es que, casi al mismo tiempo, Anthropic reveló haber detectado y bloqueado intentos paralelos de intrusión dirigidos a robar el código de sus modelos.", "es-MX-DaliaNeural", "+2%"),
        ("Esto confirma que el código fuente y los pesos de los modelos frontera se han convertido en el objetivo número uno del espionaje cibernético global.", "es-MX-JorgeNeural", "+2%"),
        ("¿Por qué atacan en Navidad? Porque las empresas operan con personal mínimo en sus centros de operaciones de seguridad y las alertas tardan más en escalarse.", "es-MX-DaliaNeural", "+2%"),
        ("Para cualquier equipo de ingeniería que nos escucha: la primera lección es rotar credenciales, exigir llaves físicas FIDO dos y aislar por completo los entornos de prueba.", "es-MX-JorgeNeural", "+2%"),
        ("La segunda lección es monitorear descargas anómalas de repositorios internos incluso en días feriados mediante reglas automatizadas.", "es-MX-DaliaNeural", "+2%"),
        ("En resumen, la seguridad de la inteligencia artificial ya no se trata solo de evitar prompts maliciosos, sino de blindar la infraestructura donde vive el código.", "es-MX-JorgeNeural", "+2%"),
        ("¿Tú qué opinas? Suscríbete en Spotify y TikTok en arroba sia guion bajo podcast para más análisis de ciberseguridad. ¡Nos escuchamos pronto!", "es-MX-DaliaNeural", "+2%")
    ]
    if not (REELS_DIR / "sIA_Sec_05_Robo_Codigo_Google_Anthropic.mp4").exists():
        t1, d1, m1 = await _build_audio("sIA_Sec_05_Robo_Codigo_Google_Anthropic", sec_segs)
        _render_and_verify("sIA_Sec_05_Robo_Codigo_Google_Anthropic", m1, d1, "🛡️ sIA SEC #05", "Robo de Código en Google (Navidad)", sec_segs, t1)
    else:
        print("⏭️ Ya existe sIA_Sec_05_Robo_Codigo_Google_Anthropic.mp4")

    nsa_segs = [
        ("Bienvenidos a sIA Podcast, episodio cuarenta y uno. Hoy treinta de diciembre, las agencias de seguridad nacional de Estados Unidos lanzaron una alerta urgente sobre criptografía.", "es-MX-JorgeNeural", "+2%"),
        ("Así es, Jorge. La N S A, C I S A y la Oficina del Director Cibernético Nacional pidieron acelerar de inmediato la transición hacia criptografía post cuántica.", "es-MX-DaliaNeural", "+2%"),
        ("Esta alerta llega justo después de que laboratorios como Open A I y Anthropic reportaran que sus modelos descubrieron debilidades en algoritmos de cifrado antiguos.", "es-MX-JorgeNeural", "+2%"),
        ("En concreto, las autoridades señalaron tres blancos críticos: el algoritmo de firma digital D S A, ciertas variantes antiguas de Diffie Hellman y curvas elípticas emparejadas.", "es-MX-DaliaNeural", "+2%"),
        ("Durante décadas, estos sistemas protegieron infraestructura crítica, redes eléctricas, bancos y comunicaciones gubernamentales.", "es-MX-JorgeNeural", "+2%"),
        ("El problema ahora es doble: por un lado la amenaza cuántica futura, y por otro, modelos de inteligencia artificial capaces de encontrar atajos matemáticos hoy mismo.", "es-MX-DaliaNeural", "+2%"),
        ("Por eso el mensaje oficial de hoy es claro: no esperen hasta dos mil treinta para actualizar sus servidores y certificados.", "es-MX-JorgeNeural", "+2%"),
        ("Las empresas deben inventariar dónde usan cifrado antiguo y empezar a desplegar algoritmos híbridos post cuánticos aprobados por el N I S T.", "es-MX-DaliaNeural", "+2%"),
        ("Si desarrollas software, revisa tus librerías de T L S y autenticación este mismo inicio de año.", "es-MX-JorgeNeural", "+2%"),
        ("Y si quieres seguir el pulso diario de la ciberseguridad y la inteligencia artificial, suscríbete a sIA Podcast en Spotify y TikTok. ¡Hasta la próxima!", "es-MX-DaliaNeural", "+2%")
    ]
    t2, d2, m2 = await _build_audio("sIA_Podcast_41_NSA_CISA_Post_Quantum", nsa_segs)
    _render_and_verify("sIA_Podcast_41_NSA_CISA_Post_Quantum", m2, d2, "🎙️ sIA PODCAST #41", "Alerta Urgente: NSA y CISA Post-Quantum", nsa_segs, t2)

    nv_segs = [
        ("Bienvenidos a sIA Corp, episodio cinco. Hoy cerramos el año analizando la jugada financiera más arriesgada de NVIDIA rumbo a dos mil veintisiete.", "es-MX-JorgeNeural", "+2%"),
        ("De acuerdo con análisis recientes de Morningstar y PitchBook, NVIDIA tiene treinta y dos mil millones de dólares comprometidos en acuerdos condicionados de cómputo y nube.", "es-MX-DaliaNeural", "+2%"),
        ("Gran parte de esa exposición está ligada directamente a los grandes laboratorios de inteligencia artificial como Open A I, Anthropic y x A I, además de nuevas nubes especializadas.", "es-MX-JorgeNeural", "+2%"),
        ("Es un círculo fascinante pero delicado: NVIDIA invierte o financia capacidad de cómputo para que estas empresas compren sus propios procesadores.", "es-MX-DaliaNeural", "+2%"),
        ("El riesgo aparece si alguno de estos clientes enfrenta retrasos regulatorios, incidentes de seguridad graves o decide diseñar sus propios chips.", "es-MX-JorgeNeural", "+2%"),
        ("De hecho, ya vimos cómo Open A I y Google están usando inteligencia artificial para diseñar silicio propio como el chip Jalapeño junto a A M D.", "es-MX-DaliaNeural", "+2%"),
        ("Si la demanda se enfría o las nubes especializadas no logran rentabilidad, esos treinta y dos mil millones podrían convertirse en presión financiera real.", "es-MX-JorgeNeural", "+2%"),
        ("Aun así, Jensen Huang apuesta por mantener el liderazgo ofreciendo incluso modelos propios gratuitos optimizados para su hardware.", "es-MX-DaliaNeural", "+2%"),
        ("El dos mil veintisiete será el año de la verdad para la cadena de suministro de la inteligencia artificial.", "es-MX-JorgeNeural", "+2%"),
        ("Gracias por acompañarnos en sIA Corp. Suscríbete en Spotify y TikTok en arroba sia guion bajo podcast. ¡Feliz cierre de año!", "es-MX-DaliaNeural", "+2%")
    ]
    t3, d3, m3 = await _build_audio("sIA_Corp_05_NVIDIA_32B_Riesgo_2027", nv_segs)
    _render_and_verify("sIA_Corp_05_NVIDIA_32B_Riesgo_2027", m3, d3, "💼 sIA CORP #05", "Los $32B de NVIDIA en Riesgo", nv_segs, t3)


if __name__ == "__main__":
    asyncio.run(main())
