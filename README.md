<div align="center">
# 📒 Bitácora de Ciencia de Datos y Machine Learning
 
**Del dato crudo al despliegue: carga y limpieza de datos, modelos de ML, visión por computador y un chatbot.**
 
🐍 Python · 🐼 pandas · 🧠 scikit-learn · ⚡ FastAPI · 🎸 Django · 🎈 Streamlit · 👁️ OpenCV · 🐳 Docker · 🚂 Railway · ▲ Vercel · ✈️ Telegram
 
</div>
---
 
## 🚀 Proyectos de un vistazo
 
| # | Proyecto | Qué hace | Tecnologías | Demo |
|:-:|---|---|---|---|
| 📥 | [**Carga y preparación de datos**](#-1-carga-y-preparación-de-datos) | Lee Excel, CSV, APIs y web, y deja los datos listos para modelar | pandas, scikit-learn, imbalanced-learn | 📓 Notebooks |
| 🏠 | [**Estimador de precio por m²**](#-2-estimador-de-precio-de-vivienda-por-metro-cuadrado) | Calcula cuánto vale una vivienda según sus metros cuadrados | FastAPI, Django, scikit-learn, Docker | 🚂 [Railway](https://dataload-t-production-4ed0f3df.up.railway.app/) |
| 👤 | [**Detector facial en línea**](#-3-detector-facial-en-línea) | Detecta rostros en una foto o con la cámara en vivo | OpenCV, FastAPI, JavaScript | ▲ [Vercel](https://data-load-t.vercel.app) |
| 🩺 | [**Diagnóstico con Random Forest**](#-4-diagnóstico-clínico-con-random-forest) | Estima la enfermedad más probable a partir de 34 variables clínicas | scikit-learn, Streamlit, Plotly | 🎈 [Streamlit](https://dataload-t-a2zfgwbmevkunn5secjboc.streamlit.app/) |
| 🤖 | [**Chatbot para Telegram**](#-5-chatbot-para-telegram) | Responde mensajes en Telegram | pyTelegramBotAPI | 💬 [Abrir en Telegram](https://t.me/TU_BOT) |
 
---
 
## 📑 Contenido
 
1. [📥 Carga y preparación de datos](#-1-carga-y-preparación-de-datos)
2. [🏠 Estimador de precio de vivienda por metro cuadrado](#-2-estimador-de-precio-de-vivienda-por-metro-cuadrado)
3. [👤 Detector facial en línea](#-3-detector-facial-en-línea)
4. [🩺 Diagnóstico clínico con Random Forest](#-4-diagnóstico-clínico-con-random-forest)
5. [🤖 Chatbot para Telegram](#-5-chatbot-para-telegram)
6. [📡 Resumen de despliegues](#-resumen-de-despliegues)
7. [🧭 Cómo clonar y empezar](#-cómo-clonar-y-empezar)
8. [🎓 Lo que se practicó](#-lo-que-se-practicó)
9. [📌 Notas importantes](#-notas-importantes)
---
 
## 🗂️ Estructura del repositorio
 
```
Data_load-T/
├── 📥 data_load/                  Notebooks de carga y limpieza de datos
│   ├── 1.load_excel.ipynb
│   ├── 2.load_cvs.ipynb
│   ├── 3.load_api.ipynb
│   ├── 4.load_webscraping.ipynb
│   └── data/                      dataset_ventas.xlsx, copia.csv
├── 🧠 ml_models/
│   ├── liner_regression/          Regresión lineal: API + frontend Django (Railway)
│   └── random_forest/             Random Forest + app Streamlit
├── 👤 computer_vision/            Detector facial (Vercel)
└── 🤖 chatbot/                    Bot de Telegram
```
 
---
 
## 📥 1. Carga y preparación de datos
 
> 📂 Carpeta: [`data_load/`](data_load)
 
Cuatro notebooks que recorren las fuentes de datos más comunes y las técnicas de limpieza previas a un modelo.
 
| Notebook | Fuente | Qué contiene |
|---|---|---|
| 📗 `1.load_excel.ipynb` | Excel (`dataset_ventas.xlsx`) | Flujo completo de preparación de datos (ver abajo) |
| 📄 `2.load_cvs.ipynb` | CSV (`copia.csv`) | Carga con `latin1`, conversión de Excel a CSV y los mismos pasos de limpieza |
| 🌐 `3.load_api.ipynb` | API | Carga de datos desde una API |
| 🕸️ `4.load_webscraping.ipynb` | Web | Extracción de datos con web scraping |
 
**El flujo del notebook de Excel** 🧪
 
1. 🔍 Detectar **valores nulos** y **duplicados**.
2. 🩹 Tratar los nulos: eliminar filas, rellenar con `0` o con la **media** de la columna.
3. 🔤 Codificar variables categóricas con **LabelEncoder** y **One-Hot Encoding** (`ciudad`, `categoria`, `producto`).
4. 📏 **Normalización Min-Max** y **estandarización** de las variables numéricas.
5. ⚖️ Balancear la variable objetivo (`venta_alta`: ventas por encima del percentil 75) con **SMOTE**.
6. ✅ Mostrar el conjunto final, sin nulos y listo para entrenar un clasificador.
<details>
<summary>▶️ <b>Cómo ejecutarlos</b></summary>
```bash
pip install pandas openpyxl scikit-learn imbalanced-learn jupyter
cd data_load
jupyter notebook
```
 
Ejecuta los notebooks desde la carpeta `data_load` para que las rutas `data/...` funcionen.
</details>
---
 
## 🏠 2. Estimador de precio de vivienda por metro cuadrado
 
> 📂 Carpeta: [`ml_models/liner_regression/`](ml_models/liner_regression)
> 🚂 Demo: **https://dataload-t-production-4ed0f3df.up.railway.app/**
 
Escribes los metros cuadrados y la app te devuelve el valor estimado en pesos colombianos (`$ 1.572.055.556 COP`), calculando mientras escribes.
 
**✨ Qué incluye**
 
- 🧮 **Modelo de regresión lineal** entrenado con scikit-learn (≈ $32,7 millones por cada m² adicional).
- ⚡ **Backend en FastAPI** con validación, `/predict`, `/health` y documentación interactiva en `/docs`.
- 🎨 **Frontend en Django** con diseño oscuro y botones rápidos de 20, 40, 70, 100, 150 y 250 m². Django llama a la API desde el servidor.
- 🧪 **Pruebas automáticas** del frontend (`python manage.py test`).
- 🐳 **Docker** para cada servicio y `docker-compose` para levantar todo junto.
**🏗️ Arquitectura**
 
```
Navegador ──▶ Django (frontend) ──▶ FastAPI (backend + modelo .joblib)
```
 
<details>
<summary>▶️ <b>Correr en local</b></summary>
**Backend** (terminal 1)
```bash
cd ml_models/liner_regression/backend
python -m venv .venv
.venv\Scripts\activate           # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```
 
**Frontend Django** (terminal 2)
```powershell
cd ml_models/liner_regression/django_frontend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
$env:DEBUG="1"                   # Linux/Mac: export DEBUG=1
$env:API_URL="http://localhost:8000"
python manage.py runserver 8080
```
Abre http://localhost:8080 — o todo junto con `docker compose up --build`.
</details>
<details>
<summary>🚂 <b>Despliegue en Railway</b></summary>
Dos servicios con el mismo repositorio:
 
| Servicio | Root Directory | Variables |
|---|---|---|
| ⚡ Backend | `/ml_models/liner_regression/backend` | `PORT=8000` |
| 🎨 Frontend Django | `/ml_models/liner_regression/django_frontend` | `SECRET_KEY`, `PORT=8000`, `API_URL` (URL del backend) |
 
Los dos dominios se generan con puerto **8000**.
</details>
> 💡 **Dato curioso:** el modelo se entrenó con superficies de 70 a 150 m². Para áreas muy pequeñas (menos de ~57 m²) la recta da valores negativos, y la app lo avisa en pantalla.
 
---
 
## 👤 3. Detector facial en línea
 
> 📂 Carpeta: [`computer_vision/`](computer_vision)
> ▲ Demo: **https://data-load-t.vercel.app**
 
Detecta rostros con el código del profesor (**OpenCV + Haar Cascade**) en dos modos.
 
**✨ Funciones**
 
- 🖼️ **Modo imagen:** sube, arrastra o pega (`Ctrl + V`) una foto. Marca y numera cada rostro.
- 🎥 **Modo cámara en vivo:** analiza el video de la webcam en tiempo real.
- 🎚️ **Control de exigencia:** ajusta `minNeighbors` para reducir falsos positivos.
- 💾 **Descarga** de la imagen con los rostros marcados.
- 🔒 Las imágenes se procesan en memoria y **no se guardan**.
**⚙️ Cómo funciona**
 
1. El navegador reduce la imagen y la envía a `POST /api/detect`.
2. La API convierte a escala de grises y aplica `detectMultiScale(1.1, 5, (40, 40))`.
3. Devuelve las coordenadas y el navegador dibuja los marcos.
<details>
<summary>▶️ <b>Correr en local</b></summary>
```powershell
cd computer_vision
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
uvicorn app:app --reload --port 8000
```
Abre http://localhost:8000 (la cámara funciona en `localhost`).
Pruebas: `python -m unittest discover -s tests -v`
</details>
<details>
<summary>▲ <b>Despliegue en Vercel</b></summary>
1. En Vercel: **Add New → Project** e importa el repositorio.
2. **Root Directory:** `computer_vision`.
3. Vercel detecta FastAPI por `app.py` y sirve `public/` desde su CDN. No necesita variables.
</details>
> 🔎 **Ojo:** esto es **detección** (encuentra *dónde* hay caras), no reconocimiento de *quién* es cada una.
> 🧩 Se usa **OpenCV 4.x**, porque en la versión 5 el `CascadeClassifier` solo viene en el paquete *contrib*.
 
---
 
## 🩺 4. Diagnóstico clínico con Random Forest
 
> 📂 Carpeta: [`ml_models/random_forest/`](ml_models/random_forest)
> 🎈 Demo: **https://dataload-t-a2zfgwbmevkunn5secjboc.streamlit.app/**
 
App en **Streamlit** que, con 34 variables clínicas (signos vitales, factores de riesgo y síntomas), estima cuál de cinco enfermedades es más probable.
 
| Clase | Enfermedad |
|:-:|---|
| 💔 | Infarto agudo |
| 🫁 | Neumonía |
| 🤧 | Gripe estacional |
| 🧠 | Trastorno de ansiedad |
| 🤢 | Gastroenteritis |
 
**✨ Qué muestra:** la enfermedad más probable con su **urgencia** y **confianza**, un **gráfico de barras** con las probabilidades y una **recomendación** orientativa.
 
**🧪 Cómo se construyó**
 
| Paso | Script | Qué hace |
|:-:|---|---|
| 1️⃣ | `1.Crear_dataset.py` | Genera 5000 pacientes sintéticos (34 variables + diagnóstico) |
| 2️⃣ | `2.Entrenar_modelo.py` | Entrena `RandomForestClassifier` (200 árboles, 70/30) y guarda el `.pkl` |
| 3️⃣ | `3.Predecir_enfermedad.py` | App de Streamlit |
 
📊 **Resultado:** 100 % de exactitud en 1500 datos de prueba. Las variables más importantes: saturación de oxígeno (≈13 %), dolor opresivo (≈10 %), diarrea (8 %) y tos (≈7 %).
 
<details>
<summary>▶️ <b>Correr en local</b></summary>
Desde la **carpeta raíz del repositorio**:
 
```powershell
pip install -r ml_models/random_forest/requirements.txt
python ml_models/random_forest/1.Crear_dataset.py      # opcional
python ml_models/random_forest/2.Entrenar_modelo.py    # opcional
streamlit run ml_models/random_forest/3.Predecir_enfermedad.py
```
Se abre en http://localhost:8501.
</details>
> ⚠️ **Proyecto académico:** los datos son **sintéticos** y el resultado **no es un diagnóstico médico**. El 100 % se debe a que los datos se generan con reglas fijas, no a que el modelo sea perfecto en la vida real.
 
---
 
## 🤖 5. Chatbot para Telegram
 
> 📂 Carpeta: [`chatbot/`](chatbot)
> 💬 Bot: **https://t.me/TU_BOT**
 
Chatbot básico en Python con la librería **pyTelegramBotAPI**.
 
**💬 Comandos**
 
| Comando | Qué hace |
|---|---|
| `/start` | Mensaje de bienvenida |
| `/help` | Mismo mensaje de bienvenida |
| _cualquier texto_ | El bot responde repitiendo lo que escribiste |
 
<details>
<summary>▶️ <b>Crear el bot y ejecutarlo</b></summary>
1. En Telegram busca a **@BotFather** y envía `/newbot`.
2. Elige un nombre y un usuario único que termine en `bot`.
3. Guarda el **token** que te entrega.
4. Instala la librería y ejecuta:
```bash
pip install pyTelegramBotAPI
python bot.py
```
 
5. En Telegram abre tu bot y envía `/start`.
</details>
> 🔐 **Nunca subas el token a GitHub.** Quien lo vea puede controlar tu bot. Si se filtra, revócalo con `/revoke` en @BotFather y genera uno nuevo.
 
---
 
## 📡 Resumen de despliegues
 
| Proyecto | Plataforma | Qué se despliega | Enlace |
|---|---|---|---|
| 🏠 Estimador de precio | 🚂 **Railway** | Backend FastAPI + frontend Django (2 servicios, con Docker) | https://dataload-t-production-4ed0f3df.up.railway.app/ |
| 👤 Detector facial | ▲ **Vercel** | FastAPI + frontend estático (1 proyecto) | https://data-load-t.vercel.app |
| 🩺 Random Forest | 🎈 **Streamlit Cloud** | App de Streamlit | https://dataload-t-a2zfgwbmevkunn5secjboc.streamlit.app/ |
 
Todos se actualizan solos con cada `git push` a la rama `main`. 🔄
 
---
 
## 🧭 Cómo clonar y empezar
 
```bash
git clone https://github.com/ronald2703-gib/Data_load-T.git
cd Data_load-T
```
 
Después entra a la carpeta del proyecto que quieras probar y sigue sus pasos de "Correr en local" 👆.
 
### 🧰 Stack general
 
| Área | Herramientas |
|---|---|
| 🐍 Lenguaje | Python |
| 📊 Datos | pandas, NumPy, openpyxl, imbalanced-learn |
| 🧠 Machine Learning | scikit-learn (regresión lineal, Random Forest), joblib |
| 👁️ Visión por computador | OpenCV (Haar Cascade) |
| ⚡ Backend | FastAPI, Uvicorn, Gunicorn |
| 🎨 Frontend | Django, HTML, CSS, JavaScript, Streamlit, Plotly |
| 🤖 Bots | pyTelegramBotAPI |
| 🐳 Contenedores | Docker, Docker Compose |
| ☁️ Despliegue | Railway, Vercel, Streamlit Cloud |
| 🧪 Calidad | pruebas con `unittest` |
| 🔧 Control de versiones | Git y GitHub |
 
---
 
## 🎓 Lo que se practicó
 
- 🧹 Limpieza de datos: nulos, duplicados, codificación, escalado y balanceo con SMOTE.
- 📈 Entrenar, guardar y servir modelos de **regresión** y **clasificación**.
- 🔌 Construir **APIs REST** con validación y manejo de errores.
- 🖥️ Crear interfaces web **responsive**, con y sin framework.
- 📦 **Contenerizar** con Docker y configurar por **variables de entorno**.
- 🚀 **Desplegar** en tres plataformas distintas, y depurar los errores de cada una.
- 🧑‍💻 Trabajo con **Git y GitHub** en un solo repositorio.
---
 
## 📌 Notas importantes
 
- 🧪 Los datos de **Random Forest** son sintéticos: el 100 % de exactitud no refleja el desempeño en la vida real.
- 🩺 Nada de lo que muestra la app clínica es un diagnóstico médico.
- 🔎 El detector facial **detecta** rostros; no identifica personas.
- 🏠 El estimador de precios solo es fiable entre **70 y 150 m²**, el rango con el que se entrenó.
- 🔐 No subas tokens, claves ni archivos `.env` al repositorio.
- 🐢 En Vercel y Railway, la primera petición tras un rato sin uso puede tardar un poco más.
---
 
<div align="center">
Hecho con ☕ y mucha paciencia por **[@ronald2703-gib](https://github.com/ronald2703-gib)**
 
⭐ Si te sirvió, deja una estrella al repo.
 
</div>
