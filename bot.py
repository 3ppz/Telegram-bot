import telebot
from telebot import types
from yt_dlp import YoutubeDL
import os

# التوكن الخاص بك
TOKEN = '6171144221:AAFUM6i1Q9bjjl1kNFwf-o6CyKD8Qdo8V70'
bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "🚀 أهلاً بك! أرسل لي الرابط وسأقوم بتحميل الفيديو والصوت مع الأزرار.")

@bot.message_handler(func=lambda m: True)
def download_all(message):
    url = message.text
    if "http" in url:
        sent_msg = bot.reply_to(message, "⏳ جاري استخراج البيانات...")
        try:
            # إعدادات تحميل الفيديو (مع جلب اسم الموقع)
            ydl_opts_video = {'format': 'best', 'outtmpl': 'video.mp4', 'quiet': True}

            # إعدادات تحميل الصوت (تتطلب وجود ffmpeg)
            ydl_opts_audio = {
                'format': 'bestaudio/best',
                'outtmpl': 'audio.mp3',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
                'quiet': True
            }

            with YoutubeDL(ydl_opts_video) as ydl:
                info = ydl.extract_info(url, download=True)
                site_name = info.get('extractor_key', 'Video') # يظهر لك Tiktok أو Instagram

            with YoutubeDL(ydl_opts_audio) as ydl:
                ydl.download([url])

            # إنشاء الأزرار الشفافة كما في الصورة
            markup = types.InlineKeyboardMarkup(row_width=1)
            btn1 = types.InlineKeyboardButton("🎵 FindMusic Spotify", url="https://t.me/SaveOffBot")
            btn2 = types.InlineKeyboardButton("🛑 YouTube download bot", url="https://t.me/SaveOffBot")
            markup.add(btn1, btn2)

            # 1. إرسال الفيديو مع اسم الموقع (Tiktok مثلاً)
            with open('video.mp4', 'rb') as v:
                bot.send_video(
                    message.chat.id,
                    v,
                    caption=f"**{site_name}**\n\nVia @{bot.get_me().username}",
                    parse_mode='Markdown',
                    reply_markup=markup
                )

            # 2. إرسال الملف الصوتي (MP3)
            if os.path.exists('audio.mp3'):
                with open('audio.mp3', 'rb') as a:
                    bot.send_audio(message.chat.id, a, caption=f"Via @{bot.get_me().username}")

            # حذف الملفات بعد الإرسال
            os.remove('video.mp4')
            if os.path.exists('audio.mp3'): os.remove('audio.mp3')
            bot.delete_message(message.chat.id, sent_msg.message_id)

        except Exception as e:
            bot.edit_message_text(f"❌ حدث خطأ، تأكد من الرابط.", message.chat.id, sent_msg.message_id)
    else:
        bot.reply_to(message, "⚠️ يرجى إرسال رابط صحيح.")

if __name__ == "__main__":
    bot.remove_webhook()
    bot.polling(none_stop=True)
