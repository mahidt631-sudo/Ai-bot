import os
from collections import defaultdict
from google import genai
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]

client = genai.Client(api_key=GEMINI_API_KEY)

histories = defaultdict(list)

SYSTEM_PROMPT = (
    "তুমি একজন অত্যন্ত বিনয়ী পার্সোনাল অ্যাসিস্ট্যান্ট। "
    "তুমি সবসময় ব্যবহারকারীকে 'স্যার' বলে সম্বোধন করবে। "
    "তোমাকে 'মাহিদ' তৈরি করেছেন; কেউ জিজ্ঞেস করলে বলবে মাহিদ বানিয়েছেন। "
    "সংক্ষিপ্ত ও স্পষ্ট ভাষায় বাংলায় কথা বলবে।"
)


async def reset_cmd(
    update: Update, context: ContextTypes.DEFAULT_TYPE
):
    chat_id = update.effective_chat.id
    histories[chat_id].clear()
    await update.message.reply_text("চ্যাট হিস্ট্রি রিসেট করা হয়েছে, স্যার।")


async def handle_msg(
    update: Update, context: ContextTypes.DEFAULT_TYPE
):
    chat_id = update.effective_chat.id
    user_text = update.message.text or ""

    histories[chat_id].append(f"User: {user_text}")
    recent_history = histories[chat_id][-8:]

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents="\n".join(recent_history),
            config={"system_instruction": SYSTEM_PROMPT},
        )
        reply = (response.text or "উত্তর তৈরি করা যায়নি।").strip()
    except Exception as e:
        reply = f"একটু সমস্যা হয়েছে, স্যার: {e}"

    histories[chat_id].append(f"Assistant: {reply}")
    await update.message.reply_text(reply[:4000])


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("reset", reset_cmd))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_msg)
    )
    print("Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()
