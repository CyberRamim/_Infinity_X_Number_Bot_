import asyncio
import logging
from typing import Dict, Any, Optional
from telegram import InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes
from telegram.error import TelegramError, BadRequest
from config import (
    DEFAULT_2FA_EXPIRY_SECONDS,
    COUNTDOWN_INTERVAL_SECONDS
)

logger = logging.getLogger("TwoFA_Engine")

class TwoFAEngine:
    """
    =============================================================================
    MASTER 2FA TOTP & LIVE COUNTDOWN TIMER ENGINE
    Handles Real-Time Asynchronous Dynamic Message & Inline Button Updates.
    Supports Live Expiry Countdown, Token Validation, and Dynamic Text Animations.
    =============================================================================
    """

    def __init__(self):
        self.active_sessions: Dict[str, Dict[str, Any]] = {}

    def create_2fa_session(
        self, 
        user_id: int, 
        secret_token: str, 
        totp_code: str, 
        expiry_seconds: int = DEFAULT_2FA_EXPIRY_SECONDS
    ) -> Dict[str, Any]:
        """
        Registers a new active 2FA timer session for a user.
        """
        session_data = {
            "user_id": user_id,
            "secret_token": secret_token,
            "totp_code": totp_code,
            "expiry_seconds": expiry_seconds,
            "remaining_seconds": expiry_seconds,
            "is_expired": False,
            "task": None
        }
        self.active_sessions[secret_token] = session_data
        logger.info(f"🛡️ Created 2FA Session for User: {user_id} | Token: {secret_token}")
        return session_data

    async def start_live_countdown(
        self, 
        chat_id: int, 
        message_id: int, 
        secret_token: str, 
        context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """
        Spawns dynamic live countdown updater task (30s -> 25s -> 20s -> Expired).
        """
        session = self.active_sessions.get(secret_token)
        if not session:
            logger.error(f"❌ Cannot start countdown: Token {secret_token} not found.")
            return

        # Cancel any existing task for the same token
        if session.get("task") and not session["task"].done():
            session["task"].cancel()

        task = asyncio.create_task(
            self._countdown_loop(chat_id, message_id, secret_token, context)
        )
        session["task"] = task

    async def _countdown_loop(
        self, 
        chat_id: int, 
        message_id: int, 
        secret_token: str, 
        context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """
        Internal asynchronous loop that updates Telegram message markup every N seconds.
        """
        session = self.active_sessions.get(secret_token)
        if not session:
            return

        remaining = session["expiry_seconds"]

        try:
            while remaining > 0:
                await asyncio.sleep(COUNTDOWN_INTERVAL_SECONDS)
                remaining -= COUNTDOWN_INTERVAL_SECONDS
                session["remaining_seconds"] = max(0, remaining)

                # Generate updated UI components
                text = self._build_2fa_text(session["totp_code"], session["remaining_seconds"])
                markup = self._build_2fa_keyboard(session["remaining_seconds"], secret_token)

                try:
                    await context.bot.edit_message_text(
                        chat_id=chat_id,
                        message_id=message_id,
                        text=text,
                        reply_markup=markup,
                        parse_mode="HTML"
                    )
                except BadRequest as e:
                    if "message is not modified" in str(e).lower():
                        pass
                    elif "message to edit not found" in str(e).lower():
                        logger.warning(f"⚠️ 2FA Message deleted by user ID: {session['user_id']}")
                        break
                    else:
                        logger.error(f"❌ Telegram Edit Error in 2FA Loop: {e}")
                except TelegramError as e:
                    logger.error(f"❌ Telegram API Error during 2FA update: {e}")

            # Mark session as expired
            session["is_expired"] = True
            session["remaining_seconds"] = 0
            
            # Final Expired Message State
            final_text = self._build_expired_text(session["totp_code"])
            final_markup = self._build_expired_keyboard()

            try:
                await context.bot.edit_message_text(
                    chat_id=chat_id,
                    message_id=message_id,
                    text=final_text,
                    reply_markup=final_markup,
                    parse_mode="HTML"
                )
            except Exception as e:
                logger.error(f"❌ Failed to set 2FA expired state: {e}")

        except asyncio.CancelledError:
            logger.info(f"🛑 2FA Countdown Task canceled for token: {secret_token}")
        finally:
            # Clean up active session tracking
            if secret_token in self.active_sessions:
                del self.active_sessions[secret_token]

    # =========================================================================
    # 🎨 DYNAMIC UI TEXT & KEYBOARD BUILDERS
    # =========================================================================
    def _build_2fa_text(self, totp_code: str, remaining_seconds: int) -> str:
        """Constructs clean 2FA text without unnecessary bloated headers."""
        return (
            "🛡️ <b>Two-Factor Authentication (2FA)</b>\n\n"
            f"🔑 <b>2FA Code:</b> <code>{totp_code}</code>\n\n"
            f"⏳ <b>Expires In:</b> <code>{remaining_seconds}s</code>\n"
            "<i>Code refreshes automatically. Click button below to copy.</i>"
        )

    def _build_expired_text(self, totp_code: str) -> str:
        """Constructs clean expired state text."""
        return (
            "🛡️ <b>Two-Factor Authentication (2FA)</b>\n\n"
            f"🔑 <b>2FA Code:</b> <code>{totp_code}</code>\n\n"
            "❌ <b>STATUS: CODE EXPIRED!</b>\n"
            "<i>Please generate a new code from the main menu.</i>"
        )

    def _build_2fa_keyboard(self, remaining_seconds: int, token: str) -> InlineKeyboardMarkup:
        """Generates dynamic countdown inline keyboard."""
        buttons = [
            [
                InlineKeyboardButton(f"⏳ Live Timer: {remaining_seconds}s", callback_data="noop")
            ],
            [
                InlineKeyboardButton("📋 Copy 2FA Code", callback_data=f"copy_2fa_{token}")
            ],
            [
                InlineKeyboardButton("🔙 Main Menu", callback_data="nav_main_menu")
            ]
        ]
        return InlineKeyboardMarkup(buttons)

    def _build_expired_keyboard(self) -> InlineKeyboardMarkup:
        """Generates inline keyboard for expired state."""
        buttons = [
            [
                InlineKeyboardButton("❌ Code Expired", callback_data="noop")
            ],
            [
                InlineKeyboardButton("🔙 Back to Main Menu", callback_data="nav_main_menu")
            ]
        ]
        return InlineKeyboardMarkup(buttons)

# Export Singleton Instance
two_fa_engine = TwoFAEngine()
