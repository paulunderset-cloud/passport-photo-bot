"""Keyboard layouts for both RU and EN bots."""
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton

from config.formats import COUNTRY_NAMES, DOCUMENT_NAMES, get_available_documents
from bots.i18n import get_text


def main_menu(lang: str) -> ReplyKeyboardMarkup:
    """Main menu keyboard."""
    return ReplyKeyboardMarkup(
        [
            [KeyboardButton(get_text("make_photo", lang)),
             KeyboardButton(get_text("how_it_works", lang))],
        ],
        resize_keyboard=True,
    )


def country_selector(lang: str) -> InlineKeyboardMarkup:
    """Country selection inline keyboard."""
    buttons = []
    for code in ["RU", "US", "EU", "OTHER"]:
        name = COUNTRY_NAMES.get(code, {}).get(lang, code)
        flag = {"RU": "🇷🇺", "US": "🇺🇸", "EU": "🇪🇺", "OTHER": "🌍"}.get(code, "🌍")
        buttons.append([InlineKeyboardButton(
            f"{flag} {name}",
            callback_data=f"country:{code}"
        )])
    return InlineKeyboardMarkup(buttons)


def document_selector(country_code: str, lang: str) -> InlineKeyboardMarkup:
    """Document type selection for a country."""
    buttons = []
    
    if country_code == "OTHER":
        buttons.append([InlineKeyboardButton(
            get_text("done", lang),
            callback_data="doc:passport"
        )])
    else:
        docs = get_available_documents(country_code)
        for doc_fmt in docs:
            doc_name = DOCUMENT_NAMES.get(doc_fmt.document_type, {}).get(lang, doc_fmt.document_name)
            buttons.append([InlineKeyboardButton(
                doc_name,
                callback_data=f"doc:{doc_fmt.document_type}"
            )])
    
    buttons.append([InlineKeyboardButton(
        get_text("back", lang),
        callback_data="back:country"
    )])
    
    return InlineKeyboardMarkup(buttons)


def confirm_format(document_name: str, size: str, flag: str, lang: str) -> InlineKeyboardMarkup:
    """Confirm selected format."""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(
            get_text("continue_btn", lang),
            callback_data="confirm:yes"
        ),
        InlineKeyboardButton(
            get_text("change", lang),
            callback_data="confirm:no"
        )],
    ])


def preview_actions(lang: str) -> InlineKeyboardMarkup:
    """FREE MODE: always shows download buttons immediately."""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(
            get_text("download_photo", lang),
            callback_data="download:photo"
        ),
        InlineKeyboardButton(
            get_text("download_pdf", lang),
            callback_data="download:pdf"
        )],
        [InlineKeyboardButton(
            get_text("retry", lang),
            callback_data="retry:yes"
        )],
    ])


def download_actions(lang: str) -> InlineKeyboardMarkup:
    """Post-processing download actions (free mode)."""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(
            get_text("download_photo", lang),
            callback_data="download:photo"
        ),
        InlineKeyboardButton(
            get_text("download_pdf", lang),
            callback_data="download:pdf"
        )],
        [InlineKeyboardButton(
            get_text("share", lang),
            url="https://t.me/share/url?url=Passport Photo Bot&text=Check out this bot!"
        )],
        [InlineKeyboardButton(
            get_text("retry", lang),
            callback_data="retry:yes"
        )],
    ])


def retry_button(lang: str) -> InlineKeyboardMarkup:
    """Simple retry button."""
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(
            get_text("retry", lang),
            callback_data="retry:yes"
        )],
    ])