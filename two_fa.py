import asyncio
import logging
from typing import Dict, Any, Optional
from telegram import InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes
from telegram.error import TelegramError, BadRequest, RetryAfter

from config import (
    DEFAULT_2FA_EXPIRY_SECONDS,
    COUNTDOWN_INTERVAL_SECONDS
)

logger = logging.getLogger("TwoFA_Engine")

class TwoFAEngine:
    """
    =============================================================================
    🚀 MASTER ULTRA-PREMIUM 2FA TOTP & REAL-TIME TIMER ENGINE
    Handles Real-Time Asynchronous Dynamic Message & Inline Button Updates.
    Supports Live Expiry Countdown, Token Validation, Refreshing & Dynamic Text Animations.
    Fully optimized for high-performance session state tracking without memory leaks.
    =============================================================================
    """

    def __init__(self):
        # In-memory session tracking for active 2FA sessions
        self.active_sessions: Dict[str, Dict[str, Any]] = {}

    def create_2fa_session(
        self, 
        user_id: int, 
        secret_token: str, 
        totp_code: str, 
        expiry_seconds: int = DEFAULT_2FA_EXPIRY_SECONDS
    ) -> Dict[str, Any]:
        """
        Registers a new active 2FA timer session for a user with safe parameters.
        """
        session_data = {
            "user_id": int(user_id),
            "secret_token": str(secret_token),
            "totp_code": str(totp_code),
            "expiry_seconds": int(expiry_seconds),
            "remaining_seconds": int(expiry_seconds),
            "is_expired": False,
            "task": None
        }
        self.active_sessions[str(secret_token)] = session_data
        logger.info(f"🛡️ Registered Premium 2FA Session for User: {user_id} | Token: {secret_token}")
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
        token_key = str(secret_token)
        session = self.active_sessions.get(token_key)
        if not session:
            logger.error(f"❌ Cannot start countdown: Token {token_key} not found.")
            return

        # Cancel any existing running task for the same token to prevent memory overlap
        if session.get("task") and not session["task"].done():
            try:
                session["task"].cancel()
            except Exception as e:
                logger.warning(f"⚠️ Error canceling existing task for token {token_key}: {e}")

        task = asyncio.create_task(
            self._countdown_loop(chat_id, message_id, token_key, context)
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
        Internal asynchronous loop that updates Telegram message markup dynamically.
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
                    err_msg = str(e).lower()
                    if "message is not modified" in err_msg:
                        pass
                    elif "message to edit not found" in err_msg or "message_id_invalid" in err_msg:
                        logger.warning(f"⚠️ 2FA Message deleted by user ID: {session['user_id']}")
                        break
                    else:
                        logger.error(f"❌ Telegram Edit Error in 2FA Loop: {e}")
                except RetryAfter as ra:
                    logger.warning(f"⚠️ Rate limited in 2FA loop. Sleeping for {ra.retry_after}s")
                    await asyncio.sleep(ra.retry_after)
                except TelegramError as e:
                    logger.error(f"❌ Telegram API Error during 2FA update: {e}")

            # Mark session as expired
            session["is_expired"] = True
            session["remaining_seconds"] = 0
            
            # Final Expired Message State Rendering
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
        except Exception as general_err:
            logger.error(f"❌ Unexpected error in 2FA countdown loop: {general_err}")
        finally:
            # Clean up active session tracking safely to avoid memory leaks
            if secret_token in self.active_sessions:
                del self.active_sessions[secret_token]

    # =========================================================================
    # 🎨 DYNAMIC UI TEXT & KEYBOARD BUILDERS
    # =========================================================================
    def _build_2fa_text(self, totp_code: str, remaining_seconds: int) -> str:
        """Constructs clean 2FA text with high-speed dynamic status animations."""
        return (
            "🛡️ <b>PREMIUM TWO-FACTOR AUTHENTICATION (2FA) ⚡</b>\n\n"
            f"🔑 <b>Security TOTP Code:</b> <code>{totp_code}</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"⏳ <b>Live Expiry Timer:</b> <code>{remaining_seconds}s</code> ⏱️\n"
            f"📡 <b>Status:</b> <code>LIVE & ACTIVE 🟢</code>\n\n"
            "<i>💡 Code updates in real-time. Tap the button below to instantly copy!</i>"
        )

    def _build_expired_text(self, totp_code: str) -> str:
        """Constructs clean expired state text."""
        return (
            "🛡️ <b>PREMIUM TWO-FACTOR AUTHENTICATION (2FA) ⚡</b>\n\n"
            f"🔑 <b>Last Code:</b> <code>{totp_code}</code>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            "❌ <b>STATUS: SESSION EXPIRED 🔴</b>\n\n"
            "<i>⚠️ This 2FA TOTP code is no longer valid. Please generate a new dynamic code from the menu.</i>"
        )

    def _build_2fa_keyboard(self, remaining_seconds: int, token: str) -> InlineKeyboardMarkup:
        """Generates dynamic countdown inline keyboard."""
        buttons = [
            [
                InlineKeyboardButton(f"⏳ Dynamic Expires in: {remaining_seconds}s ⚡", callback_data="noop_timer_click")
            ],
            [
                InlineKeyboardButton("📋 Copy 2FA Code", callback_data=f"copy_2fa_{token}"),
                InlineKeyboardButton("🔄 Refresh Code", callback_data=f"refresh_2fa_{token}")
            ],
            [
                InlineKeyboardButton("🔙 Back to Main Menu", callback_data="nav_main_menu")
            ]
        ]
        return InlineKeyboardMarkup(buttons)

    def _build_expired_keyboard(self) -> InlineKeyboardMarkup:
        """Generates inline keyboard for expired state."""
        buttons = [
            [
                InlineKeyboardButton("❌ Code Expired (Invalid) 🔴", callback_data="noop_timer_click")
            ],
            [
                InlineKeyboardButton("🔙 Return to Main Menu", callback_data="nav_main_menu")
            ]
        ]
        return InlineKeyboardMarkup(buttons)

# Export Singleton Instance
two_fa_engine = TwoFAEngine()
        
