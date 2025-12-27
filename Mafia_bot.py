from telegram.ext import Updater, CommandHandler, CallbackContext
from telegram import Update, ChatMember
from flask import Flask
import threading
import random
import os

TOKEN = "8429952315:AAE9lq0XDej1rFL3VzdrXN4mTNA64nCEe_0"

rooms = {}
roles = {}
game_started = {}
votes = {}
scores = {}

app = Flask(__name__)

@app.route("/")
def home():
    return "Mafia bot ishlayapti"

def run_flask():
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)

def start(update: Update, context: CallbackContext):
    update.message.reply_text(
        "Salom! Mafia o‘yin botiga xush kelibsiz!\n"
        "/create - xona yaratish\n"
        "/join <kod> - xonaga kirish\n"
        "/leave <kod> - chiqish\n"
        "/players <kod> - o‘yinchilar\n"
        "/status <kod> - holat\n"
        "/startgame <kod> - o‘yinni boshlash"
    )

def create(update: Update, context: CallbackContext):
    code = str(random.randint(1000, 9999))
    while code in rooms:
        code = str(random.randint(1000, 9999))
    rooms[code] = []
    roles[code] = {}
    game_started[code] = False
    votes[code] = {}
    scores[code] = {"Mafia": 0, "Citizen": 0}
    update.message.reply_text("Xona yaratildi ✅\nKod: " + code)

def join(update: Update, context: CallbackContext):
    if not context.args:
        update.message.reply_text("Kod kiriting: /join <kod>")
        return
    code = context.args[0]
    if code not in rooms:
        update.message.reply_text("Xona yo‘q ❌")
        return
    if len(rooms[code]) >= 15:
        update.message.reply_text("Xona to‘la ❌")
        return
    if game_started[code]:
        update.message.reply_text("O‘yin boshlangan ❌")
        return

    user_id = update.message.from_user.id
    name = update.message.from_user.first_name

    if user_id in [u[1] for u in rooms[code]]:
        update.message.reply_text("Siz allaqachon kirdingiz ❌")
        return

    rooms[code].append((name, user_id))
    update.message.reply_text(f"{name} qo‘shildi ✅ ({len(rooms[code])}/15)")

def leave(update: Update, context: CallbackContext):
    if not context.args:
        update.message.reply_text("Kod kiriting")
        return
    code = context.args[0]
    user_id = update.message.from_user.id
    if code not in rooms:
        update.message.reply_text("Xona topilmadi")
        return
    rooms[code] = [u for u in rooms[code] if u[1] != user_id]
    update.message.reply_text("Xonadan chiqdingiz ✅")

def players(update: Update, context: CallbackContext):
    if not context.args:
        update.message.reply_text("Kod kiriting")
        return
    code = context.args[0]
    if code not in rooms:
        update.message.reply_text("Xona yo‘q")
        return
    text = "O‘yinchilar:\n"
    for u in rooms[code]:
        text += "- " + u[0] + "\n"
    update.message.reply_text(text)

def status(update: Update, context: CallbackContext):
    if not context.args:
        update.message.reply_text("Kod kiriting")
        return
    code = context.args[0]
    if code not in rooms:
        update.message.reply_text("Xona yo‘q")
        return
    update.message.reply_text(
        f"O‘yinchilar: {len(rooms[code])}/15\n"
        f"O‘yin boshlangan: {'Ha' if game_started[code] else 'Yo‘q'}"
    )

def startgame(update: Update, context: CallbackContext):
    if not context.args:
        update.message.reply_text("Kod kiriting")
        return
    code = context.args[0]
    if code not in rooms or len(rooms[code]) < 4:
        update.message.reply_text("Kamida 4 kishi kerak")
        return

    game_started[code] = True
    n = len(rooms[code])
    mafia_count = max(1, n // 4)

    roles_list = ["Mafia"] * mafia_count + ["Doctor", "Police"]
    roles_list += ["Citizen"] * (n - len(roles_list))
    random.shuffle(roles_list)

    for i, (name, uid) in enumerate(rooms[code]):
        roles[code][uid] = roles_list[i]
        try:
            context.bot.send_message(uid, f"Sizning rolingiz: {roles_list[i]}")
        except:
            pass

    update.message.reply_text("O‘yin boshlandi ✅ Rollar yuborildi")

def main():
    threading.Thread(target=run_flask).start()

    updater = Updater(TOKEN, use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("create", create))
    dp.add_handler(CommandHandler("join", join))
    dp.add_handler(CommandHandler("leave", leave))
    dp.add_handler(CommandHandler("players", players))
    dp.add_handler(CommandHandler("status", status))
    dp.add_handler(CommandHandler("startgame", startgame))

    updater.start_polling()
    updater.idle()

main()