"""Entry point for GLOBAL bot (English language)."""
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


def create_global_app() -> Application:
    """Create PTB Application for GLOBAL bot.
    
    Returns:
        Configured PTB Application.
    """
    settings = get_settings()
    
    if not settings.global_bot_token:
        raise ValueError("GLOBAL_BOT_TOKEN not set")
    
    # Initialize services
    storage = Storage(base_dir=settings.storage_dir)
    analytics = Analytics(storage)
    limits = LimitManager(storage, free_previews=settings.free_previews)
    payment = StarsPayment(settings.global_bot_token)
    
    # Create handlers
    handlers = BotHandlers(
        lang="en",
        storage=storage,
        payment=payment,
        limits=limits,
        analytics=analytics,
    )
    
    # Create PTB app
    app = Application.builder().token(settings.global_bot_token).build()
    handlers.register(app)
    
    return app


def main():
    """Run GLOBAL bot with polling."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )
    
    logger.info("Starting GLOBAL bot...")
    
    app = create_global_app()
    
    # Setup signal handlers
    def signal_handler(sig, frame):
        logger.info("Shutting down GLOBAL bot...")
        sys.exit(0)
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    # Run polling
    app.run_polling(allowed_updates=["message", "callback_query"])


if __name__ == "__main__":
    main()
