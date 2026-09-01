"""
====================================================
🦄 INFINITY X NUMBER BOT - HANDLERS FILE
====================================================
All user command handlers for the bot
====================================================
"""

import logging
import re
import asyncio
from datetime import datetime
from typing import Dict, Optional, List
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ParseMode
from telegram.ext import ContextTypes, ConversationHandler
from telegram.constants import ParseMode

# ====================================================
# IMPORT CUSTOM MODULES
# ====================================================
from config import config, defaults
from database import Database
from api import VoltxSMSAPI
from utils import Utils

# ====================================================
# LOGGING SETUP
# ====================================================
logger = logging.getLogger(__name__)

# ====================================================
# CONVERSATION STATES
# ====================================================
(
    WAITING_WITHDRAW_AMOUNT,
    WAITING_WITHDRAW_ACCOUNT,
    WAITING_BROADCAST_MESSAGE,
    WAITING_FORCE_JOIN_ID,
    WAITING_FORCE_JOIN_LINK,
    WAITING_OTP_GROUP_ID,
    WAITING_API_KEY,
    WAITING_OTP_RATE,
    WAITING_RANGE_ADD,
    WAITING_COUNTRY_ADD,
    WAITING_SERVICE_ADD,
) = range(11)

# ====================================================
# HANDLERS CLASS
# ====================================================
class Handlers:
    """User command handlers for Infinity X Number Bot"""
    
    def __init__(self, db: Database, api: VoltxSMSAPI, utils: Utils):
        self.db = db
        self.api = api
        self.utils = utils
        logger.info("✅ Handlers initialized successfully!")
    
    # ================================================
    # START COMMAND
    # ================================================
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        try:
            user = update.effective_user
            user_id = user.id
            username = user.username or ""
            first_name = user.first_name or "User"
            
            logger.info(f"👤 User {user_id} ({username}) started the bot")
            
            # Check maintenance mode
            if self.db.is_maintenance_mode():
                await update.message.reply_text(
                    self.utils.format_maintenance_mode(),
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Add user to database
            self.db.add_user(user_id, username, first_name)
            
            # Check if user is banned
            user_data = self.db.get_user(user_id)
            if user_data and user_data.get('is_banned'):
                await update.message.reply_text(
                    "❌ You are banned from using this bot!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Check force join
            channel_id = self.db.get_channel_id()
            channel_link = self.db.get_channel_link()
            
            if channel_id and channel_link:
                try:
                    # Check if user is member of channel
                    chat_member = await context.bot.get_chat_member(
                        chat_id=channel_id,
                        user_id=user_id
                    )
                    
                    # If user is not a member
                    if chat_member.status in ['left', 'kicked']:
                        await update.message.reply_text(
                            self.utils.format_force_join_required(channel_link),
                            parse_mode=ParseMode.HTML,
                            reply_markup=self.utils.get_force_join_keyboard(channel_link)
                        )
                        return
                        
                except Exception as e:
                    logger.warning(f"⚠️ Could not check channel membership: {e}")
                    # If can't check, allow access
            
            # Send welcome message
            welcome_text = self.utils.format_welcome_message(
                first_name,
                user_id,
                self.db.get_user_balance(user_id)
            )
            
            await update.message.reply_text(
                welcome_text,
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_main_menu_keyboard()
            )
            
            # Send notification sound
            try:
                await update.message.reply_text(
                    "🔔",
                    reply_to_message_id=update.message.message_id
                )
            except:
                pass
            
            logger.info(f"✅ Welcome sent to user {user_id}")
            
        except Exception as e:
            logger.error(f"❌ Start command error: {e}")
            await update.message.reply_text(
                "❌ Something went wrong. Please try again later.",
                parse_mode=ParseMode.HTML
            )
    
    # ================================================
    # HELP COMMAND
    # ================================================
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        try:
            user = update.effective_user
            user_id = user.id
            
            await update.message.reply_text(
                self.utils.format_help_text(),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_help_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ Help command error: {e}")
    
    # ================================================
    # BALANCE COMMAND
    # ================================================
    
    async def balance_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /balance command"""
        try:
            user = update.effective_user
            user_id = user.id
            
            # Get user data
            user_data = self.db.get_user(user_id)
            if not user_data:
                await update.message.reply_text(
                    "❌ User not found. Please /start first.",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Get user stats
            stats = self.db.get_user_stats(user_id)
            
            await update.message.reply_text(
                self.utils.format_balance_display(
                    user_data.get('first_name', 'User'),
                    user_data.get('joined_date', 'Unknown'),
                    stats.get('otp_count', 0),
                    stats.get('balance', 0.0),
                    stats.get('total_earned', 0.0),
                    stats.get('total_withdrawn', 0.0)
                ),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_balance_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ Balance command error: {e}")
            await update.message.reply_text(
                "❌ Could not fetch balance. Please try again.",
                parse_mode=ParseMode.HTML
            )
    
    # ================================================
    # WITHDRAW COMMAND
    # ================================================
    
    async def withdraw_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /withdraw command"""
        try:
            user = update.effective_user
            user_id = user.id
            
            # Get user balance
            balance = self.db.get_user_balance(user_id)
            min_withdraw = self.db.get_min_withdraw()
            
            if balance < min_withdraw:
                await update.message.reply_text(
                    self.utils.format_insufficient_balance(balance, min_withdraw),
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Send withdraw menu
            await update.message.reply_text(
                self.utils.format_withdraw_menu(balance, min_withdraw),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_withdraw_method_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ Withdraw command error: {e}")
            await update.message.reply_text(
                "❌ Could not process withdraw. Please try again.",
                parse_mode=ParseMode.HTML
            )
    
    # ================================================
    # STATUS COMMAND
    # ================================================
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status command"""
        try:
            # Get bot stats
            stats = self.db.get_stats()
            
            await update.message.reply_text(
                self.utils.format_bot_status(stats),
                parse_mode=ParseMode.HTML
            )
            
        except Exception as e:
            logger.error(f"❌ Status command error: {e}")
            await update.message.reply_text(
                "❌ Could not fetch status. Please try again.",
                parse_mode=ParseMode.HTML
            )
    
    # ================================================
    # TEXT MESSAGE HANDLER
    # ================================================
    
    async def handle_text_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle text messages from users"""
        try:
            user = update.effective_user
            user_id = user.id
            text = update.message.text
            
            logger.info(f"💬 User {user_id} sent: {text[:50]}...")
            
            # Check if user is in a conversation
            if context.user_data.get('waiting_for_withdraw_amount'):
                await self._handle_withdraw_amount(update, context)
                return
            
            if context.user_data.get('waiting_for_withdraw_account'):
                await self._handle_withdraw_account(update, context)
                return
            
            if context.user_data.get('waiting_for_broadcast'):
                await self._handle_broadcast_message(update, context)
                return
            
            if context.user_data.get('waiting_for_force_join_id'):
                await self._handle_force_join_id(update, context)
                return
            
            if context.user_data.get('waiting_for_force_join_link'):
                await self._handle_force_join_link(update, context)
                return
            
            if context.user_data.get('waiting_for_otp_group_id'):
                await self._handle_otp_group_id(update, context)
                return
            
            if context.user_data.get('waiting_for_api_key'):
                await self._handle_api_key(update, context)
                return
            
            if context.user_data.get('waiting_for_otp_rate'):
                await self._handle_otp_rate(update, context)
                return
            
            if context.user_data.get('waiting_for_range_add'):
                await self._handle_range_add(update, context)
                return
            
            # If no special handling, reply with menu
            await update.message.reply_text(
                "🔹 Please use the menu buttons below:",
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_main_menu_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ Text message handler error: {e}")
            await update.message.reply_text(
                "❌ Something went wrong. Please try again.",
                parse_mode=ParseMode.HTML
            )
    
    # ================================================
    # WITHDRAW HANDLERS
    # ================================================
    
    async def _handle_withdraw_amount(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle withdraw amount input"""
        try:
            user = update.effective_user
            user_id = user.id
            text = update.message.text.strip()
            
            # Remove conversation flag
            context.user_data['waiting_for_withdraw_amount'] = False
            
            # Validate amount
            try:
                amount = float(text)
            except:
                await update.message.reply_text(
                    "❌ Please enter a valid number!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Check minimum
            min_withdraw = self.db.get_min_withdraw()
            if amount < min_withdraw:
                await update.message.reply_text(
                    f"❌ Minimum withdrawal is {min_withdraw} TK!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Check balance
            balance = self.db.get_user_balance(user_id)
            if amount > balance:
                await update.message.reply_text(
                    f"❌ Insufficient balance! Your balance: {balance:.2f} TK",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Store amount
            context.user_data['withdraw_amount'] = amount
            
            # Ask for account info
            method = context.user_data.get('withdraw_method', 'Bkash')
            await update.message.reply_text(
                self.utils.format_withdraw_account_input(method, amount),
                parse_mode=ParseMode.HTML
            )
            
            context.user_data['waiting_for_withdraw_account'] = True
            
        except Exception as e:
            logger.error(f"❌ Withdraw amount handler error: {e}")
    
    async def _handle_withdraw_account(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle withdraw account input"""
        try:
            user = update.effective_user
            user_id = user.id
            text = update.message.text.strip()
            
            # Remove conversation flag
            context.user_data['waiting_for_withdraw_account'] = False
            
            # Get data
            amount = context.user_data.get('withdraw_amount', 0)
            method = context.user_data.get('withdraw_method', 'Bkash')
            
            # Submit withdraw request
            user_data = self.db.get_user(user_id)
            username = user_data.get('username', 'User')
            
            request_id = self.db.add_withdraw_request(
                user_id,
                username,
                amount,
                method.lower(),
                text
            )
            
            if request_id:
                await update.message.reply_text(
                    self.utils.format_withdraw_success(amount, method),
                    parse_mode=ParseMode.HTML,
                    reply_markup=self.utils.get_main_menu_keyboard()
                )
                
                # Notify admins
                await self._notify_admins_withdraw(update, context, user, amount, method, text)
                
                logger.info(f"✅ Withdraw request submitted by user {user_id}: {amount} TK")
            else:
                await update.message.reply_text(
                    "❌ Could not submit withdraw request. Please try again.",
                    parse_mode=ParseMode.HTML
                )
            
        except Exception as e:
            logger.error(f"❌ Withdraw account handler error: {e}")
    
    async def _notify_admins_withdraw(self, update, context, user, amount, method, account):
        """Notify admins about new withdraw request"""
        try:
            for admin_id in config.ADMIN_IDS:
                try:
                    await context.bot.send_message(
                        chat_id=admin_id,
                        text=self.utils.format_admin_withdraw_notification(
                            user.id,
                            user.username or user.first_name,
                            amount,
                            method,
                            account
                        ),
                        parse_mode=ParseMode.HTML
                    )
                except Exception as e:
                    logger.warning(f"⚠️ Could not notify admin {admin_id}: {e}")
                    
        except Exception as e:
            logger.error(f"❌ Error notifying admins: {e}")
    
    # ================================================
    # BROADCAST HANDLER
    # ================================================
    
    async def _handle_broadcast_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle broadcast message input"""
        try:
            user = update.effective_user
            user_id = user.id
            text = update.message.text
            
            # Check if user is admin
            if user_id not in config.ADMIN_IDS:
                await update.message.reply_text(
                    "❌ You are not authorized to broadcast!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Remove conversation flag
            context.user_data['waiting_for_broadcast'] = False
            
            # Show preview
            preview = self.utils.format_broadcast_preview(text)
            
            await update.message.reply_text(
                preview,
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_broadcast_confirm_keyboard()
            )
            
            # Store message for sending
            context.user_data['broadcast_message'] = text
            
        except Exception as e:
            logger.error(f"❌ Broadcast message handler error: {e}")
    
    # ================================================
    # FORCE JOIN HANDLERS
    # ================================================
    
    async def _handle_force_join_id(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle force join ID input"""
        try:
            user = update.effective_user
            user_id = user.id
            text = update.message.text.strip()
            
            # Check if user is admin
            if user_id not in config.ADMIN_IDS:
                await update.message.reply_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Remove conversation flag
            context.user_data['waiting_for_force_join_id'] = False
            
            # Validate channel ID
            if not text.startswith('-100'):
                await update.message.reply_text(
                    "❌ Invalid channel ID! Must start with -100",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Save to database
            self.db.update_setting('channel_id', text)
            
            await update.message.reply_text(
                "✅ Channel ID set successfully!\n\n"
                "📢 Now please send the Channel Link:",
                parse_mode=ParseMode.HTML
            )
            
            context.user_data['waiting_for_force_join_link'] = True
            
        except Exception as e:
            logger.error(f"❌ Force join ID handler error: {e}")
    
    async def _handle_force_join_link(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle force join link input"""
        try:
            user = update.effective_user
            user_id = user.id
            text = update.message.text.strip()
            
            # Check if user is admin
            if user_id not in config.ADMIN_IDS:
                await update.message.reply_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Remove conversation flag
            context.user_data['waiting_for_force_join_link'] = False
            
            # Validate link
            if not text.startswith('https://t.me/'):
                await update.message.reply_text(
                    "❌ Invalid channel link! Must start with https://t.me/",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Save to database
            self.db.update_setting('channel_link', text)
            
            await update.message.reply_text(
                self.utils.format_force_join_configured(),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_admin_back_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ Force join link handler error: {e}")
    
    # ================================================
    # OTP GROUP HANDLER
    # ================================================
    
    async def _handle_otp_group_id(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle OTP group ID input"""
        try:
            user = update.effective_user
            user_id = user.id
            text = update.message.text.strip()
            
            # Check if user is admin
            if user_id not in config.ADMIN_IDS:
                await update.message.reply_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Remove conversation flag
            context.user_data['waiting_for_otp_group_id'] = False
            
            # Validate group ID
            if not text.startswith('-100'):
                await update.message.reply_text(
                    "❌ Invalid group ID! Must start with -100",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Save to database
            self.db.update_setting('otp_group_id', text)
            
            await update.message.reply_text(
                "✅ OTP Group ID set successfully!\n\n"
                "📢 OTP messages will be forwarded to this group.",
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_admin_back_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ OTP group ID handler error: {e}")
    
    # ================================================
    # API KEY HANDLER
    # ================================================
    
    async def _handle_api_key(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle API key input"""
        try:
            user = update.effective_user
            user_id = user.id
            text = update.message.text.strip()
            
            # Check if user is admin
            if user_id not in config.ADMIN_IDS:
                await update.message.reply_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Remove conversation flag
            context.user_data['waiting_for_api_key'] = False
            
            # Save to database
            self.db.update_setting('api_key', text)
            
            # Update API instance
            self.api.api_key = text
            self.api.headers['mauthapi'] = text
            
            await update.message.reply_text(
                "✅ API Key set successfully!\n\n"
                "🔗 Testing connection...",
                parse_mode=ParseMode.HTML
            )
            
            # Test connection
            if self.api.check_connection():
                await update.message.reply_text(
                    "✅ API connection verified successfully!",
                    parse_mode=ParseMode.HTML
                )
            else:
                await update.message.reply_text(
                    "⚠️ API connection failed! Please check your API key.",
                    parse_mode=ParseMode.HTML
                )
            
        except Exception as e:
            logger.error(f"❌ API key handler error: {e}")
    
    # ================================================
    # OTP RATE HANDLER
    # ================================================
    
    async def _handle_otp_rate(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle OTP rate input"""
        try:
            user = update.effective_user
            user_id = user.id
            text = update.message.text.strip()
            
            # Check if user is admin
            if user_id not in config.ADMIN_IDS:
                await update.message.reply_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Remove conversation flag
            context.user_data['waiting_for_otp_rate'] = False
            
            # Validate rate
            try:
                rate = float(text)
                if rate <= 0:
                    raise ValueError("Rate must be positive")
            except:
                await update.message.reply_text(
                    "❌ Please enter a valid positive number!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Save to database
            self.db.update_setting('otp_rate', rate)
            
            await update.message.reply_text(
                f"✅ OTP rate set to {rate:.2f} TK successfully!",
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_admin_back_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ OTP rate handler error: {e}")
    
    # ================================================
    # RANGE ADD HANDLER
    # ================================================
    
    async def _handle_range_add(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle range add input"""
        try:
            user = update.effective_user
            user_id = user.id
            text = update.message.text.strip()
            
            # Check if user is admin
            if user_id not in config.ADMIN_IDS:
                await update.message.reply_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Remove conversation flag
            context.user_data['waiting_for_range_add'] = False
            
            # Get service and country from context
            service = context.user_data.get('range_service', '')
            country_code = context.user_data.get('range_country', '')
            
            if not service:
                await update.message.reply_text(
                    "❌ Service not found. Please try again.",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Clean range
            rid = text.replace('XXX', '').strip()
            
            # Validate range
            if not rid.isdigit():
                await update.message.reply_text(
                    "❌ Invalid range! Please enter numbers only.",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Add to database
            range_str = f"{rid}XXX"
            self.db.add_range(
                service=service,
                rid=rid,
                range_str=range_str,
                country_code=country_code,
                country_name=self.utils.get_country_name(country_code)
            )
            
            await update.message.reply_text(
                self.utils.format_range_added(service, range_str),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_admin_back_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ Range add handler error: {e}")
    
    # ================================================
    # ADMIN HELPERS
    # ================================================
    
    async def _notify_admins(self, context: ContextTypes.DEFAULT_TYPE, message: str):
        """Send notification to all admins"""
        try:
            for admin_id in config.ADMIN_IDS:
                try:
                    await context.bot.send_message(
                        chat_id=admin_id,
                        text=message,
                        parse_mode=ParseMode.HTML
                    )
                except Exception as e:
                    logger.warning(f"⚠️ Could not notify admin {admin_id}: {e}")
                    
        except Exception as e:
            logger.error(f"❌ Error notifying admins: {e}")
    
    # ================================================
    # ERROR HANDLER
    # ================================================
    
    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle errors in the bot"""
        try:
            logger.error(f"❌ Error: {context.error}")
            
            if update and update.effective_user:
                await context.bot.send_message(
                    chat_id=update.effective_user.id,
                    text="❌ An error occurred. Please try again later.",
                    parse_mode=ParseMode.HTML
                )
                
        except Exception as e:
            logger.error(f"❌ Error handler error: {e}")

# ====================================================
# END OF FILE
# 🦄 Infinity X Number Bot - handlers.py
# ====================================================
