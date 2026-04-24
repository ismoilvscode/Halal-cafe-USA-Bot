import asyncio
import logging
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.utils.keyboard import InlineKeyboardBuilder
from dotenv import load_dotenv

# Боркунии танзимот
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
# Табдили ADMIN_ID ба сатр барои санҷиши дақиқ
ADMIN_ID = os.getenv("ADMIN_ID")

bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())
logging.basicConfig(level=logging.INFO)

# --- БАЗАИ МАЪЛУМОТ ---
restaurants_db = {
    "AL": [{"name": "Halal Grill", "phone": "+1 205-555-0101", "addr": "Birmingham, AL", "deliv": "Yes", "link": "http://google.com"}],
}

class AdminStates(StatesGroup):
    waiting_for_state = State()
    waiting_for_name = State()
    waiting_for_phone = State()
    waiting_for_addr = State()
    waiting_for_deliv = State()
    waiting_for_link = State()

# --- КЛАВИАТУРАҲО ---
def get_states_kb():
    builder = InlineKeyboardBuilder()
    states = ["AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "FL", "GA"]
    for st in states:
        builder.button(text=f"🇺🇸 {st}", callback_data=f"st_{st}")
    builder.adjust(3)
    return builder.as_markup()

# --- ХЕНДЛЕРҲОИ КОРБАР ---
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("🇺🇸 Лутфан штатро интихоб кунед:", reply_markup=get_states_kb())

@dp.callback_query(F.data.startswith("st_"))
async def show_res(call: types.CallbackQuery):
    state = call.data.split("_")[1]
    res_list = restaurants_db.get(state, [])
    text = f"📍 **Штат:** {state}\n\n"
    if not res_list:
        text += "😔 Ресторан ёфт нашуд."
    else:
        for r in res_list:
            text += f"🍴 **{r['name']}**\n📞 `{r['phone']}`\n🏠 {r['addr']}\n⎯⎯⎯⎯⎯⎯⎯⎯⎯\n"
    
    builder = InlineKeyboardBuilder()
    builder.button(text="🔙 Ба меню", callback_data="to_main")
    await call.message.edit_text(text, reply_markup=builder.as_markup(), parse_mode="Markdown")

@dp.callback_query(F.data == "to_main")
async def to_main(call: types.CallbackQuery):
    await call.message.edit_text("🇺🇸 Лутфан штатро интихоб кунед:", reply_markup=get_states_kb())

# --- ПАНЕЛИ АДМИН (Ҳам /admin ва ҳам /add кор мекунад) ---
@dp.message(Command("admin", "add"))
async def start_add(message: types.Message, state: FSMContext):
    # Санҷиши ID (ҳамчун сатр)
    if str(message.from_user.id) != str(ADMIN_ID):
        await message.answer(f"❌ Шумо админ нестед!\nID-и шумо: `{message.from_user.id}`")
        return

    await message.answer("🛠 **Панели Админ фаъол шуд.**\nКадом штат? (Масалан: AL, AZ)")
    await state.set_state(AdminStates.waiting_for_state)

@dp.message(AdminStates.waiting_for_state)
async def process_state(message: types.Message, state: FSMContext):
    await state.update_data(st=message.text.upper())
    await message.answer("🏠 Номи ресторан:")
    await state.set_state(AdminStates.waiting_for_name)

@dp.message(AdminStates.waiting_for_name)
async def process_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("📞 Телефон:")
    await state.set_state(AdminStates.waiting_for_phone)

@dp.message(AdminStates.waiting_for_phone)
async def process_phone(message: types.Message, state: FSMContext):
    await state.update_data(phone=message.text)
    await message.answer("📍 Адрес:")
    await state.set_state(AdminStates.waiting_for_addr)

@dp.message(AdminStates.waiting_for_addr)
async def process_addr(message: types.Message, state: FSMContext):
    await state.update_data(addr=message.text)
    await message.answer("🚚 Доставка (Yes/No):")
    await state.set_state(AdminStates.waiting_for_deliv)

@dp.message(AdminStates.waiting_for_deliv)
async def process_deliv(message: types.Message, state: FSMContext):
    await state.update_data(deliv=message.text)
    await message.answer("🔗 Link:")
    await state.set_state(AdminStates.waiting_for_link)

@dp.message(AdminStates.waiting_for_link)
async def process_finish(message: types.Message, state: FSMContext):
    data = await state.get_data()
    st_code = data['st']
    new_res = {"name": data['name'], "phone": data['phone'], "addr": data['addr'], "deliv": data['deliv'], "link": message.text}
    
    if st_code not in restaurants_db: restaurants_db[st_code] = []
    restaurants_db[st_code].append(new_res)
    
    await state.clear()
    await message.answer(f"✅ Ресторан ба штати {st_code} илова шуд! \n     /start")

async def main():
    print("Bot Started...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())