#!/usr/bin/env python3
"""
produce_relato_smiling_man.py - Episodio Completo sIA Relatos #01
Adaptación inmersiva de "The Smiling Man" (r/LetsNotMeet, u/blue_tidal)
Voz: es-MX-JorgeNeural (-4% ritmo nocturno) + Cama ambiental (-16 LUFS)
"""

import sys
import shutil
import asyncio
import subprocess
from pathlib import Path
import edge_tts

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

BASE_DIR = Path(r"C:\Carlos\noticias_podcast")
EPISODES_DIR = BASE_DIR / "episodes"
SPOTIFY_DIR = Path(r"C:\Users\c_a_c\Music\NoticIAs")
TEMP_DIR = BASE_DIR / "scratch" / "relato_smiling_man"

EPISODES_DIR.mkdir(parents=True, exist_ok=True)
SPOTIFY_DIR.mkdir(parents=True, exist_ok=True)
TEMP_DIR.mkdir(parents=True, exist_ok=True)

VOICE = "es-MX-JorgeNeural"
RATE = "-4%"
PITCH = "-2Hz"
OUTPUT_MP3 = "sIA_Relatos_01_El_Hombre_Sonriente_2026-12-03.mp3"

SEGMENTS = [
    "Bienvenidos a sIA Relatos. Historias reales de madrugada que nacieron en los rincones más oscuros de internet. Hoy adaptamos uno de los testimonios más votados en la historia de Reddit: El Hombre Sonriente.",
    "Todo ocurrió hace unos cinco años, cuando yo vivía en una ciudad grande, en un departamento pequeño cerca del centro. En esa época trabajaba turnos partidos y solía salir a caminar de noche para despejar la cabeza. Eran casi las dos de la mañana cuando salí a dar una vuelta por una avenida amplia, flanqueada por edificios viejos y lámparas de vapor de sodio que teñían todo de un naranja enfermizo.",
    "La calle estaba completamente muerta. Ni un solo auto, ni un perro, ni una ventana encendida. Solo el zumbido eléctrico de los postes y el eco de mis propios tenis sobre la banqueta húmeda.",
    "Al doblar una esquina, a unos cien metros frente a mí, vi una silueta saliendo de un callejón lateral. Al principio pensé que era alguien pasado de copas regresando de un bar. Pero conforme me acerqué un poco más, algo en su forma de moverse me heló la sangre.",
    "Era un hombre alto, delgado, vestido con un traje antiguo, oscuro y demasiado holgado para su cuerpo. No caminaba: estaba bailando. Daba dos pasos lentos hacia adelante, hacía una pirueta torpe, y luego avanzaba de lado como si estuviera siguiendo una música que solo él podía escuchar.",
    "Me detuve en seco bajo un poste de luz. Mi instinto me dijo que cruzara la calle de inmediato. Así que bajé de la banqueta, crucé los cuatro carriles vacíos y seguí caminando por la acera contraria, fingiendo que revisaba mi teléfono, pero sin quitarle el ojo de encima.",
    "Cuando llegué a su altura, desde el otro lado de la avenida, el hombre se detuvo en mitad de un giro. Quedó completamente inmóvil, dándome la espalda. Durante diez segundos eternos no se movió ni un milímetro. Luego, muy despacio, giró únicamente la cabeza por encima de su hombro.",
    "No estaba borracho. Sus ojos estaban abiertos de par en par, fijos directamente en mí, sin parpadear. Y su boca... su boca estaba estirada en una sonrisa enorme, antinatural, casi teatral, que le partía el rostro de oreja a oreja.",
    "Sentí un nudo helado en el estómago. Apresuré el paso sin mirar atrás, tratando de convencerme de que solo era un tipo raro buscando asustar a alguien. Pero cuando volví a mirar de reojo por encima del hombro, el hombre ya no estaba en la otra acera.",
    "Estaba cruzando la calle en línea recta hacia mí. Y no venía caminando. Venía dando zancadas largas y rápidas, con la cabeza echada hacia atrás, mirando al cielo mientras sonreía, pero avanzando directo hacia mi posición con una precisión espantosa.",
    "Empecé a caminar lo más rápido que pude sin llegar a correr, porque una parte absurda de mi cerebro pensaba que si corría, él también correría. Escuché sus zapatos golpear el asfalto detrás de mí. Cada vez más cerca. Cada vez más rápido.",
    "Giré en la siguiente esquina casi resbalando y corrí con todas mis fuerzas dos cuadras completas hacia una avenida principal donde sabía que había una tienda de conveniencia abierta las veinticuatro horas. Al entrar por la puerta automática y escuchar la campanilla, me di la vuelta jadeando.",
    "El hombre estaba parado exactamente en la esquina de enfrente, bajo la luz naranja del último poste. No cruzó. No se acercó a las luces fluorescentes de la tienda. Simplemente se quedó ahí, inmóvil, mirándome a través del cristal con esa misma sonrisa imposible.",
    "Después de lo que parecieron veinte minutos, dio media vuelta, levantó los brazos como si saludara a un público invisible, y se perdió bailando hacia la oscuridad del callejón por donde había aparecido. Nunca volví a caminar solo después de la medianoche.",
    "Esto fue sIA Relatos. Si te gustó esta historia real de Reddit, suscríbete en Spotify y cuéntanos en TikTok qué habrías hecho tú en esa esquina. Nos escuchamos en la próxima madrugada."
]

async def main():
    print("="*60)
    print("🎙️ PRODUCIENDO: sIA Relatos #01 - El Hombre Sonriente")
    print("="*60)

    chunk_files = []
    for i, text in enumerate(SEGMENTS):
        out_f = TEMP_DIR / f"seg_{i:02d}.mp3"
        comm = edge_tts.Communicate(text, VOICE, rate=RATE, pitch=PITCH)
        await comm.save(str(out_f))
        chunk_files.append(out_f)
        print(f"   [OK] Segmento {i+1}/{len(SEGMENTS)}")

    concat_list = TEMP_DIR / "concat.txt"
    with open(concat_list, "w", encoding="utf-8") as f:
        for cf in chunk_files:
            p = str(cf).replace("\\", "/")
            f.write(f"file '{p}'\n")
            # Pausa dramática de silencio entre párrafos usando anullsrc no hace falta si concat directo,
            # pero Edge-TTS ya incluye respiración natural al final de cada párrafo.

    music_src = BASE_DIR / "assets" / "audio_library" / "music_isolated_tension.mp3"
    final_mp3 = EPISODES_DIR / OUTPUT_MP3
    spotify_mp3 = SPOTIFY_DIR / OUTPUT_MP3

    cmd = [
        "ffmpeg", "-y",
        "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-stream_loop", "-1", "-i", str(music_src),
        "-filter_complex",
        "[1:a]volume=0.028,afade=t=in:st=0:d=2.0[bg];"
        "[0:a][bg]amix=inputs=2:duration=first:dropout_transition=3:normalize=0,"
        "acompressor=threshold=-20dB:ratio=2.5:attack=15:release=150,"
        "loudnorm=I=-16:TP=-1.5:LRA=9[aout]",
        "-map", "[aout]",
        "-c:a", "libmp3lame", "-b:a", "192k",
        str(final_mp3)
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    shutil.copy2(final_mp3, spotify_mp3)

    dur = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(final_mp3)],
        stdout=subprocess.PIPE, text=True, check=True
    ).stdout.strip()

    print(f"✅ Episodio listo: {final_mp3} ({float(dur)/60:.2f} min)")
    print(f"   -> Copiado a Spotify: {spotify_mp3}")

if __name__ == "__main__":
    asyncio.run(main())
