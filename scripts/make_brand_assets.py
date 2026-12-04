#!/usr/bin/env python3
"""Genera los assets de marca de SEA Hub en brand/ y web/element/.

Uso:
    python3 scripts/make_brand_assets.py

Necesita `rsvg-convert` (librsvg) para rasterizar. Si no está, avisa y deja
solo los SVG. Los PNG de los avatares son los que sube scripts/branding.py.

Todo el sistema visual sale de tres piezas:
  - el logo auténtico de SEA (cuadrado rojo #FF462E con la palabra SEA),
  - tinta #161D26 + papel #FFFFFF + retícula #DEDEE3,
  - tipografía monoespaciada (Fira Mono) para titulares y monogramas.

No reinterpreta el logo: `sea-logo.svg` es el SVG original extraído de la web
de SEA, byte a byte (solo se le añade una declaración XML al guardarlo).
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BRAND = ROOT / "brand"
ELEMENT = ROOT / "web" / "element"

RED = "#FF462E"
INK = "#161D26"
PAPER = "#FFFFFF"
GRID = "#DEDEE3"
AWS_ORANGE = "#FF9900"
AWS_BLUE = "#42B4FF"
MONO = "Fira Mono, DejaVu Sans Mono, monospace"

# Path original del logo SEA (viewBox 64x64), copiado del favicon de seabuilds.com.
SEA_PATH = (
    "M22.42 35.76Q22.42 38.36 20.49 39.74Q18.56 41.11 14.83 41.11Q11.42 41.11 "
    "9.49 39.91Q7.55 38.7 7 36.25L10.58 35.66Q10.95 37.07 12 37.7Q13.06 38.33 "
    "14.93 38.33Q18.81 38.33 18.81 35.97Q18.81 35.22 18.37 34.73Q17.92 34.24 "
    "17.11 33.91Q16.3 33.58 14 33.12Q12.02 32.65 11.24 32.37Q10.46 32.09 "
    "9.83 31.7Q9.2 31.32 8.76 30.78Q8.32 30.24 8.07 29.51Q7.83 28.78 7.83 "
    "27.84Q7.83 25.44 9.63 24.16Q11.44 22.89 14.88 22.89Q18.17 22.89 19.83 "
    "23.92Q21.48 24.95 21.96 27.32L18.36 27.81Q18.09 26.67 17.24 26.09Q16.39 "
    "25.51 14.81 25.51Q11.44 25.51 11.44 27.63Q11.44 28.32 11.8 28.76Q12.15 "
    "29.2 12.86 29.51Q13.56 29.81 15.71 30.28Q18.26 30.82 19.36 31.28Q20.46 "
    "31.74 21.1 32.35Q21.74 32.96 22.08 33.8Q22.42 34.65 22.42 35.76ZM24.4 "
    "40.86V23.15H38.32V26.02H28.1V30.47H37.56V33.33H28.1V38H38.84V40.86ZM53.33 "
    "40.86 51.76 36.34H45.01L43.44 40.86H39.73L46.19 23.15H50.56L57 40.86ZM48.38 "
    "25.88 48.3 26.16Q48.18 26.61 48 27.19Q47.82 27.76 45.84 33.55H50.93L49.18 "
    "28.46L48.64 26.75Z"
)

# clave -> (nombre visible, monograma, color)
CLUBS = {
    "emp": ("Emprendimiento", "EMP", AWS_ORANGE),
    "fin": ("Finanzas", "FIN", "#FFC53D"),
    "mkt": ("Marketing", "MKT", "#FF6B9A"),
    "tec": ("Tecnología", "TEC", AWS_BLUE),
    "sos": ("Sostenibilidad", "SOS", "#3DDC97"),
    "der": ("Derecho", "DER", "#A78BFA"),
}

HEAD = '<svg xmlns="http://www.w3.org/2000/svg"'


def icon_svg() -> str:
    """Logo cuadrado auténtico, en un lienzo de 512 px."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" aria-label="SEA">
  <title>SEA</title>
  <rect width="512" height="512" rx="64" fill="{RED}"/>
  <path fill="{PAPER}" d="{SEA_PATH}" transform="scale(8)"/>
</svg>
"""


def horizontal_svg(color: str | None = None) -> str:
    """Lockup horizontal: mark + SEA HUB. color=None -> tinta + rojo."""
    word_sea = color or INK
    word_hub = color or RED
    mark_fill = color or RED
    if color:
        # Versión monocroma: cuadro macizo con las letras recortadas a transparente.
        mark = f"""  <mask id="knockout">
    <rect x="0" y="24" width="112" height="112" rx="14" fill="#fff"/>
    <path fill="#000" d="{SEA_PATH}" transform="translate(0,24) scale(1.75)"/>
  </mask>
  <rect x="0" y="24" width="112" height="112" rx="14" fill="{mark_fill}" mask="url(#knockout)"/>"""
    else:
        mark = f"""  <rect x="0" y="24" width="112" height="112" rx="14" fill="{RED}"/>
  <path fill="{PAPER}" d="{SEA_PATH}" transform="translate(0,24) scale(1.75)"/>"""
    return f"""{HEAD} viewBox="0 0 440 160" width="440" height="160" role="img" aria-label="SEA Hub">
  <title>SEA Hub</title>
{mark}
  <text x="140" y="96" font-family="{MONO}" font-size="62" font-weight="700" letter-spacing="1" fill="{word_sea}">SEA</text>
  <text x="272" y="96" font-family="{MONO}" font-size="62" font-weight="700" letter-spacing="1" fill="{word_hub}">HUB</text>
</svg>
"""


def club_avatar_svg(label: str, mono: str, color: str) -> str:
    """Avatar de club: tinta + retícula + monograma en el color del club."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" aria-label="{label}">
  <title>{label} · SEA Hub</title>
  <defs>
    <clipPath id="tile"><rect width="512" height="512" rx="96"/></clipPath>
    <pattern id="grid" width="64" height="64" patternUnits="userSpaceOnUse">
      <path d="M64 0H0V64" fill="none" stroke="#FFFFFF" stroke-opacity="0.05" stroke-width="1"/>
    </pattern>
  </defs>
  <g clip-path="url(#tile)">
    <rect width="512" height="512" fill="{INK}"/>
    <rect width="512" height="512" fill="url(#grid)"/>
    <text x="256" y="288" text-anchor="middle" font-family="{MONO}" font-size="220"
          font-weight="700" letter-spacing="6" fill="{color}">{mono}</text>
    <text x="256" y="344" text-anchor="middle" font-family="{MONO}" font-size="24"
          letter-spacing="4" fill="{GRID}" fill-opacity="0.55">{label.upper()}</text>
    <rect x="208" y="392" width="96" height="6" rx="3" fill="{color}"/>
  </g>
</svg>
"""


def announcements_svg() -> str:
    """Avatar de Anuncios SEA: el logo auténtico en blanco sobre rojo."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" aria-label="Anuncios SEA">
  <title>Anuncios SEA</title>
  <defs>
    <clipPath id="tile"><rect width="512" height="512" rx="96"/></clipPath>
    <pattern id="grid" width="64" height="64" patternUnits="userSpaceOnUse">
      <path d="M64 0H0V64" fill="none" stroke="#FFFFFF" stroke-opacity="0.10" stroke-width="1"/>
    </pattern>
  </defs>
  <g clip-path="url(#tile)">
    <rect width="512" height="512" fill="{RED}"/>
    <rect width="512" height="512" fill="url(#grid)"/>
    <path fill="{PAPER}" d="{SEA_PATH}" transform="translate(45,28) scale(6.6)"/>
    <text x="256" y="382" text-anchor="middle" font-family="{MONO}" font-size="42"
          font-weight="700" letter-spacing="6" fill="{PAPER}">ANUNCIOS</text>
  </g>
</svg>
"""


def bot_avatar_svg() -> str:
    """Avatar del bot @hub: logo sobre tinta, con la etiqueta HUB."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" aria-label="SEA Hub bot">
  <title>Bot SEA Hub</title>
  <defs>
    <clipPath id="tile"><rect width="512" height="512" rx="96"/></clipPath>
    <pattern id="grid" width="64" height="64" patternUnits="userSpaceOnUse">
      <path d="M64 0H0V64" fill="none" stroke="#FFFFFF" stroke-opacity="0.05" stroke-width="1"/>
    </pattern>
  </defs>
  <g clip-path="url(#tile)">
    <rect width="512" height="512" fill="{INK}"/>
    <rect width="512" height="512" fill="url(#grid)"/>
    <rect x="106" y="72" width="300" height="300" rx="36" fill="{RED}"/>
    <path fill="{PAPER}" d="{SEA_PATH}" transform="translate(96,61.4) scale(5)"/>
    <text x="256" y="438" text-anchor="middle" font-family="{MONO}" font-size="72"
          font-weight="700" letter-spacing="10" fill="{PAPER}">HUB</text>
  </g>
</svg>
"""


def admin_avatar_svg() -> str:
    """Avatar de @admin: tinta y ADMIN, sin marca de club."""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" width="512" height="512" role="img" aria-label="Admin SEA">
  <title>Admin SEA Hub</title>
  <defs>
    <clipPath id="tile"><rect width="512" height="512" rx="96"/></clipPath>
    <pattern id="grid" width="64" height="64" patternUnits="userSpaceOnUse">
      <path d="M64 0H0V64" fill="none" stroke="#FFFFFF" stroke-opacity="0.05" stroke-width="1"/>
    </pattern>
  </defs>
  <g clip-path="url(#tile)">
    <rect width="512" height="512" fill="{INK}"/>
    <rect width="512" height="512" fill="url(#grid)"/>
    <text x="256" y="292" text-anchor="middle" font-family="{MONO}" font-size="106"
          font-weight="700" letter-spacing="2" fill="{PAPER}">ADMIN</text>
    <rect x="208" y="352" width="96" height="6" rx="3" fill="{RED}"/>
    <text x="256" y="404" text-anchor="middle" font-family="{MONO}" font-size="24"
          letter-spacing="4" fill="{GRID}" fill-opacity="0.55">SEA HUB</text>
  </g>
</svg>
"""


def auth_background_svg() -> str:
    """Fondo de la pantalla de login: papel, retícula y dos placas de marca."""
    return f"""{HEAD} viewBox="0 0 1920 1080" width="1920" height="1080" role="img" aria-label="SEA Hub">
  <title>SEA Hub — fondo</title>
  <defs>
    <pattern id="grid" width="64" height="64" patternUnits="userSpaceOnUse">
      <path d="M64 0H0V64" fill="none" stroke="{GRID}" stroke-opacity="0.55" stroke-width="1"/>
    </pattern>
  </defs>
  <rect width="1920" height="1080" fill="{PAPER}"/>
  <rect width="1920" height="1080" fill="url(#grid)"/>
  <g transform="rotate(-10 1710 230)">
    <rect x="1320" y="-160" width="780" height="780" rx="96" fill="{RED}"/>
    <path fill="{PAPER}" d="{SEA_PATH}" transform="translate(1320,-161.6) scale(12.1875)"/>
  </g>
  <rect x="-180" y="780" width="420" height="420" rx="52" fill="{INK}"/>
  <path fill="{PAPER}" d="{SEA_PATH}" transform="translate(-180,779.2) scale(6.5625)"/>
</svg>
"""


def og_svg() -> str:
    """Tarjeta Open Graph 1200x630 con el lockup horizontal."""
    return f"""{HEAD} viewBox="0 0 1200 630" width="1200" height="630" role="img" aria-label="SEA Hub">
  <title>SEA Hub</title>
  <defs>
    <pattern id="grid" width="64" height="64" patternUnits="userSpaceOnUse">
      <path d="M64 0H0V64" fill="none" stroke="{GRID}" stroke-opacity="0.5" stroke-width="1"/>
    </pattern>
  </defs>
  <rect width="1200" height="630" fill="{PAPER}"/>
  <rect width="1200" height="630" fill="url(#grid)"/>
  <rect width="1200" height="12" fill="{RED}"/>
  <g transform="translate(270,190) scale(1.5)">
    <rect x="0" y="24" width="112" height="112" rx="14" fill="{RED}"/>
    <path fill="{PAPER}" d="{SEA_PATH}" transform="translate(0,24) scale(1.75)"/>
    <text x="140" y="96" font-family="{MONO}" font-size="62" font-weight="700" letter-spacing="1" fill="{INK}">SEA</text>
    <text x="272" y="96" font-family="{MONO}" font-size="62" font-weight="700" letter-spacing="1" fill="{RED}">HUB</text>
  </g>
  <text x="600" y="470" text-anchor="middle" font-family="{MONO}" font-size="24" letter-spacing="4" fill="{INK}" fill-opacity="0.6">HACKATHON · AWS × SEA · UC3M</text>
</svg>
"""


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def rasterize(svg: Path, png: Path, size: int) -> bool:
    rsvg = shutil.which("rsvg-convert")
    if not rsvg:
        return False
    png.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([rsvg, "-w", str(size), "-h", str(size), "-o", str(png), str(svg)], check=True)
    return True


def rasterize_box(svg: Path, png: Path, width: int, height: int) -> bool:
    rsvg = shutil.which("rsvg-convert")
    if not rsvg:
        return False
    subprocess.run([rsvg, "-w", str(width), "-h", str(height), "-o", str(png), str(svg)], check=True)
    return True


def main() -> int:
    BRAND.mkdir(parents=True, exist_ok=True)
    (BRAND / "png").mkdir(exist_ok=True)
    (BRAND / "rooms").mkdir(exist_ok=True)
    (BRAND / "users").mkdir(exist_ok=True)

    # 1. Logo original. El de /tmp es la fuente; si no está, usamos el incrustado.
    original = Path("/tmp/reto.html")
    logo = ""
    if original.exists():
        import re
        import urllib.parse

        html = original.read_text(encoding="utf-8", errors="replace")
        m = re.search(r'<link[^>]*rel="icon"[^>]*href="data:image/svg\+xml,([^"]+)"', html)
        if m:
            logo = urllib.parse.unquote(m.group(1))
    if not logo:
        logo = f"""<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='8' fill='{RED}'/><path fill='{PAPER}' d='{SEA_PATH}'/></svg>"""
    write(BRAND / "sea-logo.svg", '<?xml version="1.0" encoding="UTF-8"?>\n' + logo.strip() + "\n")

    # 2. Variantes SVG.
    write(BRAND / "sea-mark.svg", icon_svg())
    write(BRAND / "sea-logo-horizontal.svg", horizontal_svg())
    write(BRAND / "sea-logo-white.svg", horizontal_svg("#FFFFFF"))
    write(BRAND / "sea-logo-black.svg", horizontal_svg(INK))

    # 3. Avatares SVG.
    avatars: dict[str, str] = {}
    for key, (label, mono, color) in CLUBS.items():
        svg = club_avatar_svg(label, mono, color)
        avatars[f"rooms/{key}"] = svg
        write(BRAND / "rooms" / f"{key}.svg", svg)
    write(BRAND / "rooms" / "anuncios.svg", announcements_svg())
    write(BRAND / "users" / "hub.svg", bot_avatar_svg())
    write(BRAND / "users" / "admin.svg", admin_avatar_svg())

    # 4. PNGs.
    have_rsvg = shutil.which("rsvg-convert") is not None
    if have_rsvg:
        # Icono/favicon en todos los tamaños que usa Element + PWA.
        for px in (24, 32, 64, 120, 144, 152, 180, 192, 512, 1024):
            rasterize(BRAND / "sea-mark.svg", BRAND / "png" / f"sea-icon-{px}.png", px)
        rasterize_box(BRAND / "sea-logo-horizontal.svg", BRAND / "png" / "sea-logo-horizontal.png", 880, 320)
        rasterize_box(BRAND / "sea-logo-white.svg", BRAND / "png" / "sea-logo-white.png", 880, 320)
        rasterize_box(BRAND / "sea-logo-black.svg", BRAND / "png" / "sea-logo-black.png", 880, 320)
        for key in CLUBS:
            rasterize(BRAND / "rooms" / f"{key}.svg", BRAND / "rooms" / f"{key}.png", 512)
            rasterize(BRAND / "rooms" / f"{key}.svg", BRAND / "users" / f"{key}.png", 512)
        rasterize(BRAND / "rooms" / "anuncios.svg", BRAND / "rooms" / "anuncios.png", 512)
        rasterize(BRAND / "users" / "hub.svg", BRAND / "users" / "hub.png", 512)
        rasterize(BRAND / "users" / "admin.svg", BRAND / "users" / "admin.png", 512)

        # favicon.ico multi-tamaño con Pillow, si está.
        try:
            from PIL import Image  # type: ignore

            src = Image.open(BRAND / "png" / "sea-icon-1024.png").convert("RGBA")
            src.save(
                BRAND / "favicon.ico",
                format="ICO",
                sizes=[(16, 16), (32, 32), (48, 48), (64, 64)],
            )
        except Exception as exc:  # pragma: no cover - dependencia opcional
            print(f"  ! favicon.ico no generado: {exc}", file=sys.stderr)

        # 5. Copias limpias para Element (servidas desde /seahub/).
        ELEMENT.mkdir(parents=True, exist_ok=True)
        for px in (24, 32, 64, 120, 144, 152, 180, 192, 512, 1024):
            shutil.copyfile(BRAND / "png" / f"sea-icon-{px}.png", ELEMENT / f"icon-{px}.png")
        shutil.copyfile(BRAND / "favicon.ico", ELEMENT / "favicon.ico")
        shutil.copyfile(BRAND / "sea-logo-horizontal.svg", ELEMENT / "logo-horizontal.svg")
        shutil.copyfile(BRAND / "sea-logo-white.svg", ELEMENT / "logo-horizontal-white.svg")
        shutil.copyfile(BRAND / "sea-mark.svg", ELEMENT / "mark.svg")
        write(ELEMENT / "auth-bg.svg", auth_background_svg())
        write(ELEMENT / "og.svg", og_svg())
        rasterize_box(ELEMENT / "auth-bg.svg", ELEMENT / "auth-bg.png", 1920, 1080)
        rasterize_box(ELEMENT / "og.svg", ELEMENT / "og.png", 1200, 630)
        try:
            from PIL import Image  # type: ignore

            Image.open(ELEMENT / "auth-bg.png").convert("RGB").save(
                ELEMENT / "auth-bg.jpg", format="JPEG", quality=90, optimize=True
            )
        except Exception as exc:  # pragma: no cover
            print(f"  ! auth-bg.jpg no generado: {exc}", file=sys.stderr)
    else:
        print("  ! rsvg-convert no está instalado: solo se han generado los SVG", file=sys.stderr)

    print(f"→ brand/ actualizado ({'SVG + PNG' if have_rsvg else 'solo SVG'})")
    for path in sorted(BRAND.rglob("*")):
        if path.is_file():
            print(f"  {path.relative_to(ROOT)}  {path.stat().st_size} B")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
