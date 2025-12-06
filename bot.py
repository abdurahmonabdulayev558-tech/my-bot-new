import asyncio
import logging
import sqlite3
import sys
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.client.session.aiohttp import AiohttpSession # <--- Yangi qo'shildi
from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton, 
    InlineKeyboardMarkup, InlineKeyboardButton, 
    ReplyKeyboardRemove
)


API_TOKEN = '8192706976:AAFzPjGi9CO_gp3KM9hO_qroDsHQSK-ICkQ'

ADMINS = [7917949181] 

ADMIN_USERNAME = "time_school_edu" 

logging.basicConfig(level=logging.INFO)


session = AiohttpSession(proxy="http://proxy.server:3128")
bot = Bot(token=API_TOKEN, session=session)

dp = Dispatcher()

def init_db():
    conn = sqlite3.connect("time_school.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT,
            fullname TEXT,
            phone TEXT
        )
    """)
    conn.commit()
    conn.close()

def add_user(user_id, username, fullname):
    conn = sqlite3.connect("time_school.db")
    cursor = conn.cursor()
    cursor.execute("INSERT OR IGNORE INTO users (id, username, fullname) VALUES (?, ?, ?)", 
                   (user_id, username, fullname))
    conn.commit()
    conn.close()

def get_all_users():
    conn = sqlite3.connect("time_school.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM users")
    return [row[0] for row in cursor.fetchall()]

init_db()

class Registration(StatesGroup):
    name = State()
    phone = State()
    course = State() 

class AdminState(StatesGroup):
    broadcast_text = State()


main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🎓 Barcha Kurslar"), KeyboardButton(text="🚀 Hoziroq Yozilish")],
        [KeyboardButton(text="📍 Bizning Manzil"), KeyboardButton(text="📞 Biz bilan aloqa")],
        [KeyboardButton(text="🌐 Ijtimoiy tarmoqlar")]
    ],
    resize_keyboard=True
)

courses_inline = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="🇬🇧 Ingliz Tili (IELTS / CEFR)", callback_data="eng"), InlineKeyboardButton(text="🇷🇺 Rus Tili", callback_data="rus")],
        [InlineKeyboardButton(text="🇰🇷 Koreys Tili (TOPIK / EPS)", callback_data="kor")],
        [InlineKeyboardButton(text="💻 IT (Frontend / Backend)", callback_data="it"), InlineKeyboardButton(text="🖥 Kompyuter Savodxonligi", callback_data="pc")],
        [InlineKeyboardButton(text="🏛 Prezident Maktabiga Tayyorlov", callback_data="prez"), InlineKeyboardButton(text="🧮 Mental Arifmetika", callback_data="mental")],
        [InlineKeyboardButton(text="📐 Matematika", callback_data="math")],
        [InlineKeyboardButton(text="🧪 Kimyo", callback_data="chem"), InlineKeyboardButton(text="🧬 Biologiya", callback_data="bio")]
    ]
)

contact_inline = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="✈️ Telegramdan yozish", url=f"https://t.me/{ADMIN_USERNAME}")],
        [InlineKeyboardButton(text="📞 Qo'ng'iroq (94-522-21-11)", callback_data="call_1")]
    ]
)

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    add_user(message.from_user.id, message.from_user.username, message.from_user.full_name)
    text = (
        f"👋 **Assalomu alaykum, {message.from_user.first_name}!**\n\n"
        f"✨ **TIME SCHOOL** – Shunchaki o'quv markazi emas, bu Sizning buyuk kelajagingizga qo'yilgan ilk qadam!\n\n"
        f"🏆 Bizda **zamonaviy bilimlar**, **tajribali ustozlar** va **natijaga yo'naltirilgan** ta'lim tizimi mavjud.\n\n"
        f"🚀 *Orzularingizni vaqtida ro'yobga chiqarish uchun pastdagi bo'limlardan birini tanlang!*"
    )
    await message.answer(text, reply_markup=main_menu, parse_mode="Markdown")

@dp.message(F.text == "🎓 Barcha Kurslar")
async def show_courses(message: types.Message):
    await message.answer("📚 **Time School dagi Mavjud Yo'nalishlar:**\n👇 *Kursni tanlash uchun tugmani bosing:*", reply_markup=courses_inline, parse_mode="Markdown")

@dp.callback_query(lambda c: c.data in ["eng", "rus", "kor", "it", "pc", "prez", "mental", "math", "chem", "bio"])
async def course_info_handler(callback: types.CallbackQuery, state: FSMContext):
    course_names = {
        "eng": "🇬🇧 Ingliz Tili (IELTS, CEFR)", "rus": "🇷🇺 Rus Tili", "kor": "🇰🇷 Koreys Tili",
        "it": "💻 IT Dasturlash", "pc": "🖥 Kompyuter Savodxonligi", "prez": "🏛 Prezident Maktabiga Tayyorlov",
        "mental": "🧮 Mental Arifmetika", "math": "📐 Matematika", "chem": "🧪 Kimyo", "bio": "🧬 Biologiya"
    }
    chosen = course_names.get(callback.data)
    await state.update_data(course=chosen)
    await state.set_state(Registration.name)
    await callback.message.delete()
    await callback.message.answer(f"✅ Siz **{chosen}** yo'nalishini tanladingiz.\n📝 **Ismingizni to'liq yozib yuboring:**", reply_markup=ReplyKeyboardRemove(), parse_mode="Markdown")

@dp.message(F.text == "📍 Bizning Manzil")
async def send_location(message: types.Message):
    await message.answer("📍 **TIME SCHOOL Manzili:**\n🏢 **Asaka shahar, Umid ko'chasi.**\n🎯 **Mo'ljal:** Tunnel oldi, \"Akmal Farm\" dorixonasi binosi.\n(Podval va Yuqori qavat).", parse_mode="Markdown")

@dp.message(F.text == "📞 Biz bilan aloqa")
async def send_contacts(message: types.Message):
    await message.answer("📞 **Aloqa:**\n📱 **+998 94 522 21 11**\n☎️ **+998 95 200 44 22**", reply_markup=contact_inline, parse_mode="Markdown")

@dp.message(F.text == "🌐 Ijtimoiy tarmoqlar")
async def social_media(message: types.Message):
    await message.answer(f"Bizni kuzatib boring: @{ADMIN_USERNAME}")

@dp.message(F.text == "🚀 Hoziroq Yozilish")
async def start_reg_direct(message: types.Message, state: FSMContext):
    await state.set_state(Registration.name)
    await message.answer("✍️ **To'liq ismingizni yozib yuboring:**", reply_markup=ReplyKeyboardRemove())

@dp.message(Registration.name)
async def get_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(Registration.phone)
    btn = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="📱 Raqamni yuborish", request_contact=True)]], resize_keyboard=True, one_time_keyboard=True)
    await message.answer("📱 **Telefon raqamingizni yuboring ishlaydigon:**", reply_markup=btn, parse_mode="Markdown")

@dp.message(Registration.phone)
async def get_phone(message: types.Message, state: FSMContext):
    phone = message.contact.phone_number if message.contact else message.text
    await state.update_data(phone=phone)
    data = await state.get_data()
    if "course" not in data:
        await state.set_state(Registration.course)
        await message.answer("📚 **Qaysi kursga yozilmoqchisiz?**", reply_markup=courses_inline, parse_mode="Markdown")
    else:
        await finalize_registration(message, state)

@dp.callback_query(Registration.course)
async def get_course_callback(callback: types.CallbackQuery, state: FSMContext):
    await state.update_data(course=callback.data) 
    await finalize_registration(callback.message, state)

async def finalize_registration(message, state: FSMContext):
    data = await state.get_data()
    name = data.get('name')
    phone = data.get('phone')
    course = data.get('course')
    
    admin_msg = (
        f"🔥 **YANGI O'QUVCHI!**\n\n"
        f"👤 **Ism:** {name}\n"
        f"📞 **Tel:** {phone}\n"
        f"📚 **Kurs:** {course}\n"
        f"🔗 User: @{message.chat.username}"
    )
    
    for admin_id in ADMINS:
        try:
            await bot.send_message(admin_id, admin_msg, parse_mode="Markdown")
        except:
            pass 

    if isinstance(message, types.Message):
         await message.answer(f"✅ **Tabriklaymiz, {name}!**\nSiz **{course}** kursi uchun ro'yxatga olindingiz.\n📞 Tez orada aloqaga chiqamiz.", reply_markup=main_menu, parse_mode="Markdown")
    await state.clear()

@dp.message(Command("stat"))
async def stat_handler(message: types.Message):
    if message.from_user.id in ADMINS: 
        users = get_all_users()
        await message.answer(f"📊 Bazada **{len(users)}** ta foydalanuvchi bor.")

@dp.message(Command("reklama"))
async def reklama_handler(message: types.Message, state: FSMContext):
    if message.from_user.id in ADMINS:
        await state.set_state(AdminState.broadcast_text)
        await message.answer("📢 **Reklama matnini yuboring:**")

@dp.message(AdminState.broadcast_text)
async def send_reklama(message: types.Message, state: FSMContext):
    users = get_all_users()
    count = 0
    await message.answer("⏳ Yuborish boshlandi...")
    for user_id in users:
        try:
            await message.copy_to(chat_id=user_id)
            count += 1
            await asyncio.sleep(0.05)
        except: pass
    await message.answer(f"✅ **Reklama {count} ta odamga bordi.**")
    await state.clear()

async def main():
    print("🚀 Time School boti ishga tushdi!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt: pass