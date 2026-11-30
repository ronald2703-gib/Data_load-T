# Detector facial en línea (imagen y cámara en vivo)

Detecta rostros con el código del profesor (OpenCV + `haarcascade_frontalface_default.xml`, los mismos pasos y
parámetros de `main.ipynb`) y lo expone como una web con dos modos:

- **Imagen**: sube, arrastra o pega una foto.
- **Cámara en vivo**: analiza el video de la webcam en tiempo real.

> Es **detección** de rostros (encuentra *dónde* hay caras). No identifica *de quién* es cada una.

```
computer_vision/
├── app.py                 API FastAPI: GET /api/health, POST /api/detect
├── detector.py            Lógica del profe (gris → detectMultiScale 1.1 / 5 / 40x40)
├── haarcascade_frontalface_default.xml
├── requirements.txt       Dependencias de producción (Vercel)
├── requirements-dev.txt   + uvicorn y httpx para correr y probar en local
├── public/                Frontend (HTML, CSS, JS) y foto de ejemplo
├── tests/                 Pruebas del detector y de la API
├── main.ipynb, foto.webp  Material original del profesor
└── .python-version        Python 3.12 para Vercel
```

## Correr en local
```powershell
cd computer_vision
python -m venv .venv
.venv\Scripts\activate            # Linux/Mac: source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app:app --reload --port 8000
```
Abre http://localhost:8000 (la cámara funciona en `localhost` sin HTTPS).
Documentación de la API: http://localhost:8000/docs

Pruebas: `python -m unittest discover -s tests -v`

## Desplegar en Vercel
1. Sube el repo a GitHub (esta carpeta puede ir dentro de un repo más grande).
2. En Vercel: **Add New → Project**, importa el repo.
3. En **Root Directory** elige la carpeta `computer_vision`.
4. Vercel detecta FastAPI por `app.py` y `requirements.txt`, y sirve `public/` desde su CDN. **Deploy**.

No necesita variables de entorno.

## Cómo funciona y límites a tener en cuenta
- El navegador reduce las fotos a 1280 px antes de enviarlas: Vercel limita cada petición a 4,5 MB.
- En vivo se envía un fotograma de 480 px por petición, uno tras otro. En Vercel la velocidad depende de la
  latencia de red; la primera petición tras un rato sin uso puede tardar más (arranque en frío).
- La cámara solo funciona con HTTPS (Vercel ya lo da) o en `localhost`.
- El control **Exigencia** es el parámetro `minNeighbors` del profe (por defecto 5): más alto, menos falsos positivos.
- Las imágenes se procesan en memoria y no se guardan.
