import aiohttp
import asyncio
import logging
from typing import Dict, Any, Optional, List
from config import VOLTX_BASE_URL
from database import db

# Configure Logger for API Debugging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("VoltxAPI")

class VoltxSMSAPI:
    def __init__(self) -> None:
        """
        Initialize VoltxSMS API Engine with Base URL and default headers.
        """
        self.base_url = VOLTX_BASE_URL.rstrip('/')

    async def _get_auth_headers(self) -> Dict[str, str]:
        """
        Fetch current VoltxSMS Bearer M Token directly from Database settings.
        """
        settings = await db.get_settings()
        token = settings.get("voltx_token", "")
        
        # Format token appropriately with Bearer if not present
        if token and not token.startswith("Bearer "):
            auth_token = f"Bearer {token}"
        else:
            auth_token = token

        return {
            "Authorization": auth_token,
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }

    # ==========================================================================
    # MULTI-RANGE NUMBER FETCHING WITH AUTO-FAILOVER
    # ==========================================================================
    async def get_number(self, country_code: str, service_code: str) -> Dict[str, Any]:
        """
        Fetch phone number for a specific country and service.
        Iterates sequentially over up to 10 admin-configured ranges for the country.
        If a range is exhausted or returns no numbers, seamlessly switches to the next range.
        """
        headers = await self._get_auth_headers()
        ranges = await db.get_country_ranges(country_code)

        # Fallback if no ranges are configured specifically for the country
        if not ranges:
            ranges = [None]  # Try standard purchase without specific range filter

        async with aiohttp.ClientSession() as session:
            for range_index, target_range in enumerate(ranges, start=1):
                try:
                    logger.info(f"Attempting order for {country_code} ({service_code}) - Range [{range_index}/{len(ranges)}]: {target_range}")
                    
                    payload = {
                        "country": country_code.upper(),
                        "service": service_code.lower()
                    }
                    if target_range:
                        payload["range"] = str(target_range).strip()

                    url = f"{self.base_url}/get-number"
                    
                    async with session.post(url, json=payload, headers=headers, timeout=15) as response:
                        if response.status == 200:
                            data = await response.json()
                            
                            # Check response status or presence of phone number
                            if data.get("status") == "success" or data.get("phone") or data.get("number"):
                                phone_number = data.get("phone") or data.get("number") or data.get("phone_number")
                                order_id = data.get("id") or data.get("order_id") or data.get("tzid")
                                
                                logger.info(f"Successfully obtained number {phone_number} on Range: {target_range}")
                                return {
                                    "success": True,
                                    "phone_number": str(phone_number),
                                    "order_id": str(order_id),
                                    "used_range": target_range,
                                    "raw_data": data
                                }
                            else:
                                logger.warning(f"Range {target_range} returned empty/error: {data.get('message', 'No stock')}")
                        else:
                            resp_text = await response.text()
                            logger.warning(f"API HTTP {response.status} on Range {target_range}: {resp_text}")

                except asyncio.TimeoutError:
                    logger.error(f"Timeout occurred while trying range {target_range}")
                except Exception as e:
                    logger.error(f"Exception on range {target_range}: {str(e)}")

                # Small delay before failing over to the next range to prevent rate limits
                await asyncio.sleep(0.5)

        return {
            "success": False,
            "message": "No stock available across all configured ranges or API connection issue."
        }

    # ==========================================================================
    # OTP POLLING & CHECKING ENGINE
    # ==========================================================================
    async def check_otp(self, order_id: str) -> Dict[str, Any]:
        """
        Poll VoltxSMS API for arriving OTP code corresponding to an active Order ID.
        """
        headers = await self._get_auth_headers()
        url = f"{self.base_url}/get-sms"
        payload = {"order_id": str(order_id), "tzid": str(order_id)}

        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(url, json=payload, headers=headers, timeout=10) as response:
                    if response.status == 200:
                        data = await response.json()
                        sms_code = data.get("sms") or data.get("code") or data.get("otp")
                        
                        if sms_code and str(sms_code).strip() != "" and str(sms_code).lower() != "null":
                            return {
                                "success": True,
                                "otp": str(sms_code).strip(),
                                "raw_data": data
                            }
                        return {
                            "success": False,
                            "status": "WAITING",
                            "message": "OTP not received yet."
                        }
                    else:
                        return {
                            "success": False,
                            "status": "WAITING",
                            "message": f"HTTP Error {response.status}"
                        }
            except Exception as e:
                logger.error(f"Error checking OTP for order {order_id}: {str(e)}")
                return {
                    "success": False,
                    "status": "ERROR",
                    "message": str(e)
                }

    # ==========================================================================
    # ORDER CANCELLATION & REFUND
    # ==========================================================================
    async def cancel_number(self, order_id: str) -> Dict[str, Any]:
        """
        Cancel an active number order on VoltxSMS.
        """
        headers = await self._get_auth_headers()
        url = f"{self.base_url}/cancel-number"
        payload = {"order_id": str(order_id), "tzid": str(order_id)}

        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(url, json=payload, headers=headers, timeout=10) as response:
                    if response.status == 200:
                        data = await response.json()
                        return {
                            "success": True,
                            "message": "Order cancelled successfully.",
                            "raw_data": data
                        }
                    return {
                        "success": False,
                        "message": f"Failed to cancel order. HTTP {response.status}"
                    }
            except Exception as e:
                logger.error(f"Error cancelling order {order_id}: {str(e)}")
                return {
                    "success": False,
                    "message": str(e)
                }

# Initialize global VoltxSMS API Client Object
voltx_api = VoltxSMSAPI()
          
