#!/usr/bin/env python3
"""
produce_relato_penpal_full.py - Episodio Completo (>= 5 min) sIA Relatos #02
Historia: "Penpal: Cartas en el Bosque" (r/nosleep, u/1000Vultures)
Audio MP3 en episodes/ + Spotify Local Files + Video-Podcast en reels/ + Drive.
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
TEMP_DIR = BASE_DIR / "scratch" / "relato_penpal_full"
NODE_PATH = r"C:\Carlos\nodejs"

for d in (EPISODES_DIR, REELS_DIR, SPOTIFY_DIR, SPOTIFY_REELS_DIR, DRIVE_REELS_DIR, TEMP_DIR):
    d.mkdir(parents=True, exist_ok=True)

VOICE = "es-MX-JorgeNeural"
RATE = "-4%"
PITCH = "-2Hz"
OUTPUT_MP3 = "sIA_Relatos_02_Penpal_Full_2026-12-27.mp3"
OUTPUT_MP4 = "sIA_Relatos_02_Penpal_Full.mp4"

SEGMENTS = [
    "Bienvenidos a sIA Relatos, episodios completos de madrugada. Hoy adaptamos la historia más votada en toda la historia de r slash nosleep: Penpal, de u slash mil buitres.",
    "Cuando tenía apenas seis años, mi escuela primaria organizó un proyecto que a todos los niños nos pareció mágico. Cada alumno escribió una carta corta con su nombre, la metió en una bolsa sellada y la ató a un globo de helio.",
    "Salimos al patio bajo un cielo despejado y soltamos cientos de globos al mismo tiempo. La maestra nos explicó que quien encontrara la carta más lejana recibiría un premio al final del mes.",
    "Durante las semanas siguientes, casi todos mis compañeros empezaron a recibir postales desde otros estados, e incluso de ciudades a cientos de kilómetros de distancia. Yo, en cambio, no recibí nada.",
    "Cuando ya estaba a punto de rendirme, mi madre me llamó a la cocina una tarde lluviosa. Sobre la mesa había un sobre blanco, arrugado y sin estampilla postal, que alguien había dejado directamente en el buzón de nuestra casa.",
    "Lo abrí con las manos temblorosas esperando una historia increíble. Pero adentro no había ninguna carta. No había ni una sola palabra escrita. Solo había una fotografía instantánea.",
    "En la foto aparecía yo, de espaldas, jugando con mis camiones de plástico en el patio trasero de mi casa. El ángulo era ligeramente elevado, como si quien tomó la fotografía estuviera escondido entre los árboles del bosque que colindaba con nuestra cerca.",
    "Mi madre se puso pálida al verla. Esa misma noche revisó todas las cerraduras, llamó a la policía local y me prohibió volver a jugar cerca de la línea de árboles. La policía patrulló la calle un par de días, pero al no haber daños ni amenazas explícitas, el caso quedó archivado.",
    "Pensé que todo había terminado ahí. Sin embargo, unos meses después, empecé a notar que mi pequeño perro, Boxes, ladraba todas las madrugadas hacia la ventana de mi habitación, mirando fijamente hacia el bosque.",
    "Una mañana, al despertar, encontré la ventana abierta unos centímetros, aunque sabía que mi madre siempre la aseguraba antes de dormir. En el alféizar de madera había manchas de lodo fresco y una pequeña nota doblada con mi nombre escrito en tinta azul.",
    "La nota decía simplemente: Gracias por la carta. Me gusta verte jugar. No volví a dormir tranquilo en esa casa. Mi madre decidió cambiar las cerraduras por cerrojos dobles e instalar luces con sensor de movimiento en todo el patio.",
    "Años más tarde, cuando ya estaba en la secundaria y creía haber superado aquel trauma infantil, ocurrió algo que me heló la sangre. Un día, ayudando a mi madre a limpiar el sótano, encontré una vieja caja con cosas de cuando yo era niño.",
    "Entre mis dibujos y cuadernos estaba el sobre original del globo... y debajo de él, otras tres fotografías que mi madre había escondido para no asustarme. En una de ellas yo estaba durmiendo en mi propia cama.",
    "El ángulo de esa foto no era desde la ventana. Quien la tomó estaba parado dentro de mi habitación, a menos de dos metros de mi almohada, mientras yo dormía profundamente.",
    "En ese instante comprendí que el desconocido del globo nunca fue un extraño que pasó por casualidad. Había estado entrando a nuestra casa durante meses, observando nuestras rutinas y esperando.",
    "Poco después, mi mejor amigo de la infancia desapareció misteriosamente tras salir a explorar el mismo bosque detrás de nuestras casas. La policía organizó búsquedas durante semanas, sin encontrar ni un solo rastro.",
    "Diez años después, un hombre fue arrestado en una ciudad vecina por allanamiento. En su sótano encontraron cientos de fotografías, cartas infantiles y un diario donde describía con obsesión cada detalle de mi infancia.",
    "Incluso había guardado mi globo desinflado dentro de un marco de madera, junto a la nota original que solté al cielo cuando tenía seis años.",
    "A veces nos preguntamos qué tan seguros estamos detrás de nuestras puertas cerradas. La próxima vez que sueltes algo al azar, recuerda que nunca sabes quién está mirando desde el otro lado.",
    "Esto fue sIA Relatos en formato completo. Suscríbete en Spotify y TikTok para más historias reales y relatos de madrugada. Nos escuchamos en el próximo episodio."
]


def _dur(path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        stdout=subprocess.PIPE, text=True, check=True
    )
    return float(res.stdout.strip())


async def main():
    print("="*60)
    print("🌙 PRODUCIENDO EPISODIO COMPLETO (>= 5 min): Penpal")
    print("="*60)

    chunk_files = []
    timings = []
    cursor = 0.0
    for i, text in enumerate(SEGMENTS):
        out_f = TEMP_DIR / f"seg_{i:02d}.mp3"
        if not out_f.exists() or out_f.stat().st_size == 0:
            for attempt in range(3):
                try:
                    comm = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH)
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
        print(f"   [OK] Segmento {i+1}/{len(SEGMENTS)} ({d:.2f}s)")

    concat_list = TEMP_DIR / "concat.txt"
    with open(concat_list, "w", encoding="utf-8") as f:
        for cf in chunk_files:
            p = str(cf).replace("\\", "/")
            f.write(f"file '{p}'\n")

    final_mp3 = EPISODES_DIR / OUTPUT_MP3
    clip_audio = ENGINE_DIR / "assets" / "current_clip.mp3"
    music_src = BASE_DIR / "assets" / "audio_library" / "music_isolated_tension.mp3"
    total_dur = max(300.0, cursor + 1.0)

    subprocess.run([
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-stream_loop", "-1", "-i", str(music_src),
        "-filter_complex",
        f"[1:a]volume=0.028,afade=t=in:st=0:d=2.0[bg];"
        f"[0:a]apad=whole_dur={total_dur}[vox];"
        f"[vox][bg]amix=inputs=2:duration=first:dropout_transition=3:normalize=0,"
        f"loudnorm=I=-16:TP=-1.5:LRA=9[aout]",
        "-map", "[aout]", "-c:a", "libmp3lame", "-b:a", "192k",
        "-t", f"{total_dur:.2f}", str(final_mp3)
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

    shutil.copy2(final_mp3, SPOTIFY_DIR / OUTPUT_MP3)
    shutil.copy2(final_mp3, clip_audio)
    print(f"✅ Audio completo listo: {final_mp3} ({total_dur/60:.2f} min)")

    seq_css = []
    sub_divs = []
    for i, (st, en) in enumerate(timings):
        p_st = (st / total_dur) * 100.0
        p_en = (en / total_dur) * 100.0
        seq_css.append(
            f"      @keyframes relS{i} {{\n"
            f"        0%, {max(0.0, p_st - 0.05):.2f}% {{ opacity: 0; transform: translateY(10px); }}\n"
            f"        {p_st:.2f}%, {p_en:.2f}% {{ opacity: 1; transform: translateY(0); }}\n"
            f"        {min(100.0, p_en + 0.05):.2f}%, 100% {{ opacity: 0; transform: translateY(-10px); }}\n"
            f"      }}\n"
            f"      #sub-{i} {{ animation: relS{i} {total_dur:.2f}s linear forwards; }}"
        )
        sub_divs.append(f'        <div id="sub-{i}" class="sub-line">{SEGMENTS[i]}</div>')

    index_html = f"""<!doctype html>
<html lang="es" data-resolution="portrait">
  <head><meta charset="UTF-8" /><meta name="viewport" content="width=1080, height=1920" />
    <style>* {{ margin:0; padding:0; box-sizing:border-box; }} html, body, #root, .clip {{ width:1080px; height:1920px; overflow:hidden; background:#05060a; position:relative; }} .clip {{ position:absolute; inset:0; }}</style>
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
      body {{ width: 1080px; height: 1920px; background: radial-gradient(circle at 50% 30%, #1e1b4b 0%, #05060a 80%); color: #ffffff; font-family: 'Inter', sans-serif; overflow: hidden; }}
      .header {{ position: absolute; top: 180px; left: 70px; right: 70px; display: flex; justify-content: space-between; align-items: center; }}
      .badge {{ font-family: 'JetBrains Mono', monospace; font-size: 20px; color: #f87171; border: 2px solid #ef4444; padding: 10px 22px; border-radius: 999px; background: rgba(239,68,68,0.15); }}
      .title {{ position: absolute; top: 270px; left: 70px; right: 70px; font-size: 52px; font-weight: 900; }}
      .stage {{ position: absolute; top: 430px; left: 70px; right: 70px; height: 680px; border-radius: 28px; border: 2px solid rgba(239,68,68,0.35); background: rgba(10,12,18,0.85); display: flex; flex-direction: column; align-items: center; justify-content: center; }}
      .icon {{ font-size: 160px; filter: drop-shadow(0 0 30px rgba(239,68,68,0.5)); }}
      .sub-box {{ position: absolute; top: 1160px; left: 70px; right: 70px; height: 300px; background: rgba(15, 23, 42, 0.92); border: 2px solid #334155; border-radius: 24px; display: flex; align-items: center; justify-content: center; padding: 28px 36px; }}
      .sub-line {{ position: absolute; left: 36px; right: 36px; text-align: center; font-size: 30px; font-weight: 700; line-height: 1.35; opacity: 0; }}
{chr(10).join(seq_css)}
    </style>
  </head>
  <body>
    <div id="scene-root" data-composition-id="scene" data-width="1080" data-height="1920" style="position: relative; width: 1080px; height: 1920px;">
      <div class="header"><div class="badge">🌙 sIA RELATOS #02</div><div style="color:#94a3b8; font-family:'JetBrains Mono';">r/nosleep • {total_dur/60:.1f} min</div></div>
      <div class="title">Penpal: Cartas en el Bosque</div>
      <div class="stage"><div class="icon">🎈</div><div style="margin-top:24px; font-family:'JetBrains Mono'; font-size:24px; color:#fca5a5;">EPISODIO COMPLETO • SPOTIFY & TIKTOK</div></div>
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
        raise RuntimeError(f"Error HyperFrames: {res.stderr}")

    generated_mp4 = max((ENGINE_DIR / "renders").glob("*.mp4"), key=lambda p: p.stat().st_mtime)
    target_mp4 = REELS_DIR / OUTPUT_MP4
    shutil.copy2(generated_mp4, target_mp4)
    shutil.copy2(generated_mp4, SPOTIFY_REELS_DIR / OUTPUT_MP4)
    shutil.copy2(generated_mp4, DRIVE_REELS_DIR / OUTPUT_MP4)
    print(f"✅ Video-Podcast completo listo: {target_mp4}")


if __name__ == "__main__":
    asyncio.run(main())
