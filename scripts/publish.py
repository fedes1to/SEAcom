#!/usr/bin/env python3
"""Publica un aviso en los rooms de los clubs desde la terminal.

Ejemplos:
    python3 scripts/publish.py "Fiesta de Navidad" "20 dic, 21:00, sala 3." --clubs all
    python3 scripts/publish.py "Urgente: cambio de aula" "Pasamos a 0.A.07." --clubs tec,emp --urgente
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from hub import core  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Publica un aviso en Matrix")
    parser.add_argument("titulo")
    parser.add_argument("cuerpo")
    parser.add_argument("--clubs", default="all", help="all o lista separada por comas: emp,fin")
    parser.add_argument("--urgente", action="store_true")
    args = parser.parse_args()

    clubs = [c.strip() for c in args.clubs.split(",") if c.strip()]
    aviso = core.publish(args.titulo, args.cuerpo, clubs, args.urgente)

    print(f"\n{aviso['titulo']}  ({aviso['ok']}/{aviso['total']} rooms)")
    for entrega in aviso["entregas"]:
        mark = "✓" if entrega["ok"] else "✗"
        print(f"  {mark} {entrega['name']:<20} {entrega.get('event_id') or entrega.get('error')}")
    if aviso["ok"] != aviso["total"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
