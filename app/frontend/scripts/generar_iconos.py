"""Genera los íconos de la PWA (HU20) en app/frontend/public/. Requiere Pillow.

    python app/frontend/scripts/generar_iconos.py
"""
from pathlib import Path

from PIL import Image, ImageDraw

VERDE = (47, 107, 58)
BLANCO = (255, 255, 255)
SALIDA = Path(__file__).resolve().parents[1] / "public"


def dibujar(tamano: int, margen_seguro: float) -> Image.Image:
    """Plato con una hoja. margen_seguro: fracción del borde libre (los íconos 'maskable' necesitan ~20 %)."""
    escala = 4  # se dibuja grande y se reduce para suavizar bordes
    t = tamano * escala
    img = Image.new("RGB", (t, t), VERDE)
    d = ImageDraw.Draw(img)
    m = t * margen_seguro
    ancho = t - 2 * m
    # Plato
    cx, cy = t / 2, m + ancho * 0.62
    r = ancho * 0.36
    d.ellipse([cx - r, cy - r * 0.42, cx + r, cy + r * 0.42], outline=BLANCO, width=int(ancho * 0.05))
    d.chord([cx - r * 0.78, cy - r * 0.9, cx + r * 0.78, cy + r * 0.62], 0, 180, fill=BLANCO)
    # Hoja
    hx, hy = cx + ancho * 0.05, m + ancho * 0.30
    hw, hh = ancho * 0.16, ancho * 0.28
    d.ellipse([hx - hw, hy - hh, hx + hw, hy + hh], fill=BLANCO)
    d.line([hx, hy - hh * 0.8, hx, hy + hh * 1.2], fill=VERDE, width=int(ancho * 0.025))
    return img.resize((tamano, tamano), Image.LANCZOS)


def main() -> None:
    SALIDA.mkdir(exist_ok=True)
    dibujar(192, 0.08).save(SALIDA / "icono-192.png")
    dibujar(512, 0.08).save(SALIDA / "icono-512.png")
    dibujar(512, 0.20).save(SALIDA / "icono-maskable-512.png")
    dibujar(180, 0.10).save(SALIDA / "apple-touch-icon.png")
    dibujar(48, 0.06).save(SALIDA / "favicon.png")
    print("Íconos generados en", SALIDA)


if __name__ == "__main__":
    main()
