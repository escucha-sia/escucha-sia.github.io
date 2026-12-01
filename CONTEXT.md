# CONTEXT.md — Estado Actual de `noticias_podcast` (`sIA Podcast` & `notisIAs`)

**Última actualización:** 2026-12-01  
**Workspace:** `c:\Carlos\noticias_podcast`

---

## 1. Archivos que Componen el Flujo Actual (`notisIAs` Split-Screen)

### Orquestación y Renderizado
- [`scripts/produce_notisias_reel.py`](scripts/produce_notisias_reel.py): Pipeline principal del formato **Split-Screen** para la sección diaria **`notisIAs`**. Sintetiza voz con Edge-TTS, masteriza audio con FFmpeg (`-16 LUFS` EBU R128), genera la composición HTML y renderiza a MP4 (1080x1920, 45.0s) mediante HyperFrames GPU.
- [`scripts/verify_reel.py`](scripts/verify_reel.py): Auditoría determinista (Prueba de Terminado / DoD): valida duración, resolución 1080x1920, stream de audio AAC, peso del archivo y poster frame.
- `scripts/upload_reel_to_tiktok.py`: Publicador automatizado de reels hacia la cuenta de TikTok (`@sia_podcast`).

### Motor Visual (HyperFrames)
- [`sia_tiktok_batch_engine/index.html`](sia_tiktok_batch_engine/index.html): Composición raíz (`data-composition-id="sia_reel_factory"`, 45.0s, 1080x1920) que enlaza el audio maestro (`assets/current_clip.mp3`) y la escena (`compositions/scene.html`).
- [`sia_tiktok_batch_engine/compositions/scene.html`](sia_tiktok_batch_engine/compositions/scene.html): Escena Split-Screen (`data-composition-id="scene"`) con:
  - Parte superior: Estudio virtual con avatar.
  - Centro: Cintillo dinámico de subtítulos sincronizados.
  - Parte inferior: Videowall de evidencia técnica (3 noticias + cierre).
- **Assets de Avatar y Audio en `sia_tiktok_batch_engine/assets/`:**
  - `dalia_host.png`: Avatar anterior (Dalia).
  - `kai_64.png`, `kai_upscaled.png`, `kai_face_test.png`: Sprites pixel art estilo NES/SNES (16-bit) del nuevo avatar aprobado **Kai**.
  - `test_kai_carlota.mp3`: Archivo de prueba vacío (`0 bytes`) tras fallo de `edge-tts` (`NoAudioReceived`).

### Entregables Generados
- `reels/notisIAs_01_Blackwell_VibeCoding_MCP.mp4` (11.48 MB, 45.01s, 1080x1920) y `reels/notisIAs_01_Blackwell_VibeCoding_MCP_poster.jpg`.
- `02_Reels_Shorts/notisIAs_01_Blackwell_VibeCoding_MCP.md`: Ficha técnica en Obsidian.
- Copia sincronizada en Spotify Local Files: `C:\Users\c_a_c\Music\NoticIAs\Reels\`.

---

## 2. Qué Ya Está Funcionando
- **Branding oficial:** Sección diaria bautizada como **`notisIAs`** (`noti` + `sIA` + `s`).
- **Pipeline de video Split-Screen:** Renderizado 100% local en GPU con HyperFrames (`data-composition-id="scene"` + `@keyframes` CSS deterministas) y audio masterizado a `-16 LUFS`.
- **Piloto v1 (`notisIAs #01`):** Producido, verificado con `verify_reel.py` (DoD 100% PASS) y respaldado en Git (`main`).
- **Nuevo Avatar Aprobado:** **Kai** en estilo pixel art grueso 16-bit NES/SNES (`kai_64.png` / `kai_upscaled.png`).

---

## 3. Siguiente Paso Pendiente
1. **Seleccionar y validar la voz juvenil para Kai** en Edge-TTS (resolver el error `NoAudioReceived` al probar `es-MX-CarlotaNeural`, `es-CO-SalomeNeural` o `es-US-PalomaNeural`).
2. **Integrar el avatar pixelado de Kai** en `produce_notisias_reel.py` / `scene.html` reemplazando a `dalia_host.png`.
3. **Sincronizar los movimientos del avatar (boca/gestos/animación)** estrictamente con el audio y guion hablado (regla en `.agent/rules/podcast.md`).
4. **Re-renderizar el piloto `notisIAs #01` con Kai** y validar con `verify_reel.py` antes de subir a TikTok.
