#!/usr/bin/env python3
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNTIME = ROOT / "runtime"

phases = [
    ("Preparar carpetas", 10),
    ("Verificar Docker", 20),
    ("Verificar Docker Compose", 35),
    ("Construir runtime", 55),
    ("Iniciar servicios core", 75),
    ("Diagnóstico", 90),
    ("Finalizar", 100),
]

def run(cmd, cwd=None):
    print("$", " ".join(cmd))
    subprocess.check_call(cmd, cwd=cwd or ROOT)

def main():
    print("HIRBHIN ONE — Instalador CLI por fases")
    for name, pct in phases:
        print(f"[{pct}%] {name}")
        if name == "Preparar carpetas":
            for d in ["memory","projects","backups","logs","exports","knowledge","generated"]:
                (RUNTIME / "data" / d).mkdir(parents=True, exist_ok=True)
        elif name == "Verificar Docker":
            run(["docker", "--version"])
        elif name == "Verificar Docker Compose":
            run(["docker", "compose", "version"])
        elif name == "Construir runtime":
            run(["docker", "compose", "build"], cwd=RUNTIME)
        elif name == "Iniciar servicios core":
            run(["docker", "compose", "up", "-d"], cwd=RUNTIME)
        elif name == "Diagnóstico":
            run(["docker", "compose", "ps"], cwd=RUNTIME)
    print("100% Instalación completada.")
    print("Panel: http://localhost:8010")

if __name__ == "__main__":
    main()
