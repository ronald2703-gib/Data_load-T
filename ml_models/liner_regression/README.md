# Estimador de precio de vivienda por m²

- **backend/** · API FastAPI + scikit-learn (modelo de regresión lineal).
- **django_frontend/** · Frontend en Django. El servidor Django llama a la API y entrega la página.

```
liner_regression/
├── backend/           main.py, train.py, model/linear_model.joblib, Dockerfile
├── django_frontend/   manage.py, config/, estimador/ (vistas, plantilla, estáticos), Dockerfile
└── docker-compose.yml
```

## Correr en local

**Backend** (terminal 1)
```bash
cd backend
python -m venv .venv
.venv\Scripts\activate           # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Frontend Django** (terminal 2)
```powershell
cd django_frontend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
$env:DEBUG="1"                   # Linux/Mac: export DEBUG=1
$env:API_URL="http://localhost:8000"
python manage.py runserver 8080
```
Abre http://localhost:8080

Pruebas del frontend: `python manage.py test` (con `DEBUG=1`).

O todo con Docker: `docker compose up --build` y abre http://localhost:8080

## Variables del frontend Django

| Variable | Para qué sirve |
|---|---|
| `API_URL` | URL pública del backend, con `https://` y sin `/` al final |
| `SECRET_KEY` | Clave secreta de Django (obligatoria si `DEBUG` no es `1`) |
| `DEBUG` | `1` solo en desarrollo |
| `ALLOWED_HOSTS` | Hosts permitidos, separados por coma (en Railway se agrega solo el dominio público) |
| `CSRF_TRUSTED_ORIGINS` | Opcional; en Railway se agrega solo |

## Desplegar en Railway

Dos servicios con el mismo repo:

1. **Backend**: Root Directory `/ml_models/liner_regression/backend`, dominio con puerto 8000.
2. **Frontend Django**: Root Directory `/ml_models/liner_regression/django_frontend`.
   Variables: `SECRET_KEY` (texto largo aleatorio), `API_URL` (URL del backend) y `PORT=8000`.
   Dominio con puerto 8000.

Ya no se necesita `ALLOWED_ORIGINS` en el backend, porque quien llama a la API es el servidor Django.
