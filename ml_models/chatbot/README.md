# Chatbot básico para Telegram

Chatbot básico en Python usando `pyTelegramBotAPI`.

## 1. Crear el bot en Telegram

1. Abre Telegram y busca al usuario oficial **@BotFather**.
2. Envía el comando `/newbot`.
3. Asigna un nombre visible y un nombre de usuario único que termine en `bot` (por ejemplo, `my_chatbot`).
4. Guarda el **Token de acceso** que BotFather te entregue. Ejemplo de formato: `123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ`.

## 2. Instalar la librería

```bash
pip install pyTelegramBotAPI
```

## 3. Configurar el token

Abre `bot.py` y reemplaza:

```python
TOKEN = 'TU_TOKEN_AQUI'
```

por tu token real:

```python
TOKEN = '123456789:ABCdefGhIJKlmNoPQRsTUVwxyZ'
```

## 4. Ejecutar el bot

```bash
python bot.py
```

En Telegram, busca el usuario de tu bot, presiona **Iniciar** o envía `/start`. El bot responderá automáticamente.

## Comandos incluidos

- `/start`: envía un mensaje de bienvenida.
- `/help`: envía el mismo mensaje de bienvenida.
- Cualquier otro mensaje de texto: responde repitiendo el texto recibido.

## Archivos

- `bot.py`: código fuente del chatbot.
- `requirements.txt`: dependencia necesaria.
