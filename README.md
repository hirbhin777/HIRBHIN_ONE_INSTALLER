# HIRBHIN ONE PHASED INSTALLER v1

Instalador por fases/capas para HIRBHIN ONE, con:

- Interfaz visual tipo instalador de programa.
- Barra de progreso general.
- Porcentaje de avance.
- Etapas visibles.
- Log de instalación.
- Decisiones importantes con autorización.
- Runtime aislado en Docker.
- Panel local HIRBHIN ONE.
- Modo CLI alternativo.

## Instalación visual recomendada

```bash
cd ~/Descargas
unzip HIRBHIN_ONE_PHASED_INSTALLER_v1.zip -d ~/Workspace/HIRBHIN_ONE_INSTALLER
cd ~/Workspace/HIRBHIN_ONE_INSTALLER
python3 install_gui.py
```

## Instalación por terminal

```bash
bash install_cli.sh
```

## Panel después de instalar

```text
http://localhost:8010
```

## Decisiones importantes que pedirá autorizar

- Instalar Docker si no existe.
- Levantar servicios opcionales.
- Activar IA local.
- Activar n8n.
- Sobrescribir carpetas existentes.
- Reconstruir foundation.
