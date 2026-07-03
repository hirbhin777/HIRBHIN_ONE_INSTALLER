# Manual del instalador por fases

## Ejecutar instalador visual

```bash
python3 install_gui.py
```

## Fases

1. Preparar carpetas.
2. Verificar Docker.
3. Autorizar instalación de Docker si falta.
4. Verificar Docker Compose.
5. Construir runtime.
6. Iniciar servicios core.
7. Ejecutar diagnóstico.
8. Crear acceso y documentación.
9. Finalizar.

## Acciones que requieren autorización

- Instalar Docker.
- Activar servicios opcionales.
- Reemplazar carpetas existentes.
- Reconstruir foundation.
