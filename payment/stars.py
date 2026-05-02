"""Telegram Stars payment integration."""
import logging
from typing import Optional

from telegram import Bot, LabeledPrice, Update


logger = logging.getLogger(__name__)


class StarsPayment:
    """Handle Telegram Stars payments for photo downloads.
    
    Uses Telegram's built-in Stars currency (XTR) for in-bot payments.
    """
    
    def __init__(self, bot_token: str):
        """Initialize Stars payment handler.
        
        Args:
            bot_token: Telegram bot token.
        """
        self.bot = Bot(token=bot_token)
    
    async def create_invoice(self, chat_id: int, title: str, description: str, 
                           amount: int, payload: str) -> None:
        """Send payment invoice to user.
        
        Args:
            chat_id: User's chat ID.
            title: Invoice title.
            description: Invoice description.
            amount: Number of Stars to charge.
            payload: Internal payment payload (job_id).
        """
        try:
            prices = [LabeledPrice(label=title, amount=amount)]
            
            await self.bot.send_invoice(
                chat_id=chat_id,
                title=title,
                description=description,
                payload=payload,
                provider_token="",  # Empty for Stars
                currency="XTR",     # Telegram Stars
                prices=prices,
            )
            logger.info(f"Invoice sent to {chat_id} for {amount} Stars")
        except Exception as e:
            logger.error(f"Failed to send invoice: {e}")
            raise
    
    def is_successful_payment(self, update: Update) -> bool:
        """Check if update contains successful payment.
        
        Args:
            update: Telegram update object.
            
        Returns:
            True if payment was successful.
        """
        return (
            update.message is not None 
            and update.message.successful_payment is not None
        )
    
    def get_payment_payload(self, update: Update) -> Optional[str]:
        """Get payment payload from successful payment.
        
        Args:
            update: Telegram update.
            
        Returns:
            Payment payload string (job_id) or None.
        """
        if not self.is_successful_payment(update):
            return None
        return update.message.successful_payment.invoice_payload
    
    def get_payment_amount(self, update: Update) -> Optional[int]:
        """Get total payment amount in Stars.
        
        Args:
            update: Telegram update.
            
        Returns:
            Amount in Stars or None.
        """
        if not self.is_successful_payment(update):
            return None
        return update.message.successful_payment.total_amount
