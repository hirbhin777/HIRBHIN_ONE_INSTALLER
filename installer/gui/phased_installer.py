#!/usr/bin/env python3
import os
import platform
import subprocess
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNTIME = ROOT / "runtime"

PHASES = [
    ("Preparar carpetas", 8),
    ("Verificar Docker", 18),
    ("Autorizar instalación de Docker si falta", 25),
    ("Verificar Docker Compose", 33),
    ("Construir runtime HIRBHIN ONE", 52),
    ("Iniciar servicios core", 68),
    ("Ejecutar diagnóstico", 82),
    ("Crear acceso y documentación", 92),
    ("Finalizar instalación", 100),
]

class Installer(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("HIRBHIN ONE — Instalador por fases")
        self.geometry("820x610")
        self.configure(bg="#0b1220")
        self.cancelled = False
        self.create_widgets()

    def create_widgets(self):
        tk.Label(self, text="HIRBHIN ONE", font=("Arial", 28, "bold"), fg="#eef6ff", bg="#0b1220").pack(pady=(18, 4))
        tk.Label(self, text="Instalador por fases / capas con autorización humana", font=("Arial", 12), fg="#93c5fd", bg="#0b1220").pack(pady=(0, 14))

        self.phase_label = tk.Label(self, text="Listo para iniciar", font=("Arial", 12, "bold"), fg="#eef6ff", bg="#0b1220")
        self.phase_label.pack(pady=4)

        self.progress = ttk.Progressbar(self, orient="horizontal", length=720, mode="determinate", maximum=100)
        self.progress.pack(pady=8)
        self.percent_label = tk.Label(self, text="0%", font=("Arial", 12), fg="#dbeafe", bg="#0b1220")
        self.percent_label.pack()

        self.logbox = tk.Text(self, height=21, bg="#020617", fg="#dbeafe", insertbackground="#dbeafe")
        self.logbox.pack(fill="both", expand=True, padx=20, pady=12)

        buttons = tk.Frame(self, bg="#0b1220")
        buttons.pack(fill="x", padx=20, pady=8)

        ttk.Button(buttons, text="Iniciar instalación", command=self.start_install).pack(side="left", padx=5)
        ttk.Button(buttons, text="Abrir panel", command=self.open_panel).pack(side="left", padx=5)
        ttk.Button(buttons, text="Cancelar", command=self.cancel).pack(side="left", padx=5)

    def log(self, text):
        self.logbox.insert("end", text + "\n")
        self.logbox.see("end")
        self.update_idletasks()

    def set_progress(self, phase, percent):
        self.phase_label.config(text=phase)
        self.progress["value"] = percent
        self.percent_label.config(text=f"{percent}%")
        self.update_idletasks()

    def run_cmd(self, cmd, cwd=None, allow_fail=False):
        self.log("$ " + " ".join(cmd))
        p = subprocess.run(cmd, cwd=cwd or ROOT, text=True, capture_output=True)
        if p.stdout:
            self.log(p.stdout.strip())
        if p.stderr:
            self.log(p.stderr.strip())
        if p.returncode != 0 and not allow_fail:
            raise RuntimeError(f"Comando falló: {' '.join(cmd)}")
        return p.returncode == 0

    def ask(self, title, msg):
        self.log(f"Autorización requerida: {title}")
        return messagebox.askyesno(title, msg)

    def start_install(self):
        threading.Thread(target=self.install, daemon=True).start()

    def install(self):
        try:
            for phase, percent in PHASES:
                if self.cancelled:
                    self.log("Instalación cancelada por el usuario.")
                    return
                self.set_progress(phase, percent)
                self.log(f"FASE {percent}%: {phase}")

                if phase == "Preparar carpetas":
                    for d in ["memory","projects","backups","logs","exports","knowledge","generated"]:
                        (RUNTIME / "data" / d).mkdir(parents=True, exist_ok=True)
                    time.sleep(0.4)

                elif phase == "Verificar Docker":
                    ok = self.run_cmd(["docker", "--version"], allow_fail=True)
                    if not ok:
                        self.log("Docker no encontrado.")
                    else:
                        self.log("Docker encontrado.")

                elif phase == "Autorizar instalación de Docker si falta":
                    ok = subprocess.run(["bash", "-lc", "command -v docker"], capture_output=True).returncode == 0 if platform.system() != "Windows" else subprocess.run(["where", "docker"], capture_output=True).returncode == 0
                    if not ok:
                        if not self.ask("Instalar Docker", "Docker no está instalado. ¿Autorizas intentar instalar Docker automáticamente?"):
                            raise RuntimeError("Instalación detenida: Docker es requerido.")
                        if platform.system() == "Linux":
                            self.run_cmd(["bash", "-lc", "sudo apt update && sudo apt install -y ca-certificates curl gnupg unzip && curl -fsSL https://get.docker.com | sh"])
                            self.run_cmd(["bash", "-lc", f"sudo usermod -aG docker {os.getenv('USER','')}"], allow_fail=True)
                        else:
                            raise RuntimeError("En Windows instala Docker Desktop manualmente y vuelve a ejecutar.")
                    else:
                        self.log("No fue necesario instalar Docker.")

                elif phase == "Verificar Docker Compose":
                    self.run_cmd(["docker", "compose", "version"])

                elif phase == "Construir runtime HIRBHIN ONE":
                    self.run_cmd(["docker", "compose", "build"], cwd=RUNTIME)

                elif phase == "Iniciar servicios core":
                    self.run_cmd(["docker", "compose", "up", "-d"], cwd=RUNTIME)

                elif phase == "Ejecutar diagnóstico":
                    time.sleep(2)
                    self.run_cmd(["docker", "compose", "ps"], cwd=RUNTIME, allow_fail=True)

                elif phase == "Crear acceso y documentación":
                    (ROOT / "ABRIR_PANEL.txt").write_text("Abre http://localhost:8010\n", encoding="utf-8")
                    self.log("Archivo ABRIR_PANEL.txt creado.")

                elif phase == "Finalizar instalación":
                    self.log("HIRBHIN ONE instalado.")
                    self.log("Panel: http://localhost:8010")
                    self.set_progress("Instalación completada", 100)
                    messagebox.showinfo("Instalación completada", "HIRBHIN ONE está listo.\n\nAbre: http://localhost:8010")

        except Exception as e:
            self.log(f"ERROR: {e}")
            messagebox.showerror("Error de instalación", str(e))

    def open_panel(self):
        if platform.system() == "Windows":
            os.system("start http://localhost:8010")
        elif platform.system() == "Darwin":
            os.system("open http://localhost:8010")
        else:
            os.system("xdg-open http://localhost:8010")

    def cancel(self):
        self.cancelled = True

def main():
    Installer().mainloop()

if __name__ == "__main__":
    main()
