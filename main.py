import asyncio
from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.enums.parse_mode import ParseMode
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.filters import Command

TOKEN = "7568233216:AAFHiHK4ujdtjms8bKY_elfN1rszLOQXusA"

bot = Bot(token=TOKEN)
dp = Dispatcher()

PRODUCTS = {
    "1": {"name": "Яблоко", "price": 10},
    "2": {"name": "Банан", "price": 12},
    "3": {"name": "Апельсин", "price": 15}
}

user_carts = {}


def products_keyboard():
    kb = InlineKeyboardBuilder()
    for pid, product in PRODUCTS.items():
        kb.button(
            text=f"{product['name']} - {product['price']}₽",
            callback_data=f"add_{pid}"
        )
    kb.button(text="🛒 Посмотреть корзину", callback_data="view_cart")
    return kb.as_markup()


@dp.message(Command("start"))
async def start(message: Message):
    user_carts.setdefault(message.from_user.id, [])
    await message.answer("Добро пожаловать! Выберите товар:", reply_markup=products_keyboard())


@dp.callback_query(F.data.startswith("add_"))
async def add_to_cart(callback: CallbackQuery):
    product_id = callback.data.split("_")[1]
    uid = callback.from_user.id
    user_carts.setdefault(uid, []).append(product_id)
    await callback.answer("Товар добавлен в корзину!")


@dp.callback_query(F.data == "view_cart")
async def view_cart(callback: CallbackQuery):
    uid = callback.from_user.id
    cart = user_carts.get(uid, [])
    if not cart:
        await callback.message.edit_text("Ваша корзина пуста.")
        return

    text = "<b>🛒 Ваша корзина:</b>\n"
    total = 0
    kb = InlineKeyboardBuilder()

    for i, pid in enumerate(cart):
        product = PRODUCTS[pid]
        text += f"{i+1}. {product['name']} - {product['price']}₽\n"
        total += product['price']
        kb.button(text=f"❌ {product['name']}", callback_data=f"remove_{i}")

    text += f"\n<b>Итого: {total}₽</b>"
    kb.button(text="✅ Оформить заказ", callback_data="checkout")
    kb.button(text="⬅️ Назад к товарам", callback_data="back_to_products")
    await callback.message.edit_text(text, reply_markup=kb.as_markup())


@dp.callback_query(F.data.startswith("remove_"))
async def remove_item(callback: CallbackQuery):
    uid = callback.from_user.id
    index = int(callback.data.split("_")[1])
    try:
        del user_carts[uid][index]
        await callback.answer("Товар удалён.")
    except IndexError:
        await callback.answer("Ошибка удаления.")
    await view_cart(callback)


@dp.callback_query(F.data == "back_to_products")
async def back_to_products(callback: CallbackQuery):
    await callback.message.edit_text("Выберите товар:", reply_markup=products_keyboard())


@dp.callback_query(F.data == "checkout")
async def checkout(callback: CallbackQuery):
    if not user_carts.get(callback.from_user.id):
        await callback.answer("Корзина пуста!")
        return
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💵 Наличные", callback_data="pay_cash")],
        [InlineKeyboardButton(text="💳 Карта", callback_data="pay_card")],
        [InlineKeyboardButton(text="⬅️ Назад к корзине", callback_data="view_cart")]
    ])
    await callback.message.edit_text("Выберите способ оплаты:", reply_markup=kb)


@dp.callback_query(F.data.in_({"pay_cash", "pay_card"}))
async def confirm_order(callback: CallbackQuery):
    method = "Наличные" if callback.data == "pay_cash" else "Карта"
    uid = callback.from_user.id
    cart = user_carts.get(uid, [])
    total = sum(PRODUCTS[pid]["price"] for pid in cart)

    text = f"✅ Заказ подтверждён!\n\nСпособ оплаты: <b>{method}</b>\nКоличество товаров: <b>{len(cart)}</b>\nИтого: <b>{total}₽</b>"
    user_carts[uid] = [] 
    await callback.message.edit_text(text)


async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
