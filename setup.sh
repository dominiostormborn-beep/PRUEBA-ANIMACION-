#!/usr/bin/env bash
# Instala dependencias del motor de animación (Blender como módulo, Skia, Whisper).
set -e
apt-get install -y -q libegl1 libgl1 libxkbcommon0 libsm6 libxi6 libxxf86vm1 libxfixes3 libxrender1 ffmpeg >/dev/null \
  || (apt-get update -q >/dev/null && apt-get install -y -q libegl1 libgl1 libxkbcommon0 libsm6 libxi6 libxxf86vm1 libxfixes3 libxrender1 ffmpeg >/dev/null)
pip install -q bpy skia-python faster-whisper numpy
# motor 3D en tiempo real (three.js en Chromium headless; Playwright + Chromium vienen preinstalados en la sesión)
(cd "$(dirname "$0")/engine3d" && npm install --silent)
HF_HUB_DISABLE_XET=1 python3 -c "from faster_whisper import WhisperModel; WhisperModel('small', device='cpu', compute_type='int8')"
python3 -c "import bpy, skia; print('Blender', bpy.app.version_string, '| Skia', skia.__version__)"
