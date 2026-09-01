"""
====================================================
🦄 INFINITY X NUMBER BOT - ADMIN PANEL FILE
====================================================
All admin panel operations for the bot
====================================================
"""

import logging
import asyncio
from datetime import datetime
from typing import Dict, Optional, List
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.constants import ParseMode  # ← এই লাইন যোগ করুন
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
# ADMIN PANEL CLASS
# ====================================================
class AdminPanel:
    """Admin panel operations for Infinity X Number Bot"""
    
    def __init__(self, db: Database, api: VoltxSMSAPI, utils: Utils):
        self.db = db
        self.api = api
        self.utils = utils
        logger.info("✅ Admin Panel initialized successfully!")
    
    # ================================================
    # ADMIN COMMAND
    # ================================================
    
    async def admin_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /admin command"""
        try:
            user = update.effective_user
            user_id = user.id
            
            # Check if user is admin
            if user_id not in config.ADMIN_IDS:
                await update.message.reply_text(
                    "❌ You are not authorized to access admin panel!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Send admin welcome
            await update.message.reply_text(
                self.utils.format_admin_welcome(),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_admin_main_menu_keyboard()
            )
            
            logger.info(f"🔐 Admin {user_id} accessed admin panel")
            
        except Exception as e:
            logger.error(f"❌ Admin command error: {e}")
            await update.message.reply_text(
                "❌ Could not load admin panel. Please try again.",
                parse_mode=ParseMode.HTML
            )
    
    # ================================================
    # USER MANAGEMENT
    # ================================================
    
    async def user_management(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle user management menu"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Get stats
            total_users = self.db.count_users()
            active_users = self.db.count_active_users()
            
            await query.edit_message_text(
                self.utils.format_user_management_menu(total_users, active_users),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_user_management_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ User management error: {e}")
    
    # ================================================
    # BROADCAST
    # ================================================
    
    async def broadcast_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle broadcast menu"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            await query.edit_message_text(
                self.utils.format_broadcast_input(),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_back_keyboard()
            )
            
            # Set waiting for broadcast message
            context.user_data['waiting_for_broadcast'] = True
            
        except Exception as e:
            logger.error(f"❌ Broadcast menu error: {e}")
    
    async def confirm_broadcast(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Confirm and send broadcast"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Get broadcast message
            message = context.user_data.get('broadcast_message')
            if not message:
                await query.edit_message_text(
                    "❌ No broadcast message found!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Get all users
            users = self.db.get_all_users()
            total_users = len(users)
            
            if total_users == 0:
                await query.edit_message_text(
                    "❌ No users to broadcast to!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Send progress message
            progress_msg = await query.edit_message_text(
                f"⏳ Sending broadcast to {total_users} users...\n"
                f"🔄 Progress: 0/{total_users}",
                parse_mode=ParseMode.HTML
            )
            
            # Send broadcast
            sent = 0
            failed = 0
            
            for i, user in enumerate(users):
                try:
                    await context.bot.send_message(
                        chat_id=user['user_id'],
                        text=self.utils.format_broadcast_message(message),
                        parse_mode=ParseMode.HTML
                    )
                    sent += 1
                except Exception as e:
                    logger.warning(f"⚠️ Could not send to user {user['user_id']}: {e}")
                    failed += 1
                
                # Update progress every 10 users
                if (i + 1) % 10 == 0 or (i + 1) == total_users:
                    try:
                        await progress_msg.edit_text(
                            f"⏳ Sending broadcast to {total_users} users...\n"
                            f"🔄 Progress: {i + 1}/{total_users}\n"
                            f"✅ Sent: {sent}\n"
                            f"❌ Failed: {failed}",
                            parse_mode=ParseMode.HTML
                        )
                    except:
                        pass
                
                # Small delay to avoid rate limiting
                await asyncio.sleep(0.05)
            
            # Save broadcast record
            self.db.add_broadcast(
                admin_id=query.from_user.id,
                message=message,
                sent=sent,
                failed=failed
            )
            
            # Send completion message
            await progress_msg.edit_text(
                self.utils.format_broadcast_report(sent, failed),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_admin_back_keyboard()
            )
            
            # Clear broadcast data
            context.user_data.pop('broadcast_message', None)
            
            logger.info(f"📢 Broadcast sent by admin {query.from_user.id}: {sent} sent, {failed} failed")
            
        except Exception as e:
            logger.error(f"❌ Confirm broadcast error: {e}")
    
    async def cancel_broadcast(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Cancel broadcast"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Clear broadcast data
            context.user_data.pop('broadcast_message', None)
            context.user_data.pop('waiting_for_broadcast', None)
            
            await query.edit_message_text(
                "❌ Broadcast cancelled!",
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_admin_back_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ Cancel broadcast error: {e}")
    
    # ================================================
    # MAINTENANCE MODE
    # ================================================
    
    async def maintenance_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle maintenance mode menu"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Get current status
            is_enabled = self.db.is_maintenance_mode()
            
            await query.edit_message_text(
                self.utils.format_maintenance_menu(is_enabled),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_maintenance_keyboard(is_enabled)
            )
            
        except Exception as e:
            logger.error(f"❌ Maintenance menu error: {e}")
    
    async def toggle_maintenance(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Toggle maintenance mode"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Toggle status
            current = self.db.is_maintenance_mode()
            new_status = not current
            
            self.db.set_maintenance_mode(new_status)
            
            await query.edit_message_text(
                self.utils.format_maintenance_toggled(new_status),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_admin_back_keyboard()
            )
            
            # Notify admins
            await self._notify_admins(
                context,
                f"🔧 Maintenance mode has been {'ENABLED' if new_status else 'DISABLED'} by admin {query.from_user.first_name}"
            )
            
            logger.info(f"🔧 Maintenance mode toggled by admin {query.from_user.id}: {new_status}")
            
        except Exception as e:
            logger.error(f"❌ Toggle maintenance error: {e}")
    
    # ================================================
    # WITHDRAW MANAGEMENT
    # ================================================
    
    async def withdraw_ar_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle withdraw approve/reject menu"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Get pending withdraws
            pending = self.db.get_pending_withdraws()
            
            if not pending:
                await query.edit_message_text(
                    "✅ No pending withdraw requests!",
                    parse_mode=ParseMode.HTML,
                    reply_markup=self.utils.get_admin_back_keyboard()
                )
                return
            
            # Show first pending request
            request = pending[0]
            context.user_data['withdraw_list'] = pending
            context.user_data['withdraw_index'] = 0
            
            await self._show_withdraw_request(update, context, request)
            
        except Exception as e:
            logger.error(f"❌ Withdraw AR menu error: {e}")
    
    async def _show_withdraw_request(self, update: Update, context: ContextTypes.DEFAULT_TYPE, request: Dict):
        """Show a withdraw request to admin"""
        try:
            query = update.callback_query
            
            await query.edit_message_text(
                self.utils.format_withdraw_request_display(request),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_withdraw_action_keyboard(request['_id'])
            )
            
        except Exception as e:
            logger.error(f"❌ Show withdraw request error: {e}")
    
    async def approve_withdraw(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Approve a withdraw request"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Get request ID from callback data
            request_id = query.data.replace('approve_withdraw_', '')
            
            # Approve in database
            if self.db.approve_withdraw(request_id):
                # Get request details
                request = self.db.get_withdraw_request(request_id)
                
                # Notify user
                user_id = request.get('user_id')
                amount = request.get('amount')
                method = request.get('method')
                
                await context.bot.send_message(
                    chat_id=user_id,
                    text=self.utils.format_withdraw_approved(amount, method),
                    parse_mode=ParseMode.HTML,
                    reply_markup=self.utils.get_main_menu_keyboard()
                )
                
                # Notify admin
                await query.edit_message_text(
                    f"✅ Withdraw request approved!\n"
                    f"👤 User: {request.get('username')}\n"
                    f"💰 Amount: {amount} TK\n"
                    f"📱 Method: {method}",
                    parse_mode=ParseMode.HTML,
                    reply_markup=self.utils.get_admin_back_keyboard()
                )
                
                logger.info(f"✅ Withdraw approved by admin {query.from_user.id}: {request_id}")
                
                # Refresh list
                await self.withdraw_ar_menu(update, context)
                
        except Exception as e:
            logger.error(f"❌ Approve withdraw error: {e}")
    
    async def reject_withdraw(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Reject a withdraw request"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Get request ID from callback data
            request_id = query.data.replace('reject_withdraw_', '')
            
            # Reject in database
            if self.db.reject_withdraw(request_id):
                # Get request details
                request = self.db.get_withdraw_request(request_id)
                
                # Notify user
                user_id = request.get('user_id')
                amount = request.get('amount')
                method = request.get('method')
                
                await context.bot.send_message(
                    chat_id=user_id,
                    text=self.utils.format_withdraw_rejected(amount, method),
                    parse_mode=ParseMode.HTML,
                    reply_markup=self.utils.get_main_menu_keyboard()
                )
                
                # Notify admin
                await query.edit_message_text(
                    f"❌ Withdraw request rejected!\n"
                    f"👤 User: {request.get('username')}\n"
                    f"💰 Amount: {amount} TK",
                    parse_mode=ParseMode.HTML,
                    reply_markup=self.utils.get_admin_back_keyboard()
                )
                
                logger.info(f"❌ Withdraw rejected by admin {query.from_user.id}: {request_id}")
                
                # Refresh list
                await self.withdraw_ar_menu(update, context)
                
        except Exception as e:
            logger.error(f"❌ Reject withdraw error: {e}")
    
    # ================================================
    # SYSTEM CONFIGURATION
    # ================================================
    
    async def system_config_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle system configuration menu"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            await query.edit_message_text(
                self.utils.format_system_config_menu(),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_system_config_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ System config menu error: {e}")
    
    # ================================================
    # FORCE JOIN CONFIG
    # ================================================
    
    async def force_join_config(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle force join configuration"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            channel_id = self.db.get_channel_id()
            channel_link = self.db.get_channel_link()
            
            await query.edit_message_text(
                self.utils.format_force_join_config(channel_id, channel_link),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_force_join_config_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ Force join config error: {e}")
    
    async def set_force_join_id(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Set force join channel ID"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            await query.edit_message_text(
                "📝 Please send the Channel/Group ID:\n"
                "Example: -1003936773282",
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_back_keyboard()
            )
            
            context.user_data['waiting_for_force_join_id'] = True
            
        except Exception as e:
            logger.error(f"❌ Set force join ID error: {e}")
    
    async def set_force_join_link(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Set force join channel link"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            await query.edit_message_text(
                "📝 Please send the Channel/Group Link:\n"
                "Example: https://t.me/yourchannel",
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_back_keyboard()
            )
            
            context.user_data['waiting_for_force_join_link'] = True
            
        except Exception as e:
            logger.error(f"❌ Set force join link error: {e}")
    
    # ================================================
    # OTP GROUP CONFIG
    # ================================================
    
    async def otp_group_config(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle OTP group configuration"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            group_id = self.db.get_otp_group_id()
            
            await query.edit_message_text(
                self.utils.format_otp_group_config(group_id),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_otp_group_config_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ OTP group config error: {e}")
    
    async def set_otp_group_id(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Set OTP group ID"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            await query.edit_message_text(
                "📝 Please send the OTP Group ID:\n"
                "Example: -1001234567890",
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_back_keyboard()
            )
            
            context.user_data['waiting_for_otp_group_id'] = True
            
        except Exception as e:
            logger.error(f"❌ Set OTP group ID error: {e}")
    
    # ================================================
    # API KEY CONFIG
    # ================================================
    
    async def api_key_config(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle API key configuration"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            api_key = self.db.get_api_key()
            
            await query.edit_message_text(
                self.utils.format_api_key_config(api_key),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_api_key_config_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ API key config error: {e}")
    
    async def set_api_key(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Set API key"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            await query.edit_message_text(
                "📝 Please send your VoltxSMS API Key:",
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_back_keyboard()
            )
            
            context.user_data['waiting_for_api_key'] = True
            
        except Exception as e:
            logger.error(f"❌ Set API key error: {e}")
    
    # ================================================
    # RATE CONFIG
    # ================================================
    
    async def rate_config(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle rate configuration"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            current_rate = self.db.get_otp_rate()
            min_withdraw = self.db.get_min_withdraw()
            cooldown = self.db.get_cooldown()
            
            await query.edit_message_text(
                self.utils.format_rate_config(current_rate, min_withdraw, cooldown),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_rate_config_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ Rate config error: {e}")
    
    async def set_otp_rate(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Set OTP rate"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            await query.edit_message_text(
                "📝 Please enter the new OTP rate:\n"
                "Example: 0.40",
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_back_keyboard()
            )
            
            context.user_data['waiting_for_otp_rate'] = True
            
        except Exception as e:
            logger.error(f"❌ Set OTP rate error: {e}")
    
    # ================================================
    # COUNTRY MANAGER
    # ================================================
    
    async def country_manager(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle country manager menu"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            countries = self.db.get_all_countries()
            active_countries = self.db.get_active_countries()
            
            await query.edit_message_text(
                self.utils.format_country_manager(countries, active_countries),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_country_manager_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ Country manager error: {e}")
    
    # ================================================
    # SERVICE MANAGER
    # ================================================
    
    async def service_manager(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle service manager menu"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            services = self.db.get_all_services()
            active_services = self.db.get_active_services()
            
            await query.edit_message_text(
                self.utils.format_service_manager(services, active_services),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_service_manager_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ Service manager error: {e}")
    
    # ================================================
    # RANGE MANAGER
    # ================================================
    
    async def range_manager(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle range manager menu"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Get service from callback data
            service = query.data.replace('range_manager_', '')
            context.user_data['range_service'] = service
            
            ranges = self.db.get_ranges_by_service(service)
            
            await query.edit_message_text(
                self.utils.format_range_manager(service, ranges),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_range_manager_keyboard(service, ranges)
            )
            
        except Exception as e:
            logger.error(f"❌ Range manager error: {e}")
    
    async def add_range(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Add range"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            service = context.user_data.get('range_service', '')
            
            await query.edit_message_text(
                f"📝 Please send the range for {service}:\n"
                "Example: 38267XXX",
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_back_keyboard()
            )
            
            context.user_data['waiting_for_range_add'] = True
            
        except Exception as e:
            logger.error(f"❌ Add range error: {e}")
    
    async def remove_range(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Remove range"""
        try:
            query = update.callback_query
            await query.answer()
            
            # Check if user is admin
            if query.from_user.id not in config.ADMIN_IDS:
                await query.edit_message_text(
                    "❌ You are not authorized!",
                    parse_mode=ParseMode.HTML
                )
                return
            
            # Get range data from callback
            data = query.data.replace('remove_range_', '')
            parts = data.split('_')
            
            if len(parts) == 2:
                rid = parts[0]
                service = parts[1]
                
                if self.db.delete_range(rid, service):
                    await query.edit_message_text(
                        f"✅ Range {rid}XXX removed successfully!",
                        parse_mode=ParseMode.HTML,
                        reply_markup=self.utils.get_admin_back_keyboard()
                    )
                    
                    logger.info(f"🗑️ Range {rid}XXX removed by admin {query.from_user.id}")
                else:
                    await query.edit_message_text(
                        "❌ Could not remove range. Please try again.",
                        parse_mode=ParseMode.HTML,
                        reply_markup=self.utils.get_admin_back_keyboard()
                    )
            
        except Exception as e:
            logger.error(f"❌ Remove range error: {e}")
    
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
    
    async def back_to_admin_menu(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Back to admin main menu"""
        try:
            query = update.callback_query
            await query.answer()
            
            await query.edit_message_text(
                self.utils.format_admin_welcome(),
                parse_mode=ParseMode.HTML,
                reply_markup=self.utils.get_admin_main_menu_keyboard()
            )
            
        except Exception as e:
            logger.error(f"❌ Back to admin menu error: {e}")

# ====================================================
# END OF FILE
# 🦄 Infinity X Number Bot - admin.py
# ====================================================
