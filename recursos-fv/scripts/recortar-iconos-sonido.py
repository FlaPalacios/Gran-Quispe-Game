"""Recorta los cuatro íconos de sonido y música de la lámina de Flavio.

La lámina (recursos-fv/graficos/iconos/sonido-musica.png) trae en una cuadrícula de 2x2:
sonido, sonido tachado, música y música tachada. Ya viene con transparencia; por si queda
algún resto del fondo blanco, lo casi blanco también se vuelve transparente (ningún ícono usa
blanco: son naranja, marrón, rojo y contorno negro).

Se corre desde la raíz del proyecto:  python "recursos-fv/scripts/recortar-iconos-sonido.py"
Necesita:  pip install pillow numpy
"""
import numpy as np
from PIL import Image

SOURCE = 'recursos-fv/graficos/iconos/sonido-musica.png'
TARGET = 'src/assets/images/shared'
SIZE = 128  # se ven a 28-32 px: el doble y algo para pantallas densas
# Cuadrante (columna, fila) → nombre
ICONS = {(0, 0): 'icono-sonido', (1, 0): 'icono-sonido-off', (0, 1): 'icono-musica', (1, 1): 'icono-musica-off'}

sheet = np.asarray(Image.open(SOURCE).convert('RGBA')).astype(np.float32)
h, w = sheet.shape[:2]
icons = {}
for (col, row), name in ICONS.items():
    cell = sheet[row * h // 2:(row + 1) * h // 2, col * w // 2:(col + 1) * w // 2].copy()
    # Transparencia según cuán blanco es: blanco puro desaparece, del 200 para abajo queda
    lightest = cell[..., :3].min(axis=2)
    cell[..., 3] = np.minimum(cell[..., 3], np.clip((245 - lightest) / 45, 0, 1) * 255)
    ys, xs = np.nonzero(cell[..., 3] > 8)
    icons[(col, row)] = Image.fromarray(cell[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(np.uint8), 'RGBA')

for (col, row), name in ICONS.items():
    icon = icons[(col, row)]
    # El mismo lienzo para el normal y el tachado de cada fila: la raya hace más grande al
    # tachado y, escalado por separado, su dibujo se vería más chico al marcarlo
    side = int(max(max(icons[(c, row)].size) for c in (0, 1)) * 1.06)
    square = Image.new('RGBA', (side, side))
    square.paste(icon, ((side - icon.width) // 2, (side - icon.height) // 2))
    square.resize((SIZE, SIZE), Image.LANCZOS).save(f'{TARGET}/{name}.webp', lossless=False, quality=90)
    print(name)
