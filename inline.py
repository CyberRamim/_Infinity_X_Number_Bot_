"""
====================================================
🦄 INFINITY X NUMBER BOT - INLINE HANDLERS FILE
====================================================
All inline button handlers for the bot
====================================================
"""

import logging
import re
import asyncio
from datetime import datetime
from typing import Dict, Optional, List
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode  # ← যোগ করুন
from telegram.ext import ContextTypes
# ====================================================
# IMPORT CUSTOM MODULES
# ====================================================
from config import config
from database import Database
from api import VoltxSMSAPI
from utils import Utils

# ====================================================
# LOGGING SETUP
# ====================================================
logger = logging.getLogger(__name__)

# ====================================================
# INLINE HANDLERS CLASS
# ====================================================
class InlineHandlers:
    """Inline button handlers for Infinity X Number Bot"""
    
    def __init__(self, db: Database, api: VoltxSMSAPI, utils: Utils):
        self.db = db
        self.api = api
        self.utils = utils
        logger.info("✅ Inline Handlers initialized successfully!")
    
    # ================================================
    # MAIN CALLBACK HANDLER
    # ================================================
    
    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Main callback handler for all inline buttons"""
        try:
            query = update.callback_query
            await query.answer()
            
            user_id = query.from_user.id
            data = query.data
            
            logger.info(f"🔘 User {user_id} clicked: {data}")
            
            # Check if user is banned
            user_data = self.db.get_user(user_id)
            if user_data and user_data.get('is_banned'):
                await query.edit_message_text(
                    "❌ You are banned from using this bot!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Check maintenance mode
            if self.db.is_maintenance_mode() and data != 'admin_panel':
                await query.edit_message_text(
                    self.utils.format_maintenance_mode(),
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Route to appropriate handler
            if data == 'main_menu':
                await self._main_menu(update, context)
            elif data == 'get_number':
                await self._get_number(update, context)
            elif data == 'balance':
                await self._balance(update, context)
            elif data == 'withdraw':
                await self._withdraw(update, context)
            elif data == 'support':
                await self._support(update, context)
            elif data == 'admin_panel':
                from admin import AdminPanel
                admin = AdminPanel(self.db, self.api, self.utils)
                await admin.admin_command(update, context)
            elif data.startswith('service_'):
                await self._service_selected(update, context)
            elif data.startswith('country_'):
                await self._country_selected(update, context)
            elif data.startswith('number_'):
                await self._number_selected(update, context)
            elif data == 'change_number':
                await self._change_number(update, context)
            elif data == 'change_country':
                await self._change_country(update, context)
            elif data == 'otp_group':
                await self._otp_group(update, context)
            elif data.startswith('withdraw_method_'):
                await self._withdraw_method(update, context)
            elif data.startswith('back_'):
                await self._back(update, context)
            else:
                await query.edit_message_text(
                    "❌ Unknown option. Please try again.",
                    parse_mode=ParseMode.HTML,
                    reply_markup=self.utils.get_main_menu_keyboard()
                )
                
        except Exception as e:
            logger.error(f"❌ Callback handler error: {e}")
            await update.effective_message.reply_text(
                "❌ Something went wrong. Please try again.",
                parse_mode=ParseMode.HTML
            )
    
    # ================================================
    # MAIN MENU
    # ================================================
    
    async def _main_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Return to main menu"""
        try:
            query = update.callback_query
            user = query.from_user
            user_id = user.id
            
            # Get user data
            user_data = self.db.get_user(user_id)
            if not user_data:
                await query.edit_message_text(
                    "❌ User not found. Please /start first.",
                    parse_mode=ParseMode.HTML
                )
                return
            
            await query.edit_message_text(
                self.utils.format_welcome_message(
                    user_data.get('first_name', 'User'),
                    user_id,
                    user_data.get('balance', 0.0)
                ),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_main_menu_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ Main menu error: {e}")
    
    # ================================================
    # GET NUMBER
    # ================================================
    
    async def _get_number(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show service selection for getting number"""
        try:
            query = update.callback_query
            
            # Check cooldown
            user_id = query.from_user.id
            in_cooldown, remaining = self.db.check_cooldown(user_id)
            
            if in_cooldown:
                await query.answer(
                    f"⏳ Please wait {remaining} seconds before requesting another number!",
                    show_alert=True
                )
                return
            
            # Get active services
            services = self.db.get_active_services()
            
            if not services:
                await query.edit_message_text(
                    "❌ No services available at the moment. Please try again later.",
                    parse_mode=ParseMode.HTML,
                    reply_markup=self.utils.get_back_keyboard()
                )
                return
            
            await query.edit_message_text(
                self.utils.format_service_selection(services),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_service_keyboard(services)
            )
            
        except Exception as e:
            logger.error(f"❌ Get number error: {e}")
    
    async def _service_selected(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle service selection"""
        try:
            query = update.callback_query
            service = query.data.replace('service_', '')
            
            # Store selected service in context
            context.user_data['selected_service'] = service
            
            # Get countries for this service
            countries = self.db.get_active_countries()
            
            if not countries:
                await query.edit_message_text(
                    "❌ No countries available for this service. Please try again later.",
                    parse_mode=ParseMode.HTML,
                    reply_markup=self.utils.get_back_keyboard()
                )
                return
            
            await query.edit_message_text(
                self.utils.format_country_selection(service, countries),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_country_keyboard(countries, service)
            )
            
        except Exception as e:
            logger.error(f"❌ Service selected error: {e}")
    
    async def _country_selected(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle country selection and get number"""
        try:
            query = update.callback_query
            user_id = query.from_user.id
            
            # Parse country code and service
            data = query.data.replace('country_', '')
            parts = data.split('_')
            
            if len(parts) != 2:
                await query.edit_message_text(
                    "❌ Invalid selection. Please try again.",
                    parse_mode=ParseMode.HTML,
                    reply_markup=self.utils.get_back_keyboard()
                )
                return
            
            country_code = parts[0]
            service = parts[1]
            
            # Get ranges for this service and country
            ranges = self.db.get_ranges_by_service_country(service, country_code)
            
            if not ranges:
                await query.edit_message_text(
                    f"❌ No numbers available for {service} in this country. Please try another country.",
                    parse_mode=ParseMode.HTML,
                    reply_markup=self.utils.get_back_keyboard()
                )
                return
            
            # Show loading animation
            await query.edit_message_text(
                "⏳ **Fetching numbers...**\n\n"
                "🔄 Please wait while we get your numbers...",
                parse_mode=ParseMode.MARKDOWN
            )
            
            # Get numbers from API
            numbers = []
            for range_data in ranges[:3]:  # Max 3 numbers
                rid = range_data.get('rid')
                result = self.api.get_number(rid)
                
                if result.get('status'):
                    numbers.append({
                        'number': result.get('number'),
                        'national': result.get('national_number'),
                        'country': result.get('country'),
                        'operator': result.get('operator'),
                        'request_id': result.get('rid'),
                        'range': range_data.get('range')
                    })
                    
                    # Small delay to avoid rate limiting
                    await asyncio.sleep(1)
            
            if not numbers:
                await query.edit_message_text(
                    "❌ Could not get any numbers. Please try again later.",
                    parse_mode=ParseMode.HTML,
                    reply_markup=self.utils.get_back_keyboard()
                )
                return
            
            # Store numbers in context for OTP checking
            context.user_data['numbers'] = numbers
            context.user_data['selected_country'] = country_code
            context.user_data['selected_service'] = service
            
            # Show numbers
            await query.edit_message_text(
                self.utils.format_numbers_display(service, country_code, numbers),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_number_action_keyboard()
            )
            
            # Set cooldown
            cooldown = self.db.get_cooldown()
            self.db.set_cooldown(user_id, cooldown)
            
            # Start OTP checking in background
            asyncio.create_task(self._check_otp_background(update, context, numbers))
            
            logger.info(f"📱 Numbers delivered to user {user_id}: {len(numbers)} numbers")
            
        except Exception as e:
            logger.error(f"❌ Country selected error: {e}")
    
    # ================================================
    # NUMBER ACTIONS
    # ================================================
    
    async def _number_selected(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle number selection (copy number)"""
        try:
            query = update.callback_query
            number = query.data.replace('number_', '')
            
            # Copy number
            await query.answer(
                f"📱 Number {number} copied to clipboard!",
                show_alert=True
            )
            
        except Exception as e:
            logger.error(f"❌ Number selected error: {e}")
    
    async def _change_number(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Change number (get new numbers)"""
        try:
            query = update.callback_query
            
            # Check cooldown
            user_id = query.from_user.id
            in_cooldown, remaining = self.db.check_cooldown(user_id)
            
            if in_cooldown:
                await query.answer(
                    f"⏳ Please wait {remaining} seconds before requesting another number!",
                    show_alert=True
                )
                return
            
            # Get stored service and country
            service = context.user_data.get('selected_service')
            country_code = context.user_data.get('selected_country')
            
            if not service or not country_code:
                await query.edit_message_text(
                    "❌ Please select a service and country first.",
                    parse_mode=ParseMode.HTML,
                    reply_markup=self.utils.get_back_keyboard()
                )
                return
            
            # Re-get numbers
            await self._country_selected(update, context)
            
        except Exception as e:
            logger.error(f"❌ Change number error: {e}")
    
    async def _change_country(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Change country (go back to country selection)"""
        try:
            query = update.callback_query
            
            service = context.user_data.get('selected_service')
            if not service:
                await query.edit_message_text(
                    "❌ Please select a service first.",
                    parse_mode=ParseMode.HTML,
                    reply_markup=self.utils.get_back_keyboard()
                )
                return
            
            # Get countries
            countries = self.db.get_active_countries()
            
            await query.edit_message_text(
                self.utils.format_country_selection(service, countries),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_country_keyboard(countries, service)
            )
            
        except Exception as e:
            logger.error(f"❌ Change country error: {e}")
    
    async def _otp_group(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show OTP group link"""
        try:
            query = update.callback_query
            
            group_id = self.db.get_otp_group_id()
            if not group_id:
                await query.answer(
                    "❌ OTP Group not configured yet!",
                    show_alert=True
                )
                return
            
            await query.edit_message_text(
                "📢 **Join our OTP Group**\n\n"
                "All OTPs are automatically forwarded to our group.\n"
                "Join to see live OTPs from other users!",
                parse_mode=ParseMode.MARKDOWN,
                reply_markup=self.utils.get_otp_group_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ OTP group error: {e}")
    
    # ================================================
    # OTP CHECK BACKGROUND
    # ================================================
    
    async def _check_otp_background(self, update: Update, context: ContextTypes.DEFAULT_TYPE, numbers: List[Dict]):
        """Background task to check OTPs"""
        try:
            user_id = update.effective_user.id
            
            # Check each number for OTP
            for number_data in numbers:
                number = number_data.get('number')
                national = number_data.get('national')
                
                # Wait for OTP
                result = await self.api.async_wait_for_otp(number, timeout=120, check_interval=3)
                
                if result.get('status'):
                    code = result.get('code')
                    
                    # Update database
                    user = self.db.get_user(user_id)
                    username = user.get('username', 'User')
                    
                    # Add balance
                    otp_rate = self.db.get_otp_rate()
                    self.db.update_user_balance(user_id, otp_rate)
                    
                    # Get updated balance
                    new_balance = self.db.get_user_balance(user_id)
                    
                    # Send OTP to user
                    await context.bot.send_message(
                        chat_id=user_id,
                        text=self.utils.format_otp_received(
                            number,
                            code,
                            otp_rate,
                            new_balance
                        ),
                        parse_mode=ParseMode.HTML,
                        reply_markup=self.utils.get_otp_received_keyboard()
                    )
                    
                    # Forward to OTP group
                    group_id = self.db.get_otp_group_id()
                    if group_id:
                        service = context.user_data.get('selected_service', 'Unknown')
                        country = context.user_data.get('selected_country', 'Unknown')
                        
                        await context.bot.send_message(
                            chat_id=group_id,
                            text=self.utils.format_otp_group_forward(
                                number,
                                code,
                                username,
                                service,
                                country
                            ),
                            parse_mode=ParseMode.HTML
                        )
                    
                    logger.info(f"✅ OTP delivered to user {user_id}: {code}")
                    
                    # Stop checking after finding OTP
                    break
                else:
                    logger.debug(f"⏳ No OTP yet for number {number}")
            
        except Exception as e:
            logger.error(f"❌ OTP check background error: {e}")
    
    # ================================================
    # BALANCE
    # ================================================
    
    async def _balance(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show user balance"""
        try:
            query = update.callback_query
            user_id = query.from_user.id
            
            user_data = self.db.get_user(user_id)
            if not user_data:
                await query.edit_message_text(
                    "❌ User not found. Please /start first.",
                    parse_mode=ParseMode.HTML
                )
                return
            
            stats = self.db.get_user_stats(user_id)
            
            await query.edit_message_text(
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
            logger.error(f"❌ Balance error: {e}")
    
    # ================================================
    # WITHDRAW
    # ================================================
    
    async def _withdraw(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Start withdraw process"""
        try:
            query = update.callback_query
            user_id = query.from_user.id
            
            balance = self.db.get_user_balance(user_id)
            min_withdraw = self.db.get_min_withdraw()
            
            if balance < min_withdraw:
                await query.edit_message_text(
                    self.utils.format_insufficient_balance(balance, min_withdraw),
                    parse_mode=ParseMode.HTML,
                    reply_markup=self.utils.get_back_keyboard()
                )
                return
            
            await query.edit_message_text(
                self.utils.format_withdraw_menu(balance, min_withdraw),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_withdraw_method_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ Withdraw error: {e}")
    
    async def _withdraw_method(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle withdraw method selection"""
        try:
            query = update.callback_query
            method = query.data.replace('withdraw_method_', '')
            
            # Store method
            context.user_data['withdraw_method'] = method
            
            user_id = query.from_user.id
            balance = self.db.get_user_balance(user_id)
            min_withdraw = self.db.get_min_withdraw()
            
            await query.edit_message_text(
                self.utils.format_withdraw_amount_input(method, balance, min_withdraw),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_back_keyboard()
            )
            
            # Set waiting for amount
            context.user_data['waiting_for_withdraw_amount'] = True
            
        except Exception as e:
            logger.error(f"❌ Withdraw method error: {e}")
    
    # ================================================
    # SUPPORT
    # ================================================
    
    async def _support(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show support info"""
        try:
            query = update.callback_query
            
            await query.edit_message_text(
                self.utils.format_support_info(),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_support_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ Support error: {e}")
    
    # ================================================
    # BACK
    # ================================================
    
    async def _back(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle back button"""
        try:
            query = update.callback_query
            
            # Clear context data
            context.user_data.pop('selected_service', None)
            context.user_data.pop('selected_country', None)
            context.user_data.pop('numbers', None)
            context.user_data.pop('withdraw_method', None)
            context.user_data.pop('withdraw_amount', None)
            
            await self._main_menu(update, context)
            
        except Exception as e:
            logger.error(f"❌ Back error: {e}")

# ====================================================
# END OF FILE
# 🦄 Infinity X Number Bot - inline.py
# ====================================================
