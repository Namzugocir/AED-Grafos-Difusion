"""Ejecuta los dos analisis C++ sin sobrescribir las referencias."""
import os
import subprocess
from pathlib import Path

if __name__ == '__main__':
    root = Path(__file__).resolve().parents[1]
    exe = root / ('aed.exe' if os.name == 'nt' else 'aed')
    for nombre, salida in [('facebook_combined', 'facebook'), ('email-Eu-core', 'email')]:
        subprocess.run([str(exe), f'data/processed/{nombre}.txt', '--estructura', f'results/estructura_{salida}_local.json'], cwd=root, check=True)
