# Aplicación IA - Preguntas y respuestas

Aplicación local que recibe una pregunta y un correo, genera una respuesta (pipeline de 5 nodos con `langgraph` y `langchain`), guarda la respuesta en PDF y la envía por correo.

Requisitos
- Python 3.10+
- `uv` para gestión de dependencias (se usa `pyproject.toml`)
- Variables de entorno para SMTP: `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_SENDER`

Instalación (usando `uv`)

1. Instale `uv` en su entorno (si no lo tiene ya). Dependiendo de su sistema, puede usar su gestor de paquetes. Ejemplo (si ya tiene `pip`):

```bash
pip install uv
```

2. Instale dependencias desde `pyproject.toml`:

```bash
uv install
```

Ejecución

```bash
export SMTP_HOST=smtp.example.com
export SMTP_PORT=587
export SMTP_USER=usuario
export SMTP_PASSWORD=secreto
export SMTP_SENDER=remitente@example.com
python main.py
```

Abra http://127.0.0.1:8000 en su navegador.

Notas
- La canalización ya está implementada en `app/main.py` y contiene 5 nodos: `validar`, `clasificar`, `contexto`, `responder`, `persistir_enviar`.
- Solo se usan las librerías `langchain`, `langgraph` y `langsmith` (esta última opcional para instrumentación si configura su API key).
- Para publicar en GitHub: inicialice el repositorio, agregue un `.gitignore` y haga `git push` al remoto.

Ejemplo rápido (Windows PowerShell):

```powershell
$env:SMTP_HOST = 'smtp.example.com'
$env:SMTP_PORT = '587'
$env:SMTP_USER = 'usuario'
$env:SMTP_PASSWORD = 'secreto'
$env:SMTP_SENDER = 'remitente@example.com'
python main.py
```
