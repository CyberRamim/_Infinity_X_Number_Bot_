"""
📊 Logger System
ফিচার: লগিং সিস্টেম
"""

import logging
from datetime import datetime
import sys

# ============================================
# 📊 Logger Setup
# ============================================

def setup_logger(name: str = "number_bot", level: str = "INFO") -> logging.Logger:
    """
    📊 লগার সেটআপ
    """
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        logger.setLevel(getattr(logging, level.upper(), logging.INFO))
        
        # Console Handler
        console = logging.StreamHandler(sys.stdout)
        console.setLevel(getattr(logging, level.upper(), logging.INFO))
        
        # Format
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console.setFormatter(formatter)
        
        logger.addHandler(console)
    
    return logger

# ============================================
# 🌐 Global Logger
# ============================================

logger = setup_logger("number_bot")

def log_action(action: str, user_id: int = None, details: str = None):
    """
    📝 অ্যাকশন লগ
    """
    msg = f"ACTION: {action}"
    if user_id:
        msg += f" | USER: {user_id}"
    if details:
        msg += f" | DETAILS: {details}"
    
    logger.info(msg)
