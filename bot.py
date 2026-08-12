from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)

import os

BOT_TOKEN = os.environ["BOT_TOKEN"]
ADMIN_ID = int(os.environ["ADMIN_ID"])
CHANNEL_ID = int(os.environ["CHANNEL_ID"])

# =========================
# /start
# =========================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    keyboard = [
        [
            InlineKeyboardButton(
                "💌 Hantar Confession",
                callback_data="send_confession"
            )
        ]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "👋 Selamat datang ke Confession Bot!\n\n"
        "Confession anda akan dihantar kepada admin "
        "untuk semakan sebelum diterbitkan.\n\n"
        "🔒 Identiti anda tidak akan dipaparkan "
        "di channel confession.",
        reply_markup=reply_markup
    )


# =========================
# BUTTON
# =========================

async def button_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    query = update.callback_query

    await query.answer()

    if query.data == "send_confession":

        context.user_data["waiting_confession"] = True

        await query.message.reply_text(
            "✍️ Sila tulis confession anda sekarang.\n\n"
            "Contoh:\n"
            "\"Kepada seseorang dalam kelas 6R6, "
            "saya sebenarnya...\"\n\n"
            "Taip /cancel jika mahu batalkan."
        )


async def receive_confession(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not context.user_data.get("waiting_confession"):
        return

    confession = update.message.text

    context.user_data["waiting_confession"] = False

    # Terus hantar ke channel/group
    await context.bot.send_message(
        chat_id=CHANNEL_ID,
        text=(
            "💌 <b>CONFESSION</b>\n\n"
            f"{confession}\n\n"
            "━━━━━━━━━━━━━━\n"
            "📩 Hantar confession melalui bot kami @smktsconfessionbot."
        ),
        parse_mode="HTML"
    )

    # Beritahu sender
    await update.message.reply_text(
        "✅ Confession anda telah diterbitkan!"
    )


# =========================
# APPROVE / REJECT
# =========================


    query = update.callback_query

    await query.answer()

    # Security: only admin can approve/reject

    if query.from_user.id != ADMIN_ID:

        await query.answer(
            "❌ Anda bukan admin.",
            show_alert=True
        )

        return

    data = query.data

    if data.startswith("approve_"):

        # Extract confession from admin message

        admin_message = query.message.text

        confession = admin_message.split(
            "📩 CONFESSION BARU\n\n",
            1
        )[1]

        confession = confession.split(
            "\n\n──────────────",
            1
        )[0]

        # Publish to channel

        await context.bot.send_message(
            chat_id=CHANNEL_ID,

            text=(
                "💌 <b>CONFESSION</b>\n\n"
                f"{confession}\n\n"
                "━━━━━━━━━━━━━━\n"
                "📩 Hantar confession melalui bot kami @smktsconfessionbot."
            ),

            parse_mode="HTML"
        )

        await query.edit_message_text(
            admin_message + "\n\n✅ APPROVED"
        )

    elif data.startswith("reject_"):

        await query.edit_message_text(
            query.message.text + "\n\n❌ REJECTED"
        )


# =========================
# /cancel
# =========================

async def cancel(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    context.user_data["waiting_confession"] = False

    await update.message.reply_text(
        "❌ Confession dibatalkan."
    )


def main():

    app = ApplicationBuilder().token(
        BOT_TOKEN
    ).build()

    app.add_handler(
        CommandHandler("start", start)
    )

    app.add_handler(
        CommandHandler("cancel", cancel)
    )

    app.add_handler(
        CallbackQueryHandler(
            button_handler,
            pattern="^send_confession$"
        )
    )

    
    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            receive_confession
        )
    )

    print("🤖 Confession Bot sedang berjalan...")

    app.run_polling()


if __name__ == "__main__":
    main()