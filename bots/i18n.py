"""Internationalization - all texts for RU and EN bots."""
from typing import Dict, Optional


# Country flag emojis
COUNTRY_FLAGS: Dict[str, str] = {
    "RU": "🇷🇺",
    "US": "🇺🇸",
    "EU": "🇪🇺",
    "OTHER": "🌍",
}

# All bot texts
TEXTS: Dict[str, Dict[str, str]] = {
    "start": {
        "ru": "📸 *Фото на документы за 1 минуту*\n\nНичего настраивать не нужно.\nПросто отправьте фото — я всё сделаю.",
        "en": "📸 *Passport Photo in 60 seconds*\n\nNo setup needed.\nJust send a photo — I'll do the rest.",
    },
    "instruction": {
        "ru": "📸 *Как сфотографироваться:*\n\n• Встаньте лицом к источнику света\n• Смотрите прямо в камеру\n• Лицо должно быть хорошо освещено\n• Без очков и головных уборов\n• Нейтральное выражение лица\n\nОтправьте фото — всё остальное сделаем мы ✨",
        "en": "📸 *How to take a photo:*\n\n• Face the light source\n• Look straight at the camera\n• Face should be well lit\n• No glasses or headwear\n• Neutral expression\n\nSend a photo — we'll do the rest ✨",
    },
    "select_country": {
        "ru": "🌍 Выберите страну:",
        "en": "🌍 Select country:",
    },
    "select_document": {
        "ru": "📄 Выберите тип документа:",
        "en": "📄 Select document type:",
    },
    "confirm": {
        "ru": "✅ Будет сделано фото для:\n\n{flag} *{document}*\n📏 Размер: {size}",
        "en": "✅ Will create photo for:\n\n{flag} *{document}*\n📏 Size: {size}",
    },
    "ask_photo": {
        "ru": "📤 Отправьте фото, где хорошо видно ваше лицо.\n\n(прямо в камеру, без очков)",
        "en": "📤 Send a photo with your face clearly visible.\n\n(straight to camera, no glasses)",
    },
    "processing": {
        "ru": "⏳ *Обрабатываю фото…*\n\nЭто займёт до 60 секунд ⏱",
        "en": "⏳ *Processing your photo…*\n\nThis will take up to 60 seconds ⏱",
    },
    "preview_ready": {
        "ru": "✅ *Готово!*\n\nФото соответствует требованиям.\n\n⭐ Уберите водяной знак, чтобы скачать фото в высоком качестве + PDF для печати.",
        "en": "✅ *Done!*\n\nPhoto meets requirements.\n\n⭐ Remove the watermark to download the high-quality photo + print PDF.",
    },
    "error_no_face": {
        "ru": "❌ *Не удалось обнаружить лицо*\n\nПопробуйте:\n• Лучшее освещение\n• Лицо крупным планом\n• Смотрите прямо в камеру\n• Уберите очки и головные уборы",
        "en": "❌ *Could not detect face*\n\nTry:\n• Better lighting\n• Closer face shot\n• Look straight at the camera\n• Remove glasses and headwear",
    },
    "error_generic": {
        "ru": "❌ *Произошла ошибка при обработке*\n\nПопробуйте другое фото или повторите позже.",
        "en": "❌ *Processing error*\n\nPlease try another photo or retry later.",
    },
    "error_quality": {
        "ru": "⚠️ *Фото может не подойти*\n\n{reason}\n\nПопробуйте сделать фото лучше.",
        "en": "⚠️ *Photo may not be suitable*\n\n{reason}\n\nPlease try to take a better photo.",
    },
    "payment_title": {
        "ru": "Фото на документы",
        "en": "Passport Photo",
    },
    "payment_desc": {
        "ru": "Скачивание фото без водяного знака + PDF для печати",
        "en": "Download photo without watermark + print-ready PDF",
    },
    "success_paid": {
        "ru": "🎉 *Оплата прошла успешно!*\n\nТеперь вы можете скачать:\n• 📥 Готовое фото\n• 🖨 PDF для печати (10×15 см)",
        "en": "🎉 *Payment successful!*\n\nYou can now download:\n• 📥 Your photo\n• 🖨 Print PDF (10×15 cm)",
    },
    "limit_reached": {
        "ru": "❌ *Бесплатное превью использовано*\n\nЧтобы продолжить, оплатите Stars.\nЭто разовая оплата — переделки бесплатны.",
        "en": "❌ *Free preview used*\n\nTo continue, please pay with Stars.\nOne-time payment — retakes are free.",
    },
    "make_photo": {
        "ru": "📄 Сделать фото",
        "en": "📄 Create photo",
    },
    "how_it_works": {
        "ru": "ℹ️ Инструкция",
        "en": "ℹ️ How it works",
    },
    "remove_watermark": {
        "ru": "⭐ Убрать водяной знак",
        "en": "⭐ Remove watermark",
    },
    "download_photo": {
        "ru": "📥 Скачать фото",
        "en": "📥 Download photo",
    },
    "download_pdf": {
        "ru": "🖨 Скачать PDF",
        "en": "🖨 Download PDF",
    },
    "retry": {
        "ru": "🔁 Переделать",
        "en": "🔁 Retake",
    },
    "share": {
        "ru": "📤 Отправить другу",
        "en": "📤 Share with friend",
    },
    "back": {
        "ru": "◀️ Назад",
        "en": "◀️ Back",
    },
    "done": {
        "ru": "✅ Готово",
        "en": "✅ Done",
    },
    "continue_btn": {
        "ru": "✅ Продолжить",
        "en": "✅ Continue",
    },
    "change": {
        "ru": "🔁 Изменить",
        "en": "🔁 Change",
    },
    "invalid_photo": {
        "ru": "❌ Пожалуйста, отправьте фото (не файл).",
        "en": "❌ Please send a photo (not a file).",
    },
    "help_text": {
        "ru": "*Passport Photo Bot* — фото на документы за минуту.\n\n1. Выберите страну и документ\n2. Отправьте обычное фото\n3. Получите готовое фото + PDF\n\nВсе фото хранятся ≤ 24 часов и автоматически удаляются.",
        "en": "*Passport Photo Bot* — passport photos in 60 seconds.\n\n1. Select country and document\n2. Send a regular photo\n3. Get your photo + PDF\n\nAll photos are stored ≤ 24 hours and auto-deleted.",
    },
}


def get_text(key: str, lang: str, **kwargs) -> str:
    """Get translated text by key.
    
    Args:
        key: Text key from TEXTS dict.
        lang: Language code ("ru" or "en").
        **kwargs: Format string placeholders.
        
    Returns:
        Localized and formatted string.
    """
    lang = lang if lang in ("ru", "en") else "en"
    text = TEXTS.get(key, {}).get(lang, key)
    if kwargs:
        try:
            text = text.format(**kwargs)
        except KeyError:
            pass
    return text


def get_flag(country_code: str) -> str:
    """Get flag emoji for country code.
    
    Args:
        country_code: Country code (RU, US, EU, etc.)
        
    Returns:
        Flag emoji string.
    """
    return COUNTRY_FLAGS.get(country_code.upper(), "🌍")
