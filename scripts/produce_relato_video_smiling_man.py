#!/usr/bin/env python3
"""
produce_relato_video_smiling_man.py - Video-Podcast Completo (4:31 min)
Motor: sia-reel-factory (HyperFrames GPU + FFmpeg -16 LUFS)
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = Path(r"C:\Carlos\noticias_podcast")
ENGINE_DIR = BASE_DIR / "sia_tiktok_batch_engine"
REELS_DIR = BASE_DIR / "reels"
SPOTIFY_REELS_DIR = Path(r"C:\Users\c_a_c\Music\NoticIAs\Reels")
TEMP_DIR = BASE_DIR / "scratch" / "relato_smiling_man"
EPISODE_MP3 = BASE_DIR / "episodes" / "sIA_Relatos_01_El_Hombre_Sonriente_2026-12-03.mp3"
NODE_PATH = r"C:\Carlos\nodejs"

OUTPUT_MP4 = "sIA_Relatos_01_El_Hombre_Sonriente.mp4"

SEGMENTS_TEXT = [
    "Bienvenidos a sIA Relatos. Historias reales de madrugada nacidas en Reddit: El Hombre Sonriente.",
    "Hace cinco años salí a caminar cerca de las dos de la mañana bajo lámparas de sodio color naranja enfermizo.",
    "La calle estaba completamente muerta. Solo el zumbido eléctrico de los postes y mis pasos en la banqueta.",
    "Al doblar una esquina, a cien metros, vi una silueta saliendo de un callejón lateral.",
    "Un hombre alto con traje antiguo demasiado holgado. No caminaba: estaba bailando con piruetas torpes.",
    "Me detuve bajo un poste, crucé la avenida vacía y seguí por la acera contraria sin quitarle el ojo.",
    "Al llegar a su altura, se detuvo en seco. Quedó inmóvil de espaldas... y giró solo la cabeza sobre su hombro.",
    "Ojos abiertos sin parpadear. Y una sonrisa enorme, antinatural, que le partía el rostro de oreja a oreja.",
    "Apresuré el paso con un nudo en el estómago. Cuando volví a mirar, ya no estaba en la otra acera.",
    "Venía cruzando en línea recta hacia mí, dando zancadas largas con la cabeza echada hacia atrás.",
    "Caminé lo más rápido posible sin correr. Escuché sus zapatos golpear el asfalto detrás de mí, cada vez más cerca.",
    "Doblé la esquina y corrí dos cuadras hasta una tienda abierta las veinticuatro horas. Entré jadeando.",
    "El hombre quedó parado en la esquina de enfrente, bajo el poste naranja, mirándome a través del cristal.",
    "Levantó los brazos saludando a la nada y se perdió bailando en la oscuridad. Nunca volví a caminar de noche.",
    "Esto fue sIA Relatos. Suscríbete en Spotify y cuéntanos en TikTok qué habrías hecho tú."
]

# Mapeo de los 15 segmentos a 5 escenas visuales (0..4)
SEG_TO_SCENE = [0, 0, 0, 1, 1, 1, 2, 2, 3, 3, 3, 4, 4, 4, 4]

def _dur(path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        stdout=subprocess.PIPE, text=True, check=True
    )
    return float(res.stdout.strip())

def main():
    print("="*60)
    print("🎬 GENERANDO VIDEO-PODCAST COMPLETO: El Hombre Sonriente")
    print("="*60)

    total_dur = _dur(EPISODE_MP3)
    shutil.copy2(EPISODE_MP3, ENGINE_DIR / "assets" / "current_clip.mp3")

    # Calcular tiempos exactos de cada segmento
    timings = []
    cursor = 0.0
    for i in range(len(SEGMENTS_TEXT)):
        seg_mp3 = TEMP_DIR / f"seg_{i:02d}.mp3"
        d = _dur(seg_mp3)
        timings.append((cursor, cursor + d))
        cursor += d
    timings[-1] = (timings[-1][0], total_dur)

    # Generar keyframes CSS para subtítulos y escenas
    sub_css = []
    sub_divs = []
    for i, (st, en) in enumerate(timings):
        p_st = (st / total_dur) * 100.0
        p_en = (en / total_dur) * 100.0
        sub_css.append(
            f"      @keyframes subK{i} {{\n"
            f"        0%, {max(0.0, p_st - 0.05):.2f}% {{ opacity: 0; transform: translateY(10px); }}\n"
            f"        {p_st:.2f}%, {p_en:.2f}% {{ opacity: 1; transform: translateY(0); }}\n"
            f"        {min(100.0, p_en + 0.05):.2f}%, 100% {{ opacity: 0; transform: translateY(-10px); }}\n"
            f"      }}\n"
            f"      #sub-{i} {{ animation: subK{i} {total_dur:.2f}s linear forwards; }}"
        )
        sub_divs.append(f'        <div id="sub-{i}" class="sub-line">{SEGMENTS_TEXT[i]}</div>')

    # Calcular rangos de las 5 escenas
    scene_ranges = []
    for sc_id in range(5):
        idxs = [i for i, s in enumerate(SEG_TO_SCENE) if s == sc_id]
        s_start = timings[idxs[0]][0]
        s_end = timings[idxs[-1]][1]
        scene_ranges.append((s_start, s_end))

    scene_css = []
    for sc_id, (st, en) in enumerate(scene_ranges):
        p_st = (st / total_dur) * 100.0
        p_en = (en / total_dur) * 100.0
        if sc_id == 0:
            scene_css.append(
                f"      @keyframes scK{sc_id} {{ 0%, {p_en:.2f}% {{ opacity: 1; }} {min(100.0, p_en + 0.2):.2f}%, 100% {{ opacity: 0; }} }}\n"
                f"      #sc-{sc_id} {{ animation: scK{sc_id} {total_dur:.2f}s linear forwards; }}"
            )
        elif sc_id == 4:
            scene_css.append(
                f"      @keyframes scK{sc_id} {{ 0%, {p_st:.2f}% {{ opacity: 0; }} {min(100.0, p_st + 0.2):.2f}%, 100% {{ opacity: 1; }} }}\n"
                f"      #sc-{sc_id} {{ animation: scK{sc_id} {total_dur:.2f}s linear forwards; }}"
            )
        else:
            scene_css.append(
                f"      @keyframes scK{sc_id} {{ 0%, {p_st:.2f}% {{ opacity: 0; }} {min(100.0, p_st + 0.2):.2f}%, {p_en:.2f}% {{ opacity: 1; }} {min(100.0, p_en + 0.2):.2f}%, 100% {{ opacity: 0; }} }}\n"
                f"      #sc-{sc_id} {{ animation: scK{sc_id} {total_dur:.2f}s linear forwards; }}"
            )

    # Actualizar index.html con la duración exacta del episodio
    index_html = f"""<!doctype html>
<html lang="es" data-resolution="portrait">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #05060a; }}
      #root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; }}
      .clip {{ position: absolute; inset: 0; width: 1080px; height: 1920px; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="sia_reel_factory" data-no-timeline data-start="0" data-duration="{total_dur:.2f}" data-width="1080" data-height="1920">
      <audio id="bg-audio" class="clip" data-start="0" data-duration="{total_dur:.2f}" data-track-index="0" data-volume="1.0" src="assets/current_clip.mp3"></audio>
      <div id="main-scene" class="clip" data-composition-id="scene" data-composition-src="compositions/scene.html" data-start="0" data-duration="{total_dur:.2f}" data-track-index="1"></div>
    </div>
  </body>
</html>"""
    (ENGINE_DIR / "index.html").write_text(index_html, encoding="utf-8")

    # Escribir scene.html
    scene_html = f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <style>
      @import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@800;900&family=Space+Grotesk:wght@600;700&display=swap');
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      body {{ width: 1080px; height: 1920px; background: #05060a; color: #f8fafc; font-family: 'Space Grotesk', sans-serif; overflow: hidden; }}
      .header {{ position: absolute; top: 160px; left: 60px; right: 60px; display: flex; justify-content: space-between; align-items: center; z-index: 20; }}
      .badge {{ background: rgba(249, 115, 22, 0.15); border: 2px solid #f97316; color: #fb923c; padding: 10px 22px; border-radius: 999px; font-weight: 900; font-size: 22px; letter-spacing: 2px; }}
      .title-box {{ position: absolute; top: 250px; left: 60px; right: 60px; z-index: 20; }}
      .ep-title {{ font-family: 'Montserrat', sans-serif; font-size: 52px; font-weight: 900; line-height: 1.1; color: #ffffff; text-shadow: 0 4px 24px rgba(249, 115, 22, 0.45); }}
      .stage {{ position: absolute; top: 410px; left: 60px; right: 60px; height: 760px; border-radius: 28px; border: 2px solid rgba(249, 115, 22, 0.35); background: radial-gradient(circle at 50% 25%, #2a1205 0%, #05060a 75%); overflow: hidden; }}
      .sc-layer {{ position: absolute; inset: 0; display: flex; flex-direction: column; justify-content: center; align-items: center; padding: 48px; text-align: center; opacity: 0; }}
      .sc-icon {{ font-size: 140px; margin-bottom: 24px; filter: drop-shadow(0 0 30px rgba(249,115,22,0.5)); }}
      .sc-label {{ font-size: 28px; font-weight: 800; color: #fdba74; letter-spacing: 3px; text-transform: uppercase; }}
      .sub-box {{ position: absolute; top: 1210px; left: 60px; right: 60px; height: 240px; background: rgba(15, 23, 42, 0.9); border: 2px solid #334155; border-radius: 24px; display: flex; align-items: center; justify-content: center; padding: 28px 36px; overflow: hidden; }}
      .sub-line {{ position: absolute; left: 36px; right: 36px; text-align: center; font-family: 'Montserrat', sans-serif; font-size: 32px; font-weight: 800; line-height: 1.35; color: #ffffff; opacity: 0; }}
      .footer {{ position: absolute; bottom: 180px; left: 60px; right: 60px; display: flex; justify-content: space-between; font-size: 22px; color: #94a3b8; font-weight: 700; }}
{chr(10).join(scene_css)}
{chr(10).join(sub_css)}
    </style>
  </head>
  <body>
    <div id="scene-root" data-composition-id="scene" data-width="1080" data-height="1920" style="position: relative; width: 1080px; height: 1920px;">
      <div class="header">
        <div class="badge">🌙 sIA RELATOS #01</div>
        <div style="color:#94a3b8; font-weight:700; font-size:20px;">r/LetsNotMeet</div>
      </div>
      <div class="title-box">
        <div class="ep-title">El Hombre Sonriente</div>
      </div>
      <div class="stage">
        <div id="sc-0" class="sc-layer"><div class="sc-icon">🌆</div><div class="sc-label">02:00 AM • Avenida Vacía</div></div>
        <div id="sc-1" class="sc-layer"><div class="sc-icon">🕺</div><div class="sc-label">La Silueta Bailando</div></div>
        <div id="sc-2" class="sc-layer"><div class="sc-icon">😶</div><div class="sc-label">La Sonrisa Imposible</div></div>
        <div id="sc-3" class="sc-layer"><div class="sc-icon">🏃</div><div class="sc-label">La Persecución</div></div>
        <div id="sc-4" class="sc-layer"><div class="sc-icon">🏪</div><div class="sc-label">Tienda 24 Horas</div></div>
      </div>
      <div class="sub-box">
{chr(10).join(sub_divs)}
      </div>
      <div class="footer">
        <span>sIA Podcast • Relatos de Madrugada</span>
        <span style="color:#10b981;">SPOTIFY & TIKTOK</span>
      </div>
    </div>
  </body>
</html>"""
    (ENGINE_DIR / "compositions" / "scene.html").write_text(scene_html, encoding="utf-8")

    # Render con HyperFrames GPU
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
    print(f"✅ Video-Podcast completo renderizado: {target_mp4}")

if __name__ == "__main__":
    main()
