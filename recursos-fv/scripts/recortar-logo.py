"""Prepara el logo, el ícono de la pestaña y la imagen para compartir el enlace.

El logo (2026-12-01, con los dados corregidos: el de la derecha ya no muestra un 2 en sus
tres caras) viene con transparencia, pero opaco al 99 % (alfa 253): se redondea a opaco para
que no se vea lavado sobre el fondo del menú, y se descartan los restos casi invisibles que
estiran el recorte. El logo anterior quedó en recursos-fv/papelera/logo-viejo/.

Se corre desde la raíz del proyecto:  python recursos-fv/scripts/recortar-logo.py
"""
from PIL import Image
import numpy as np

SOURCE = 'recursos-fv/graficos/Gran_Quispe_logo.png'
TARGET = 'src/assets/images/shared/logo.webp'
WIDTH = 1100

art = np.asarray(Image.open(SOURCE).convert('RGBA')).copy()
alpha = art[..., 3]
alpha[alpha >= 240] = 255
alpha[alpha < 12] = 0
logo = Image.fromarray(art, 'RGBA')
logo = logo.crop(logo.getchannel('A').getbbox())
logo = logo.resize((WIDTH, round(logo.height * WIDTH / logo.width)), Image.LANCZOS)
logo.save(TARGET, 'WEBP', quality=90)
print(TARGET, logo.size)

# Ícono: solo el cubilete con los dados (la parte de arriba del logo), cuadrado.
# icono.png con transparencia para la pestaña; icono-apple.png sobre fondo oscuro para la
# pantalla de inicio del iPhone, que no admite transparencia.
# Los dados bajan hasta la altura de "GRAN": se corta debajo de ellos y se borra lo que asoma
# del título a su izquierda (fracciones medidas sobre este logo)
top = logo.crop((0, 0, logo.width, round(logo.height * 0.554)))
top.paste((0, 0, 0, 0), (0, round(logo.height * 0.504), round(logo.width * 0.75), top.height))
top = top.crop(top.getchannel('A').getbbox())
side = round(max(top.size) * 1.06)
square = Image.new('RGBA', (side, side), (0, 0, 0, 0))
square.alpha_composite(top, ((side - top.width) // 2, (side - top.height) // 2))
square.resize((512, 512), Image.LANCZOS).save('src/assets/images/shared/icono.png', optimize=True)
apple = Image.new('RGBA', (180, 180), (0x12, 0x0d, 0x0a, 255))
apple.alpha_composite(square.resize((160, 160), Image.LANCZOS), (10, 10))
apple.convert('RGB').save('src/assets/images/shared/icono-apple.png', optimize=True)
print('iconos listos')

# Imagen para compartir el enlace (WhatsApp, redes): el banner con el logo en su tercio
# izquierdo, el más oscuro, como en "Acerca del juego". 1200x630 en JPEG, que leen todos.
banner = Image.open('recursos-fv/graficos/escenarios/banner - Dados andina bajo luz de cantina.png').convert('RGB')
scale = max(1200 / banner.width, 630 / banner.height)
banner = banner.resize((round(banner.width * scale), round(banner.height * scale)), Image.LANCZOS)
left, top = (banner.width - 1200) // 2, (banner.height - 630) // 2
share = banner.crop((left, top, left + 1200, top + 630)).convert('RGBA')
mark = logo.resize((390, round(logo.height * 390 / logo.width)), Image.LANCZOS)
share.alpha_composite(mark, (48, (630 - mark.height) // 2))
share.convert('RGB').save('public/compartir.jpg', quality=85, optimize=True)
print('public/compartir.jpg', share.size)
