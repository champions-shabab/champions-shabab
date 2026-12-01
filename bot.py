import logging
import json
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes, ConversationHandler
)

# ================== الإعدادات (جاهزة) ==================
BOT_TOKEN = "9277215488:AAFP_NMkHcse6chxDDjgLY3ADOSsO93QOvQ"
ADMIN_ID = 5285419332
WEBAPP_URL = "https://your-domain.com/index.html"  # ← غيّرها لاحقاً بعد رفع index.html
DATA_FILE = "league_data.json"

logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ================== البيانات الافتراضية ==================
DEFAULT_LEAGUE = {
    "name": "CHAMPIONS SHABAB LEAGUE",
    "stadium": "ملعب بازر 🏟️",
    "teams": {
        "united": {
            "name": "يونايتد الفجوج",
            "logo": "U",
            "color": "#dc2626",
            "played": 0, "won": 0, "drawn": 0, "lost": 0,
            "gf": 0, "ga": 0, "points": 0
        },
        "legends": {
            "name": "أساطير الفجوج",
            "logo": "L",
            "color": "#1e40af",
            "played": 0, "won": 0, "drawn": 0, "lost": 0,
            "gf": 0, "ga": 0, "points": 0
        }
    },
    "matches": []
}

# ================== حفظ وتحميل ==================
def load_league():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"خطأ تحميل: {e}")
    return json.loads(json.dumps(DEFAULT_LEAGUE))

def save_league(league):
    try:
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(league, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        logger.error(f"خطأ حفظ: {e}")
        return False

LEAGUE = load_league()

# ================== حالات المحادثة ==================
ASK_RESULT = range(1)

# ================== /start ==================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("📊 الترتيب", callback_data="standings"),
         InlineKeyboardButton("⚽ المباريات", callback_data="matches")],
        [InlineKeyboardButton("🏟️ ملعب بازر", callback_data="stadium"),
         InlineKeyboardButton("ℹ️ معلومات", callback_data="info")],
    ]

    if update.effective_user.id == ADMIN_ID:
        keyboard.append([InlineKeyboardButton("⚙️ لوحة الإدارة", callback_data="admin")])

    text = (
        "🏆 *CHAMPIONS SHABAB LEAGUE*\n\n"
        "⚽ الفرق المشاركة:\n"
        "• 🔴 يونايتد الفجوج\n"
        "• 🔵 أساطير الفجوج\n\n"
        "🏟️ *الملعب:* ملعب بازر\n\n"
        "👇 اختر من القائمة:"
    )

    await update.message.reply_text(
        text,
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

# ================== بناء نص الترتيب ==================
def build_standings_text():
    t = LEAGUE["teams"]
    teams_list = sorted(
        [("united", t["united"]), ("legends", t["legends"])],
        key=lambda x: (x[1]["points"], x[1]["gf"] - x[1]["ga"]),
        reverse=True
    )
    text = "🏆 *ترتيب CHAMPIONS SHABAB LEAGUE*\n\n"
    medals = ["🥇", "🥈"]
    for i, (key, team) in enumerate(teams_list):
        medal = medals[i] if i < len(medals) else f"{i+1}."
        diff = team["gf"] - team["ga"]
        text += (
            f"{medal} *{team['name']}*\n"
            f"   📊 لعب: {team['played']} | ف: {team['won']} | "
            f"ت: {team['drawn']} | خ: {team['lost']}\n"
            f"   ⚽ له: {team['gf']} | عليه: {team['ga']} | "
            f"الفارق: {diff:+d}\n"
            f"   💯 *النقاط: {team['points']}*\n\n"
        )
    text += "🏟️ ملعب بازر"
    return text

# ================== بناء نص المباريات ==================
def build_matches_text():
    if not LEAGUE["matches"]:
        return "⚽ *المباريات*\n\n📅 لا توجد مباريات مسجلة بعد"
    text = "⚽ *نتائج المباريات:*\n\n"
    for i, m in enumerate(LEAGUE["matches"], 1):
        text += f"{i}. {m['home']} *{m['hs']}-{m['as']}* {m['away']}\n"
    return text

# ================== معالج الأزرار ==================
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data

    if data == "standings":
        await query.edit_message_text(
            build_standings_text(),
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔙 رجوع", callback_data="back")
            ]]),
            parse_mode="Markdown"
        )

    elif data == "matches":
        await query.edit_message_text(
            build_matches_text(),
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔙 رجوع", callback_data="back")
            ]]),
            parse_mode="Markdown"
        )

    elif data == "stadium":
        await query.edit_message_text(
            "🏟️ *ملعب بازر*\n\n"
            "📍 الموقع: الفجوج\n"
            "🌱 الأرضية: عشب طبيعي\n\n"
            "🏆 يستضيف مباريات:\n"
            "CHAMPIONS SHABAB LEAGUE",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔙 رجوع", callback_data="back")
            ]]),
            parse_mode="Markdown"
        )

    elif data == "info":
        await query.edit_message_text(
            "ℹ️ *عن الدوري*\n\n"
            "🏆 *CHAMPIONS SHABAB LEAGUE*\n"
            "دوري يجمع فريقين من الفجوج\n\n"
            "⚽ *الفرق:*\n"
            "• يونايتد الفجوج\n"
            "• أساطير الفجوج\n\n"
            "🏟️ *الملعب:* ملعب بازر\n\n"
            "📊 *نظام النقاط:*\n"
            "• فوز = 3 نقاط\n"
            "• تعادل = 1 نقطة\n"
            "• خسارة = 0",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔙 رجوع", callback_data="back")
            ]]),
            parse_mode="Markdown"
        )

    elif data == "back":
        keyboard = [
            [InlineKeyboardButton("📊 الترتيب", callback_data="standings"),
             InlineKeyboardButton("⚽ المباريات", callback_data="matches")],
            [InlineKeyboardButton("🏟️ ملعب بازر", callback_data="stadium"),
             InlineKeyboardButton("ℹ️ معلومات", callback_data="info")],
        ]
        if query.from_user.id == ADMIN_ID:
            keyboard.append([InlineKeyboardButton("⚙️ لوحة الإدارة", callback_data="admin")])

        await query.edit_message_text(
            "🏆 *CHAMPIONS SHABAB LEAGUE*\n\n👇 اختر من القائمة:",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )

    elif data == "admin":
        if query.from_user.id != ADMIN_ID:
            await query.answer("⛔ غير مصرح لك", show_alert=True)
            return

        await query.edit_message_text(
            "⚙️ *لوحة الإدارة*\n\n"
            "اختر العملية:",
            reply_markup=InlineKeyboardMarkup([
                [InlineKeyboardButton("➕ تسجيل نتيجة", callback_data="add_result")],
                [InlineKeyboardButton("🔄 إعادة تعيين الدوري", callback_data="reset_league")],
                [InlineKeyboardButton("🔙 رجوع", callback_data="back")]
            ]),
            parse_mode="Markdown"
        )

    elif data == "reset_league":
        if query.from_user.id != ADMIN_ID:
            await query.answer("⛔ غير مصرح", show_alert=True)
            return

        global LEAGUE
        LEAGUE = json.loads(json.dumps(DEFAULT_LEAGUE))
        save_league(LEAGUE)

        await query.edit_message_text(
            "✅ *تم إعادة تعيين الدوري*\n\n"
            "كل النتائج والإحصائيات صُفّرت.",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🔙 رجوع", callback_data="back")
            ]]),
            parse_mode="Markdown"
        )

    elif data == "add_result":
        if query.from_user.id != ADMIN_ID:
            await query.answer("⛔ غير مصرح", show_alert=True)
            return

        await query.edit_message_text(
            "➕ *تسجيل نتيجة جديدة*\n\n"
            "أرسل النتيجة بهذا الشكل:\n\n"
            "`2 - 1`\n\n"
            "(الرقم الأول = يونايتد، الثاني = أساطير)\n\n"
            "❌ للإلغاء: /cancel",
            parse_mode="Markdown"
        )
        return ASK_RESULT

# ================== استقبال النتيجة ==================
async def receive_result(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return ConversationHandler.END

    text = update.message.text.strip().replace("–", "-").replace("—", "-")

    try:
        parts = [p.strip() for p in text.split("-") if p.strip()]
        if len(parts) != 2:
            raise ValueError("تنسيق خاطئ")

        hs = int(parts[0])
        as_ = int(parts[1])

        if hs < 0 or as_ < 0 or hs > 20 or as_ > 20:
            raise ValueError("نتيجة غير معقولة")

        # تحديث
        t = LEAGUE["teams"]
        home = t["united"]
        away = t["legends"]

        home["played"] += 1
        away["played"] += 1
        home["gf"] += hs
        home["ga"] += as_
        away["gf"] += as_
        away["ga"] += hs

        if hs > as_:
            home["won"] += 1
            home["points"] += 3
            away["lost"] += 1
        elif hs < as_:
            away["won"] += 1
            away["points"] += 3
            home["lost"] += 1
        else:
            home["drawn"] += 1
            away["drawn"] += 1
            home["points"] += 1
            away["points"] += 1

        LEAGUE["matches"].append({
            "home": home["name"],
            "away": away["name"],
            "hs": hs,
            "as": as_
        })

        save_league(LEAGUE)

        await update.message.reply_text(
            f"✅ *تم تسجيل النتيجة*\n\n"
            f"⚽ {home['name']} *{hs}-{as_}* {away['name']}\n\n"
            f"📊 الترتيب بعد المباراة:\n"
            f"• {home['name']}: *{home['points']}* نقطة\n"
            f"• {away['name']}: *{away['points']}* نقطة",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("📊 عرض الترتيب", callback_data="standings"),
                InlineKeyboardButton("⚽ المباريات", callback_data="matches")
            ]]),
            parse_mode="Markdown"
        )

        return ConversationHandler.END

    except Exception as e:
        logger.error(f"خطأ: {e}")
        await update.message.reply_text(
            "❌ *تنسيق غير صحيح*\n\n"
            "أرسل بهذا الشكل:\n`2 - 1`\n\n"
            "أو للإلغاء: /cancel",
            parse_mode="Markdown"
        )
        return ASK_RESULT

# ================== /cancel ==================
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ تم الإلغاء.")
    return ConversationHandler.END

# ================== /addresult ==================
async def addresult_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ هذا الأمر للمشرف فقط.")
        return ConversationHandler.END

    await update.message.reply_text(
        "➕ *تسجيل نتيجة*\n\n"
        "أرسل النتيجة:\n"
        "`2 - 1`\n\n"
        "(يونايتد - أساطير)\n\n"
        "❌ للإلغاء: /cancel",
        parse_mode="Markdown"
    )
    return ASK_RESULT

# ================== /reset ==================
async def reset_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ هذا الأمر للمشرف فقط.")
        return

    global LEAGUE
    LEAGUE = json.loads(json.dumps(DEFAULT_LEAGUE))
    save_league(LEAGUE)

    await update.message.reply_text(
        "✅ *تم إعادة تعيين الدوري*\n\n"
        "كل النتائج صُفّرت.",
        parse_mode="Markdown"
    )

# ================== /myid ==================
async def myid_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    await update.message.reply_text(
        f"🆔 *ID الخاص بك:*\n`{uid}`",
        parse_mode="Markdown"
    )

# ================== /stats ==================
async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        await update.message.reply_text("⛔ للمشرف فقط.")
        return

    total_matches = len(LEAGUE["matches"])
    text = (
        f"📊 *إحصائيات البوت*\n\n"
        f"⚽ عدد المباريات المسجلة: *{total_matches}*\n\n"
        f"🏆 *الفرق:*\n"
    )
    for key, team in LEAGUE["teams"].items():
        text += f"• {team['name']}: {team['points']} نقطة\n"

    await update.message.reply_text(text, parse_mode="Markdown")

# ================== التشغيل ==================
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[
            CommandHandler("addresult", addresult_command),
            CallbackQueryHandler(button_handler, pattern="^add_result$")
        ],
        states={
            ASK_RESULT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, receive_result)
            ]
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        per_message=False
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("addresult", addresult_command))
    app.add_handler(CommandHandler("reset", reset_command))
    app.add_handler(CommandHandler("myid", myid_command))
    app.add_handler(CommandHandler("stats", stats_command))
    app.add_handler(conv_handler)
    app.add_handler(CallbackQueryHandler(button_handler))

    print("✅ CHAMPIONS SHABAB LEAGUE Bot يعمل...")
    logger.info("البوت بدأ التشغيل")
    app.run_polling()

if __name__ == "__main__":
    main()
