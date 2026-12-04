#!/usr/bin/env python3
"""Crea o cambia la contraseña de una cuenta del panel.

    python3 scripts/add_admin.py admin                 # pide la contraseña
    python3 scripts/add_admin.py admin --password xyz  # sin preguntar
    python3 scripts/add_admin.py admin --name "Admin SEA"
"""

from __future__ import annotations

import argparse
import getpass
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from hub import auth  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="Cuenta del panel de avisos")
    parser.add_argument("user")
    parser.add_argument("--password", help="si no se pasa, se pide por consola")
    parser.add_argument("--name", help="nombre visible (por defecto, el usuario)")
    args = parser.parse_args()

    password = args.password
    if not password:
        password = getpass.getpass("Contraseña: ")
        if getpass.getpass("Repítela: ") != password:
            raise SystemExit("Las contraseñas no coinciden.")
    if len(password) < 8:
        raise SystemExit("Usa al menos 8 caracteres.")

    auth.set_admin(args.user, password, args.name)
    print(f"✓ {args.user} creado en {auth.ADMINS}")


if __name__ == "__main__":
    main()
