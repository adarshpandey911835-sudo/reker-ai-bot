
import os
import asyncio
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from google import genai

BOT_TOKEN = os.environ["BOT_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]

client = genai.Client(api_key=GEMINI_API_KEY)


class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Reker AI is running!")

    def log_message(self, *args):
        pass


def start_server():
    port = int(os.environ.get("PORT", 10000))
    server = HTTPServer(("0.0.0.0", port), HealthHandler)
    server.serve_forever()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Namaste! Welcome to Reker AI 🤖\n\n"
        "Main tumhara AI assistant hoon.\n"
        "Mujhse Hindi ya English mein kuch bhi poochho!"
    )


async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.message.text

    await update.message.reply_text("Soch raha hoon... 🤔")

    try:
        response = await asyncio.to_thread(
            client.models.generate_content,
            model="gemini-2.5-flash",
            contents=message
        )

        answer = response.text or "Mujhe jawab nahi mila."
        
        for i in range(0, len(answer), 4000):
            await update.message.reply_text(answer[i:i + 4000])

    except Exception as e:
        print("Gemini Error:", e)
        await update.message.reply_text(
            "Maaf karna, abhi jawab nahi mil paaya. Thodi der baad try karo."
        )


def main():
    Thread(target=start_server, daemon=True).start()

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

    print("Reker AI Bot Started!")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()
  
