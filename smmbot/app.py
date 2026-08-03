import os
from quart import Quart, request, jsonify
from aiogram import Bot, Dispatcher, types
from aiogram.fsm.storage.memory import MemoryStorage

app = Quart(__name__)
bot = Bot(token=os.getenv("BOT_TOKEN"))
dp = Dispatcher(storage=MemoryStorage())

@app.route('/')
async def index():
    return "OK"

@app.route('/webhook', methods=['POST'])
async def webhook():
    data = await request.get_json()
    if not data:
        return jsonify({"ok": False}), 400
    update = types.Update(**data)
    await dp.feed_update(bot, update)
    return jsonify({"ok": True}), 200

@app.route('/set_webhook', methods=['GET'])
async def set_webhook():
    url = os.getenv('RENDER_EXTERNAL_URL') + '/webhook'
    await bot.set_webhook(url)
    return jsonify({"ok": True, "url": url})

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
