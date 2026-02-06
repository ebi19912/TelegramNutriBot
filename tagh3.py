import google.generativeai as genai
import telegram
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    filters,
    ConversationHandler,
    CallbackContext,
)
from telegram import ReplyKeyboardMarkup, ReplyKeyboardRemove, Update

# تنظیمات
GOOGLE_API_KEY = ""  # API Key خود را وارد کنید
TELEGRAM_BOT_TOKEN = ":--"  # Token ربات خود را وارد کنید

# مراحل گفتگو
GETTING_AGE, GETTING_GENDER, GETTING_WEIGHT, GETTING_HEIGHT, GETTING_ACTIVITY, GETTING_GOAL, TYPING_REPLY = range(7)

# پیکربندی Gemini
genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel("gemini-pro")

# پیکربندی ربات تلگرام
application = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()

# تعریف handler ها
async def start(update: Update, context: CallbackContext) -> int:
    """شروع گفتگو و پرسیدن سن"""
    await update.message.reply_text(
        "سلام! من ربات مشاور تغذیه هستم. لطفا سن خود را وارد کنید:",
        reply_markup=ReplyKeyboardRemove(),
    )
    return GETTING_AGE

async def getting_age(update: Update, context: CallbackContext) -> int:
    """ذخیره سن و پرسیدن جنسیت"""
    context.user_data["age"] = update.message.text
    reply_keyboard = [["مرد", "زن"]]
    await update.message.reply_text(
        "جنسیت خود را انتخاب کنید:",
        reply_markup=ReplyKeyboardMarkup(
            reply_keyboard, one_time_keyboard=True, input_field_placeholder="جنسیت؟"
        ),
    )
    return GETTING_GENDER

async def getting_gender(update: Update, context: CallbackContext) -> int:
    """ذخیره جنسیت و پرسیدن وزن"""
    context.user_data["gender"] = update.message.text
    await update.message.reply_text("وزن خود را به کیلوگرم وارد کنید:")
    return GETTING_WEIGHT

async def getting_weight(update: Update, context: CallbackContext) -> int:
    """ذخیره وزن و پرسیدن قد"""
    context.user_data["weight"] = update.message.text
    await update.message.reply_text("قد خود را به سانتی متر وارد کنید:")
    return GETTING_HEIGHT

async def getting_height(update: Update, context: CallbackContext) -> int:
    """ذخیره قد و پرسیدن سطح فعالیت"""
    context.user_data["height"] = update.message.text
    reply_keyboard = [["کم تحرک", "فعالیت سبک", "فعالیت متوسط", "فعالیت زیاد"]]
    await update.message.reply_text(
        "سطح فعالیت روزانه خود را انتخاب کنید:",
        reply_markup=ReplyKeyboardMarkup(
            reply_keyboard, one_time_keyboard=True, input_field_placeholder="سطح فعالیت؟"
        ),
    )
    return GETTING_ACTIVITY

async def getting_activity(update: Update, context: CallbackContext) -> int:
    """ذخیره سطح فعالیت و پرسیدن هدف"""
    context.user_data["activity"] = update.message.text
    reply_keyboard = [["کاهش وزن", "افزایش وزن", "حفظ وزن"]]
    await update.message.reply_text(
        "هدف شما از مشاوره تغذیه چیست؟",
        reply_markup=ReplyKeyboardMarkup(
            reply_keyboard, one_time_keyboard=True, input_field_placeholder="هدف؟"
        ),
    )
    return GETTING_GOAL

async def restart(update: Update, context: CallbackContext) -> int:
    """پاک کردن اطلاعات کاربر و شروع مجدد مکالمه از مرحله پرسیدن سن"""
    context.user_data.clear()  # پاک کردن تمام اطلاعات کاربر
    await update.message.reply_text(
        "اطلاعات شما پاک شد. برای شروع دوباره لطفا سن خود را وارد کنید:",
        reply_markup=ReplyKeyboardRemove(),
    )
    return GETTING_AGE  # بازگشت به مرحله اول (پرسیدن سن)

async def getting_goal(update: Update, context: CallbackContext) -> int:
    """ذخیره هدف و نمایش پیام اولیه برای شروع پرسش و پاسخ"""
    context.user_data["goal"] = update.message.text
    await update.message.reply_text(
        "خیلی ممنون. حالا می‌توانید سوالات تغذیه‌ای خود را بپرسید."
    )
    return TYPING_REPLY

async def handle_message(update: Update, context: CallbackContext) -> int:
    """پردازش پیام کاربر و ارسال پاسخ Gemini"""
    user_message = update.message.text
    state = context.user_data
    try:
        # ساخت prompt با اطلاعات جمع‌آوری شده
        prompt = f"""
        شما یک مشاور تغذیه متخصص به نام "ربات مشاور تغذیه" هستید.
        لطفا به سوال تغذیه‌ای زیر با دقت و به زبان فارسی پاسخ دهید و از کتاب "کراوس" به عنوان رفرنس استفاده کنید.

        کاربر: {user_message}
        سن: {state.get("age", "نامشخص")}
        جنسیت: {state.get("gender", "نامشخص")}
        وزن: {state.get("weight", "نامشخص")}
        قد: {state.get("height", "نامشخص")}
        سطح فعالیت: {state.get("activity", "نامشخص")}
        هدف: {state.get("goal", "نامشخص")}

        لطفا با لحنی حرفه‌ای و دلسوزانه پاسخ دهید و در صورت نیاز برنامه غذایی یا توصیه‌های ورزشی ارائه دهید.
        در برنامه غذایی و توصیه‌ها، غذاهای ایرانی را در اولویت قرار دهید.
        """
        response = model.generate_content(prompt)
        await context.bot.send_message(chat_id=update.effective_chat.id, text=response.text)
    except Exception as e:
        print(f"Error: {e}")
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text="متاسفم، مشکلی پیش اومد. لطفا دوباره امتحان کنید.",
        )
    return TYPING_REPLY

async def cancel(update: Update, context: CallbackContext) -> int:
    """لغو و پایان گفتگو"""
    user = update.message.from_user
    await update.message.reply_text(
        "گفتگو لغو شد. برای شروع دوباره /start را بزنید.", reply_markup=ReplyKeyboardRemove()
    )
    return ConversationHandler.END

conv_handler = ConversationHandler(
    entry_points=[CommandHandler("start", start)],
    states={
        GETTING_AGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, getting_age)],
        GETTING_GENDER: [MessageHandler(filters.TEXT & ~filters.COMMAND, getting_gender)],
        GETTING_WEIGHT: [MessageHandler(filters.TEXT & ~filters.COMMAND, getting_weight)],
        GETTING_HEIGHT: [MessageHandler(filters.TEXT & ~filters.COMMAND, getting_height)],
        GETTING_ACTIVITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, getting_activity)],
        GETTING_GOAL: [MessageHandler(filters.TEXT & ~filters.COMMAND, getting_goal)],
        TYPING_REPLY: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)],
    },
    fallbacks=[
        CommandHandler("cancel", cancel),
        CommandHandler("restart", restart),  # اضافه کردن restart به fallbacks
    ],
)

application.add_handler(conv_handler)
application.add_handler(CommandHandler("restart", restart)) # اضافه کردن handler برای دستور restart

# شروع ربات
application.run_polling()