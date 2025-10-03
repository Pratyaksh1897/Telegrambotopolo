from telegram import Update, Poll, InlineKeyboardButton, InlineKeyboardMarkup, BotCommand
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext, CallbackQueryHandler
import time
from config import TOKEN
from utils.parser import parse_questions

user_questions = {}

def start(update: Update, context: CallbackContext):
    keyboard = [
        [InlineKeyboardButton("📝 How to Use", callback_data="help")],
        [InlineKeyboardButton("📊 Bulk Quiz", callback_data="bulkquiz"),
         InlineKeyboardButton("▶️ Sequential Quiz", callback_data="nextquiz")],
        [InlineKeyboardButton("📄 Sample Format", callback_data="sample")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    update.message.reply_text(
        "👋 *Welcome to Quiz Bot!*\n\n"
        "I can create interactive quiz polls from your MCQs in English or Hindi.\n\n"
        "📤 *To get started:*\n"
        "• Send me questions as text, OR\n"
        "• Upload a .txt file with questions\n\n"
        "Choose an option below:",
        parse_mode="Markdown",
        reply_markup=reply_markup
    )

def help_command(update: Update, context: CallbackContext):
    help_text = (
        "📖 *How to Use This Bot*\n\n"
        "*Step 1:* Send your MCQ questions\n"
        "• Type or paste questions directly\n"
        "• Upload a .txt file with questions\n\n"
        "*Step 2:* Choose quiz mode\n"
        "• /bulkquiz - Send all questions at once\n"
        "• /nextquiz - One question at a time\n\n"
        "*Supported Languages:*\n"
        "✅ English\n"
        "✅ Hindi (हिंदी)\n\n"
        "Need format help? Use the Sample Format button!"
    )
    
    if update.message:
        update.message.reply_text(help_text, parse_mode="Markdown")
    else:
        query = update.callback_query
        query.answer()
        query.edit_message_text(help_text, parse_mode="Markdown")

def sample_format(update: Update, context: CallbackContext):
    sample = (
        "📝 Question Format Example:\n\n"
        "English Format:\n"
        "━━━━━━━━━━━━━━━━\n"
        "Q1. What is the capital of France?\n"
        "A) London\n"
        "B) Paris\n"
        "C) Berlin\n"
        "D) Madrid\n"
        "Answer: B\n"
        "Explanation: Paris is the capital and largest city of France.\n\n"
        "Q2. Which planet is known as the Red Planet?\n"
        "A) Venus\n"
        "B) Mars\n"
        "C) Jupiter\n"
        "D) Saturn\n"
        "Answer: B\n"
        "Explanation: Mars appears red due to iron oxide on its surface.\n"
        "━━━━━━━━━━━━━━━━\n\n"
        "Hindi Format:\n"
        "━━━━━━━━━━━━━━━━\n"
        "प्रश्न 1. भारत की राजधानी क्या है?\n"
        "क) मुंबई\n"
        "ख) दिल्ली\n"
        "ग) कोलकाता\n"
        "घ) चेन्नई\n"
        "उत्तर: ख\n"
        "व्याख्या: दिल्ली भारत की राजधानी है।\n"
        "━━━━━━━━━━━━━━━━"
    )
    
    query = update.callback_query
    query.answer()
    query.edit_message_text(sample)

def handle_text(update: Update, context: CallbackContext):
    text = update.message.text
    update.message.reply_text("⏳ Parsing your questions...")
    questions = parse_questions(text)
    if not questions:
        update.message.reply_text(
            "⚠️ Parsing failed!\n\n"
            "Please check your format. Use /help or click Sample Format to see examples."
        )
        return
    
    user_questions[update.message.from_user.id] = questions
    
    update.message.reply_text(f"✅ Loaded {len(questions)} questions! Sending quiz polls...")
    
    for i, q in enumerate(questions, start=1):
        try:
            context.bot.send_poll(
                chat_id=update.message.chat_id,
                question=f"Q{i}. {q['question']}",
                options=q["options"],
                type=Poll.QUIZ,
                correct_option_id=q["correct"],
                explanation=q["explanation"],
                is_anonymous=False
            )
            time.sleep(1.5)
        except Exception as e:
            update.message.reply_text(f"❌ Error sending Q{i}: {str(e)}")
    
    update.message.reply_text("✅ Quiz finished!")

def handle_file(update: Update, context: CallbackContext):
    update.message.reply_text("⏳ Processing file...")
    try:
        file = update.message.document.get_file()
        text = file.download_as_bytearray().decode("utf-8")
        questions = parse_questions(text)
        
        if not questions:
            update.message.reply_text(
                "⚠️ No valid questions found in file!\n\n"
                "Please check your format. Use /help for examples."
            )
            return
        
        user_questions[update.message.from_user.id] = questions
        
        update.message.reply_text(f"✅ Loaded {len(questions)} questions from file! Sending quiz polls...")
        
        for i, q in enumerate(questions, start=1):
            try:
                context.bot.send_poll(
                    chat_id=update.message.chat_id,
                    question=f"Q{i}. {q['question']}",
                    options=q["options"],
                    type=Poll.QUIZ,
                    correct_option_id=q["correct"],
                    explanation=q["explanation"],
                    is_anonymous=False
                )
                time.sleep(1.5)
            except Exception as e:
                update.message.reply_text(f"❌ Error sending Q{i}: {str(e)}")
        
        update.message.reply_text("✅ Quiz finished!")
    except Exception as e:
        update.message.reply_text(f"❌ Error processing file: {str(e)}")

def bulkquiz(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    
    if user_id not in user_questions:
        msg = "⚠️ No questions loaded!\n\nPlease send me your MCQs first or upload a .txt file."
        if update.message:
            update.message.reply_text(msg)
        else:
            update.callback_query.answer("No questions loaded!")
            context.bot.send_message(chat_id=chat_id, text=msg)
        return
    
    if update.callback_query:
        update.callback_query.answer()
        context.bot.send_message(chat_id=chat_id, text="📊 Starting bulk quiz...")
    
    questions = user_questions[user_id]
    for i, q in enumerate(questions, start=1):
        try:
            context.bot.send_poll(
                chat_id=chat_id,
                question=f"Q{i}. {q['question']}",
                options=q["options"],
                type=Poll.QUIZ,
                correct_option_id=q["correct"],
                explanation=q["explanation"],
                is_anonymous=False
            )
            time.sleep(1.5)
        except Exception as e:
            context.bot.send_message(chat_id=chat_id, text=f"❌ Error sending Q{i}: {str(e)}")
    
    context.bot.send_message(chat_id=chat_id, text="✅ Bulk quiz finished!")

def nextquiz(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    
    if user_id not in user_questions:
        msg = "⚠️ No questions loaded!\n\nPlease send me your MCQs first or upload a .txt file."
        if update.message:
            update.message.reply_text(msg)
        else:
            update.callback_query.answer("No questions loaded!")
            context.bot.send_message(chat_id=chat_id, text=msg)
        return
    
    if update.callback_query:
        update.callback_query.answer()
    
    context.user_data["index"] = 0
    send_next(update, context)

def send_next(update: Update, context: CallbackContext):
    user_id = update.effective_user.id
    chat_id = update.effective_chat.id
    idx = context.user_data.get("index", 0)
    questions = user_questions[user_id]
    if idx >= len(questions):
        context.bot.send_message(chat_id=chat_id, text="🎉 Quiz finished!")
        return
    q = questions[idx]
    keyboard = [[InlineKeyboardButton("➡️ Next", callback_data="next")]]
    context.bot.send_poll(
        chat_id=chat_id,
        question=f"Q{idx+1}. {q['question']}",
        options=q["options"],
        type=Poll.QUIZ,
        correct_option_id=q["correct"],
        explanation=q["explanation"],
        is_anonymous=False,
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
    context.user_data["index"] = idx + 1

def button(update: Update, context: CallbackContext):
    query = update.callback_query
    
    if query.data == "next":
        query.answer()
        send_next(update, context)
    elif query.data == "help":
        help_command(update, context)
    elif query.data == "sample":
        sample_format(update, context)
    elif query.data == "bulkquiz":
        bulkquiz(update, context)
    elif query.data == "nextquiz":
        nextquiz(update, context)

def main():
    updater = Updater(TOKEN, use_context=True)
    dp = updater.dispatcher
    
    commands = [
        BotCommand("start", "Start the bot and see main menu"),
        BotCommand("help", "How to use this bot"),
        BotCommand("bulkquiz", "Send all quiz questions at once"),
        BotCommand("nextquiz", "Send questions one by one")
    ]
    updater.bot.set_my_commands(commands)

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("help", help_command))
    dp.add_handler(CommandHandler("bulkquiz", bulkquiz))
    dp.add_handler(CommandHandler("nextquiz", nextquiz))
    dp.add_handler(CallbackQueryHandler(button))
    dp.add_handler(MessageHandler(Filters.document.mime_type("text/plain"), handle_file))
    dp.add_handler(MessageHandler(Filters.text & ~Filters.command, handle_text))

    print("✅ Bot started successfully!")
    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()
