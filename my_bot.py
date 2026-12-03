import os
import requests
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes

# --- تنظیمات ---
TELEGRAM_TOKEN = "9215421651:AAGspQeVMykJ-hssXMTa4_fOu9VS8O_QdXE"
EITAAYAR_TOKEN = "bot401838:72d4453a-e3cd-4e95-bfc2-e8643f50f605"
EITAA_CHANNEL_ID = 11312705

# تابع ارسال به ایتا (چه متن، چه فایل)
def send_to_eitaa(text=None, file_path=None, file_type=None):
    base_url = f"https://eitaayar.ir/api/{EITAAYAR_TOKEN}"
    
    try:
        if file_path: # اگر فایل بود
            url = f"{base_url}/send{file_type}" 
            with open(file_path, 'rb') as f:
                files = {'file': f}
                data = {'chat_id': EITAA_CHANNEL_ID, 'caption': text or ''}
                response = requests.post(url, data=data, files=files, timeout=30)
        else: # اگر فقط متن بود
            url = f"{base_url}/sendMessage"
            payload = {'chat_id': EITAA_CHANNEL_ID, 'text': text}
            response = requests.post(url, data=payload, timeout=15)
            
        return response.json()
    except Exception as e:
        return {"ok": False, "error": str(e)}

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    msg = update.message
    if not msg:
        return
        
    text = msg.text or msg.caption or ""
    
    # ۱. اگر پیام متنی بود
    if msg.text:
        result = send_to_eitaa(text=text)
        if result.get("ok"):
            await msg.reply_text("✅ متن به ایتا فرستاده شد.")
        else:
            await msg.reply_text(f"❌ خطا: {result}")
            
    # ۲. اگر عکس بود
    elif msg.photo:
        photo_file = await msg.photo[-1].get_file()
        await photo_file.download_to_drive("temp_photo.jpg")
        result = send_to_eitaa(text=text, file_path="temp_photo.jpg", file_type="Photo")
        if result.get("ok"):
            await msg.reply_text("✅ عکس به ایتا فرستاده شد.")
        else:
            await msg.reply_text(f"❌ خطا: {result}")
            
    # ۳. اگر ویدیو بود
    elif msg.video:
        video_file = await msg.video.get_file()
        await video_file.download_to_drive("temp_video.mp4")
        result = send_to_eitaa(text=text, file_path="temp_video.mp4", file_type="Video")
        if result.get("ok"):
            await msg.reply_text("✅ ویدیو به ایتا فرستاده شد.")
        else:
            await msg.reply_text(f"❌ خطا: {result}")
            
    # ۴. اگر فایل (Document) بود
    elif msg.document:
        doc_file = await msg.document.get_file()
        file_name = msg.document.file_name or "temp_file"
        await doc_file.download_to_drive(file_name)
        result = send_to_eitaa(text=text, file_path=file_name, file_type="File")
        if result.get("ok"):
            await msg.reply_text("✅ فایل به ایتا فرستاده شد.")
        else:
            await msg.reply_text(f"❌ خطا: {result}")

def main() -> None:
    application = Application.builder().token(TELEGRAM_TOKEN).build()
    application.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, handle_message))
    application.run_polling()

if __name__ == "__main__":
    main()