import os
import asyncio
import traceback
from flask import Flask, request, jsonify
from aiogram import Bot, Dispatcher
from aiogram.types import Update
from aiogram.fsm.storage.memory import MemoryStorage

from config import BOT_TOKEN, logger
from database import create_tables
from handlers_user import router as user_router
from handlers_admin import router as admin_router

app = Flask(__name__)

bot = Bot(token=BOT_TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)
dp.include_router(user_router)
dp.include_router(admin_router)

@app.route('/webhook', methods=['POST'])
def webhook():
    update_data = request.get_json()
    if not update_data:
        logger.warning("Empty update data")
        return jsonify({"ok": False}), 400

    try:
        update = Update(**update_data)
        # Async ishni sinxron bajarish
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(dp.process_update(update))
        finally:
            loop.close()
        logger.info(f"Update {update.update_id} processed successfully")
        return jsonify({"ok": True}), 200
    except Exception as e:
        logger.error(f"Webhook xatosi: {e}\n{traceback.format_exc()}")
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route('/set_webhook', methods=['GET'])
def set_webhook():
    base_url = os.getenv('RENDER_EXTERNAL_URL', 'https://your-bot.onrender.com')
    webhook_url = f"{base_url}/webhook"
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(bot.set_webhook(webhook_url))
        finally:
            loop.close()
        logger.info(f"Webhook o'rnatildi: {webhook_url}")
        return jsonify({"ok": True, "webhook_url": webhook_url})
    except Exception as e:
        logger.error(f"Webhook o'rnatish xatosi: {e}")
        return jsonify({"ok": False, "error": str(e)}), 500

@app.route('/')
def index():
    return "SMM Bot ishlamoqda! Webhook manzili: /webhook"

if __name__ == '__main__':
    create_tables()
    logger.info("Flask ilovasi ishga tushdi!")
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
