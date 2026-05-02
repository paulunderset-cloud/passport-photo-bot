"""Entry point for RU bot (Russian language)."""
import asyncio
import logging
import os
import signal
import sys

from telegram.ext import Application

from config.settings import get_settings
from core.storage import Storage
from core.analytics import Analytics
from core.limits import LimitManager
from payment.stars import StarsPayment
from bots.handlers import BotHandlers

logger = logging.getLogger(__name__)


def create_ru_app() -> Application:
    """Create PTB Application for RU bot.
    
    Returns:
        Configured PTB Application.
    """
    settings = get_settings()
    
    if not settings.ru_bot_token:
        raise ValueError("RU_BOT_TOKEN not set")
    
    # Initialize services
    storage = Storage(base_dir=settings.storage_dir)
    analytics = Analytics(storage)
    limits = LimitManager(storage, free_previews=settings.free_previews)
    payment = StarsPayment(settings.ru_bot_token)
    
    # Create handlers
    handlers = BotHandlers(
        lang="ru",
        storage=storage,
        payment=payment,
        limits=limits,
        analytics=analytics,
    )
    
    # Create PTB app
    app = Application.builder().token(settings.ru_bot_token).build()
    handlers.register(app)
    
    return app


def main():
    """Run RU bot with polling."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    
    logger.info("Starting RU bot...")
    
    app = create_ru_app()
    
    # Setup signal handlers for graceful shutdown
    def signal_handler(sig, frame):
        logger.info("Shutting down RU bot...")
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Run polling
    app.run_polling(allowed_updates=["message", "callback_query"])


if __name__ == "__main__":
    main()
