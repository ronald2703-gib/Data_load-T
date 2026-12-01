import telebot

# Inicializa el bot con el token proporcionado por BotFather
TOKEN = '9201666604:AAFJteO0bgrEuXY9DsmuZvYoF0FEkGq18T8'
bot = telebot.TeleBot(TOKEN)

# Manejador para el comando /start
@bot.message_handler(commands=['start', 'help'])
def enviar_bienvenida(message):
    bot.reply_to(message, "¡Hola! Soy tu nuevo chatbot básico programado en Python. ¿En qué puedo ayudarte hoy?")

# Manejador para cualquier otro mensaje de texto que no sea un comando
@bot.message_handler(func=lambda message: True)
def responder_texto(message):
    texto_recibido = message.text
    respuesta = f"Dijiste: '{texto_recibido}'. ¡Mensaje recibido con éxito!"
    bot.reply_to(message, respuesta)

if __name__ == '__main__':
    print("Iniciando el bot...")
    # Mantiene el script ejecutándose a la escucha de nuevos mensajes
    bot.infinity_polling()
