import asyncio
import logging
from typing import Dict, Any, List, Optional, Tuple
from telegram import InlineKeyboardMarkup, InlineKeyboardButton
from telegram.ext import ContextTypes
from telegram.error import TelegramError, BadRequest, RetryAfter

from config import (
    DEFAULT_USER_OTP_REWARD,
    DEFAULT_OTP_GROUP_LINK,
    OTP_CARD_TEMPLATE,
    OTP_GROUP_FORWARD_TEMPLATE,
    OTP_WAIT_TIMEOUT,
    DEFAULT_SERVICES,
    DEFAULT_COUNTRIES
)
from database import db
from voltxsms_api import voltx_api

logger = logging.getLogger("OTPHandlerEngine")

class OTPHandler:
    """
    =============================================================================
    🚀 MASTER OTP POLLING, USER CREDITING & GROUP FORWARDING ENGINE
    Handles Active Order Reservations, Background Async Polling, Dynamic
    Wallet Balance Crediting, User Alerts, and Automatic Telegram Group Broadcasts.
    =============================================================================
    """

    def __init__(self):
        # In-memory session tracking for active orders
        self.active_orders: Dict[str, Dict[str, Any]] = {}

    def register_active_order(
        self,
        order_id: str,
        user_id: int,
        phone_number: str,
        country_code: str,
        service_key: str,
        reward_amount: float
    ) -> Dict[str, Any]:
        """
        Registers an active phone reservation order in the memory tracker.
        """
        order_data = {
            "order_id": str(order_id),
            "user_id": int(user_id),
            "phone_number": str(phone_number),
            "country_code": str(country_code).upper(),
            "service_key": str(service_key).lower(),
            "reward_amount": float(reward_amount),
            "status": "WAITING",
            "otp_code": None,
            "polling_task": None
        }
        self.active_orders[str(order_id)] = order_data
        logger.info(f"📲 Order Registered | ID: {order_id} | User: {user_id} | Phone: {phone_number}")
        return order_data

    async def start_otp_polling(
        self,
        order_id: str,
        chat_id: int,
        message_id: int,
        context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """
        Spawns background async polling loop for newly registered order.
        """
        order_key = str(order_id)
        order = self.active_orders.get(order_key)
        if not order:
            logger.error(f"❌ Order ID {order_key} not found in active order tracker.")
            return

        task = asyncio.create_task(
            self._polling_loop(order_key, chat_id, message_id, context)
        )
        order["polling_task"] = task

    async def _polling_loop(
        self,
        order_id: str,
        chat_id: int,
        message_id: int,
        context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        """
        Asynchronous polling loop executing every 4 seconds until OTP arrives or timeout occurs.
        """
        order = self.active_orders.get(order_id)
        if not order:
            return

        user_id = order["user_id"]
        phone_number = order["phone_number"]
        country_code = order["country_code"]
        service_key = order["service_key"]
        reward_amount = order["reward_amount"]

        elapsed_seconds = 0
        poll_interval = 4

        try:
            while elapsed_seconds < OTP_WAIT_TIMEOUT:
                await asyncio.sleep(poll_interval)
                elapsed_seconds += poll_interval

                # Poll VoltxSMS API
                try:
                    api_res = await voltx_api.check_otp(order_id)
                except Exception as api_err:
                    logger.error(f"⚠️ API Polling error for order {order_id}: {api_err}")
                    continue

                if api_res.get("success") and api_res.get("status") == "RECEIVED":
                    otp_code = api_res.get("otp_code", "UNKNOWN")
                    order["status"] = "COMPLETED"
                    order["otp_code"] = otp_code

                    logger.info(f"🎉 OTP Received for Order {order_id}: {otp_code} ✨")

                    # 1. Update User Balance in Database
                    try:
                        new_balance = db.update_user_balance(user_id, reward_amount, operation="ADD")
                    except Exception as db_err:
                        logger.error(f"❌ Database balance update error: {db_err}")
                        new_balance = 0.0

                    # 2. Log Transaction in DB
                    try:
                        db.log_transaction(
                            user_id=user_id,
                            service=service_key,
                            country=country_code,
                            phone=phone_number,
                            otp=otp_code,
                            reward=reward_amount
                        )
                    except Exception as tx_err:
                        logger.error(f"❌ Transaction logging error: {tx_err}")

                    # 3. Format Flag & Service Icon
                    flag = self._get_country_flag(country_code)
                    service_icon, service_name = self._get_service_info(service_key)

                    # 4. Notify User in Private Chat
                    user_card_text = OTP_CARD_TEMPLATE.format(
                        flag=flag,
                        phone_number=phone_number,
                        otp_code=otp_code,
                        reward_amount=reward_amount,
                        new_balance=new_balance
                    )

                    completed_keyboard = InlineKeyboardMarkup([
                        [InlineKeyboardButton("📱 Order Another Number ⚡", callback_data="nav_get_number")],
                        [InlineKeyboardButton("🔙 Main Menu 🚀", callback_data="nav_main_menu")]
                    ])

                    try:
                        await context.bot.edit_message_text(
                            chat_id=chat_id,
                            message_id=message_id,
                            text=user_card_text,
                            reply_markup=completed_keyboard,
                            parse_mode="HTML"
                        )
                    except Exception as e:
                        logger.error(f"❌ Error updating user OTP completion UI: {e}")

                    # 5. Broadcast Success OTP to Central Group
                    await self._forward_otp_to_group(
                        context=context,
                        service_icon=service_icon,
                        service_name=service_name,
                        flag=flag,
                        country_name=country_code,
                        phone_number=phone_number,
                        otp_code=otp_code
                    )

                    break

                elif not api_res.get("success") and api_res.get("status") == "EXPIRED":
                    logger.warning(f"⚠️ Order {order_id} expired or canceled on server end.")
                    order["status"] = "EXPIRED"
                    await self._notify_order_expired(chat_id, message_id, context)
                    break

            if elapsed_seconds >= OTP_WAIT_TIMEOUT and order.get("status") == "WAITING":
                order["status"] = "TIMEOUT"
                logger.info(f"⌛ Order {order_id} timed out. Releasing reservation.")
                try:
                    await voltx_api.cancel_number(order_id)
                except Exception as cancel_err:
                    logger.warning(f"⚠️ Failed to cancel order on API: {cancel_err}")
                    
                await self._notify_order_expired(chat_id, message_id, context)

        except asyncio.CancelledError:
            logger.info(f"🛑 Polling Task Canceled for Order: {order_id}")
        except Exception as general_err:
            logger.error(f"❌ Unexpected error in OTP polling loop: {general_err}")
        finally:
            # Cleanup active memory tracking safely
            if order_id in self.active_orders:
                del self.active_orders[order_id]

    # =========================================================================
    # 📢 CENTRAL GROUP BROADCAST ENGINE
    # =========================================================================
    async def _forward_otp_to_group(
        self,
        context: ContextTypes.DEFAULT_TYPE,
        service_icon: str,
        service_name: str,
        flag: str,
        country_name: str,
        phone_number: str,
        otp_code: str
    ) -> None:
        """
        Broadcasts stylish OTP card to the configured Telegram OTP Group/Channel.
        """
        try:
            otp_group_id = db.get_setting("otp_group_id", "")
        except Exception as e:
            logger.warning(f"⚠️ Failed to load otp_group_id setting: {e}")
            otp_group_id = ""

        if not otp_group_id:
            logger.warning("⚠️ OTP Group ID not set in admin settings. Skipping group forward.")
            return

        masked_num = self._mask_phone_number(phone_number)

        try:
            group_text = OTP_GROUP_FORWARD_TEMPLATE.format(
                icon=service_icon,
                service_name=service_name,
                flag=flag,
                country_name=country_name,
                masked_number=masked_num,
                otp_code=otp_code
            )
        except Exception as fmt_err:
            logger.error(f"❌ Error formatting group OTP text: {fmt_err}")
            group_text = (
                f"✨ <b>NEW OTP RECEIVED! 🎉</b>\n\n"
                f"{service_icon} <b>Service:</b> {service_name}\n"
                f"{flag} <b>Country:</b> {country_name}\n"
                f"📱 <b>Number:</b> <code>{masked_num}</code>\n"
                f"🔑 <b>OTP:</b> <code>{otp_code}</code>"
            )

        try:
            await context.bot.send_message(
                chat_id=otp_group_id,
                text=group_text,
                parse_mode="HTML"
            )
            logger.info(f"✅ Forwarded OTP to group ID: {otp_group_id}")
        except RetryAfter as ra:
            logger.warning(f"⚠️ Flood control exceeded, retrying in {ra.retry_after} seconds.")
            await asyncio.sleep(ra.retry_after)
            try:
                await context.bot.send_message(chat_id=otp_group_id, text=group_text, parse_mode="HTML")
            except Exception:
                pass
        except Exception as e:
            logger.error(f"❌ Failed to forward OTP to central group: {e}")

    # =========================================================================
    # 🎨 HELPER PARSERS & UTILITIES
    # =========================================================================
    async def _notify_order_expired(self, chat_id: int, message_id: int, context: ContextTypes.DEFAULT_TYPE) -> None:
        """Sends clean timeout/expired message state."""
        expired_text = (
            "<b>⏳ ORDER TIMEOUT / EXPIRED! 🔴</b>\n\n"
            "❌ <i>No OTP code was received within the allocated time window.</i>\n\n"
            "💰 <b>Your balance was not charged.</b> Please feel free to request another number!"
        )
        expired_keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🔄 Try Again ⚡", callback_data="nav_get_number")],
            [InlineKeyboardButton("🔙 Main Menu 🚀", callback_data="nav_main_menu")]
        ])
        try:
            await context.bot.edit_message_text(
                chat_id=chat_id,
                message_id=message_id,
                text=expired_text,
                reply_markup=expired_keyboard,
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"❌ Error setting expired message state: {e}")

    def _get_country_flag(self, country_code: str) -> str:
        """Retrieves country flag from registry or fallback."""
        if not country_code:
            return "🌐"
        for c in DEFAULT_COUNTRIES:
            if c.get("code", "").upper() == country_code.upper():
                return c.get("flag", "🌐")
        return "🌐"

    def _get_service_info(self, service_key: str) -> Tuple[str, str]:
        """Retrieves service icon and display name."""
        if not service_key:
            return "📱", "Service"
        for s in DEFAULT_SERVICES:
            if s.get("key", "").lower() == service_key.lower():
                return s.get("icon", "📱"), s.get("name", service_key.title())
        return "📱", service_key.upper()

    def _mask_phone_number(self, phone: str) -> str:
        """Masks central digits of phone number for user privacy."""
        if not phone:
            return "xxxx"
        clean = phone.replace("+", "").strip()
        if len(clean) > 7:
            return f"+{clean[:4]}****{clean[-3:]}"
        return phone

# Export Singleton Instance
otp_handler = OTPHandler()
        
