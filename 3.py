import telebot
from telebot import types

TOKEN = "8456489558:AAFnoBRm0TLrXqGPHEQTbPtuxm5IcYMw1P0"  # Твой токен
ADMIN_ID = 5837679819
SUPPORT_USERNAME = "@mexik75"

bot = telebot.TeleBot(TOKEN)

# Новый прайс UC
uc_list = [
    ("60", 77), ("120", 156), ("180", 235), ("240", 310),
    ("325", 414), ("385", 478), ("445", 558), ("660", 800),
    ("1800", 1900), ("3850", 3826), ("8100", 7600), ("16200", 14890)
]

# Хранилище выбора пользователя
user_cart = {}  # {user_id: {"items": [(uc, price)], "total_uc": int, "total_rub": int}}

# Главное меню
def main_menu(user_id):
    kb = types.InlineKeyboardMarkup(row_width=1)
    kb.add(
        types.InlineKeyboardButton("Магазин UC", callback_data="shop"),
        types.InlineKeyboardButton("Техподдержка", callback_data="support")
    )
    bot.send_message(user_id, "Главное меню:", reply_markup=kb)

# /start
@bot.message_handler(commands=["start"])
def start(message):
    user_cart[message.from_user.id] = {"items": [], "total_uc":0, "total_rub":0}
    main_menu(message.from_user.id)

# Магазин UC
@bot.callback_query_handler(lambda c: c.data=="shop")
def shop(call):
    kb = types.InlineKeyboardMarkup(row_width=2)
    # Делаем два ряда товаров
    for i, (uc, rub) in enumerate(uc_list):
        kb.add(types.InlineKeyboardButton(f"{uc} UC | {rub} ₽", callback_data=f"add_{uc}_{rub}"))
    kb.add(types.InlineKeyboardButton("Сбросить выбор", callback_data="reset"))
    kb.add(types.InlineKeyboardButton("Оплатить", callback_data="pay"))
    bot.edit_message_text("Выберите UC:", call.message.chat.id, call.message.message_id, reply_markup=kb)

# Добавление UC в корзину
@bot.callback_query_handler(lambda c: c.data.startswith("add_"))
def add_uc(call):
    data = call.data.split("_")
    uc = data[1]
    rub = int(data[2])
    cart = user_cart.get(call.from_user.id)
    cart["items"].append((uc, rub))
    cart["total_uc"] += int(uc)
    cart["total_rub"] += rub
    bot.answer_callback_query(call.id, f"{uc} UC добавлено. Всего: {cart['total_uc']} UC | {cart['total_rub']} ₽")

# Сброс выбора
@bot.callback_query_handler(lambda c: c.data=="reset")
def reset_cart(call):
    user_cart[call.from_user.id] = {"items": [], "total_uc":0, "total_rub":0}
    bot.answer_callback_query(call.id, "Корзина очищена")
    shop(call)

# Оплата
@bot.callback_query_handler(lambda c: c.data=="pay")
def pay(call):
    cart = user_cart.get(call.from_user.id)
    if not cart["items"]:
        bot.answer_callback_query(call.id, "Вы ничего не выбрали!")
        return
    msg = bot.send_message(call.from_user.id, "Введите свой Telegram ID для подтверждения заказа:")
    bot.register_next_step_handler(msg, confirm_id)

def confirm_id(message):
    try:
        user_id_input = int(message.text)
        cart = user_cart.get(message.from_user.id)
        # Отправка админу
        items_text = "\n".join([f"{uc} UC | {rub} ₽" for uc, rub in cart["items"]])
        text = f"📦 Новый заказ!\nПользователь: @{message.from_user.username}\nID: {user_id_input}\nЗаказ:\n{items_text}\nИтого: {cart['total_uc']} UC | {cart['total_rub']} ₽"
        bot.send_message(ADMIN_ID, text)
        bot.send_message(message.from_user.id, "Ваш заказ отправлен администратору. Ждите ответа.")
        # Очистка корзины и возврат в главное меню
        user_cart[message.from_user.id] = {"items": [], "total_uc":0, "total_rub":0}
        main_menu(message.from_user.id)
    except:
        bot.send_message(message.from_user.id, "ID введен неверно. Попробуйте снова.")
        pay(message)

# Техподдержка
@bot.callback_query_handler(lambda c: c.data=="support")
def support(call):
    bot.send_message(call.from_user.id, f"Напишите в поддержку: {SUPPORT_USERNAME}")

bot.infinity_polling()