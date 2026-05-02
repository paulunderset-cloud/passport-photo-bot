import traceback
from telegram import Update
from telegram.ext import ContextTypes
from PIL import Image
import io

from engine.photo_processor import PhotoProcessor
from config.formats import get_format

processor = PhotoProcessor()


def get_default_format():
    return get_format("EU", "passport")


class BotHandlers:
    def __init__(self):
        self.processor = processor

    async def handle_photo(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        try:
            photo = update.message.photo[-1]
            file = await context.bot.get_file(photo.file_id)

            img_bytes = await file.download_as_bytearray()
            image = Image.open(io.BytesIO(img_bytes))

            fmt = get_default_format()

            result = self.processor.process(image, fmt)

            if not result["success"]:
                await update.message.reply_text(f"❌ Ошибка: {result['error']}")
                return

            output = io.BytesIO()
            result["final_image"].save(output, format="JPEG")
            output.seek(0)

            await update.message.reply_photo(photo=output)

        except Exception as e:
            print("\n🔥🔥🔥 HANDLER ERROR 🔥🔥🔥")
            print(e)
            traceback.print_exc()

            await update.message.reply_text("❌ Ошибка при обработке")