import asyncio
import logging
import aiohttp
from typing import Dict, Any, Optional, List
from config import (
    VOLTXSMS_BASE_URL,
    VOLTXSMS_M_TOKEN,
    VOLTXSMS_GET_NUM_URL,
    VOLTXSMS_GET_OTP_URL,
    VOLTXSMS_CANCEL_URL,
    VOLTXSMS_BALANCE_URL,
    VOLTXSMS_SERVICES_URL,
    OTP_WAIT_TIMEOUT,
    MONITOR_INTERVAL_SECONDS
)

logger = logging.getLogger("VoltxSMS_API_Engine")

class VoltxSMSAPI:
    """
    =============================================================================
    🚀 MASTER VOLTXSMS DUAL-TOKEN & HIGH-SPEED OTP ENGINE
    Supports Standard VoltxSMS API Key & Direct Bearer Session (M-Token ey...).
    Handles Asynchronous Requests, 1.5s Real-Time OTP Fetching, Cancellation & Errors.
    =============================================================================
    """

    def __init__(self, primary_token: Optional[str] = None):
        self.token = primary_token or VOLTXSMS_M_TOKEN
        self.base_url = VOLTXSMS_BASE_URL or "https://voltxsms.com/api"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
            "Content-Type": "application/json"
        }
        
        # Attach Bearer Header if M-Token (JWT ey...) format detected
        if self.token and self.token.startswith("ey"):
            self.headers["Authorization"] = f"Bearer {self.token}"

    def set_token(self, new_token: str) -> None:
        """Dynamically updates active authentication token."""
        self.token = new_token
        if new_token.startswith("ey"):
            self.headers["Authorization"] = f"Bearer {new_token}"
        elif "Authorization" in self.headers:
            del self.headers["Authorization"]

    async def _send_request(
        self, 
        method: str, 
        url: str, 
        params: Optional[Dict[str, Any]] = None, 
        json_data: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Executes robust HTTP requests with 3x retry logic and error handling.
        """
        if not params:
            params = {}
        
        # Inject token into URL parameters for legacy endpoint support
        if self.token and not self.token.startswith("ey"):
            params["token"] = self.token
            params["api_key"] = self.token

        async with aiohttp.ClientSession() as session:
            for attempt in range(1, 4):  # 3 Automatic Retries
                try:
                    async with session.request(
                        method=method,
                        url=url,
                        params=params,
                        json=json_data,
                        headers=self.headers,
                        timeout=aiohttp.ClientTimeout(total=10)
                    ) as response:
                        
                        if response.status in (200, 201):
                            try:
                                data = await response.json()
                                return {"success": True, "data": data, "status_code": response.status}
                            except Exception:
                                raw_text = await response.text()
                                return {"success": True, "data": {"raw": raw_text}, "status_code": response.status}
                        
                        elif response.status in (401, 403):
                            logger.error(f"❌ VoltxSMS Auth Failed (HTTP {response.status}). Invalid Token!")
                            return {
                                "success": False, 
                                "message": "Invalid or Expired VoltxSMS Token/M-Token!", 
                                "error": "Invalid or Expired VoltxSMS Token/M-Token!",
                                "status_code": response.status
                            }
                        
                        else:
                            logger.warning(f"⚠️ VoltxSMS Request Warning (Attempt {attempt}): HTTP {response.status}")
                            
                except Exception as e:
                    logger.error(f"❌ VoltxSMS Network Exception (Attempt {attempt}): {e}")
                
                await asyncio.sleep(0.5)

        return {"success": False, "message": "VoltxSMS Server Unreachable or Timeout", "error": "Server Unreachable"}

    # =========================================================================
    # 📱 NUMBER ACQUISITION ENGINE
    # =========================================================================
    async def get_number(self, country_code: str, service_code: str) -> Dict[str, Any]:
        """
        Fetches an active virtual number from VoltxSMS for requested service and country.
        """
        logger.info(f"🌐 Fetching VoltxSMS number for Country: {country_code}, Service: {service_code}")
        
        payload = {
            "country": country_code.lower(),
            "service": service_code.lower(),
            "action": "get_number"
        }

        target_url = VOLTXSMS_GET_NUM_URL or f"{self.base_url}/get_number"
        res = await self._send_request("GET", target_url, params=payload)

        if res["success"]:
            data = res["data"]
            
            # Universal Flexible Parsing for VoltxSMS API Formats
            order_id = data.get("id") or data.get("order_id") or data.get("tzid")
            phone_number = data.get("number") or data.get("phone") or data.get("phone_number")
            used_range = data.get("range") or data.get("line") or "Standard VIP"

            if order_id and phone_number:
                # Standardize Phone Formatting
                clean_phone = str(phone_number).replace("+", "").strip()
                return {
                    "success": True,
                    "order_id": str(order_id),
                    "phone_number": f"+{clean_phone}",
                    "raw_number": clean_phone,
                    "country": country_code,
                    "service": service_code,
                    "used_range": used_range
                }
            
            # API responded but no available numbers
            error_msg = data.get("message") or data.get("error") or "No numbers available for selected range/country!"
            return {"success": False, "message": error_msg, "error": error_msg}

        return {"success": False, "message": res.get("message", "Failed to contact VoltxSMS API"), "error": res.get("error")}

    # =========================================================================
    # 🔑 LIVE 1.5s OTP POLLING ENGINE
    # =========================================================================
    async def check_otp(self, order_id: str) -> Dict[str, Any]:
        """
        Polls VoltxSMS servers to retrieve received OTP code for specified order ID.
        """
        params = {
            "order_id": order_id,
            "id": order_id,
            "action": "get_otp"
        }

        target_url = VOLTXSMS_GET_OTP_URL or f"{self.base_url}/get_otp"
        res = await self._send_request("GET", target_url, params=params)

        if res["success"]:
            data = res["data"]
            
            # Universal Parsing for OTP Responses
            status = str(data.get("status", "")).lower()
            otp_code = data.get("otp") or data.get("code") or data.get("sms")

            if otp_code and str(otp_code).strip() not in ("None", "WAITING", "PENDING", ""):
                clean_otp = str(otp_code).strip()
                return {
                    "success": True,
                    "status": "RECEIVED",
                    "otp": clean_otp,
                    "otp_code": clean_otp,
                    "full_sms": data.get("full_sms", clean_otp)
                }
            
            if status in ("canceled", "cancelled", "expired", "timeout"):
                return {"success": False, "status": "EXPIRED", "message": "Order expired or canceled on provider end."}

            return {"success": False, "status": "WAITING", "otp": None, "otp_code": None}

        return {"success": False, "status": "ERROR", "message": res.get("message", "Polling Error")}

    # =========================================================================
    # ⏱️ ASYNC OTP POLLING LOOP (1.5s Speed Engine)
    # =========================================================================
    async def poll_otp_loop(self, order_id: str, timeout: int = OTP_WAIT_TIMEOUT) -> Dict[str, Any]:
        """
        High-speed async continuous monitoring loop for fast OTP delivery.
        """
        start_time = asyncio.get_event_loop().time()
        
        while (asyncio.get_event_loop().time() - start_time) < timeout:
            result = await self.check_otp(order_id)
            
            if result["success"] and result["status"] == "RECEIVED":
                return result
            
            if result.get("status") == "EXPIRED":
                return result

            await asyncio.sleep(MONITOR_INTERVAL_SECONDS)

        return {"success": False, "status": "TIMEOUT", "message": "OTP waiting period expired."}

    # =========================================================================
    # ❌ CANCEL & REFUND ENGINE
    # =========================================================================
    async def cancel_number(self, order_id: str) -> Dict[str, Any]:
        """
        Cancels active order and releases reservation on VoltxSMS provider system.
        """
        logger.info(f"🚫 Canceling VoltxSMS Order ID: {order_id}")
        
        payload = {
            "order_id": order_id,
            "id": order_id,
            "action": "cancel"
        }

        target_url = VOLTXSMS_CANCEL_URL or f"{self.base_url}/cancel"
        res = await self._send_request("POST", target_url, json_data=payload, params=payload)

        if res["success"]:
            return {"success": True, "message": "Order successfully canceled."}
        
        return {"success": False, "message": res.get("message", "Unable to cancel order at this moment.")}

    # =========================================================================
    # 💳 ACCOUNT BALANCE & SERVICES MONITORING ENGINE
    # =========================================================================
    async def get_account_balance(self) -> Dict[str, Any]:
        """
        Retrieves current account balance from VoltxSMS API.
        """
        target_url = VOLTXSMS_BALANCE_URL or f"{self.base_url}/user/balance"
        res = await self._send_request("GET", target_url)

        if res["success"]:
            data = res["data"]
            balance = data.get("balance") or data.get("amount") or 0.0
            return {"success": True, "balance": float(balance)}

        return {"success": False, "balance": 0.0, "message": res.get("message", "Failed to get balance")}

    async def get_available_services(self) -> List[Dict[str, Any]]:
        """
        Fetches live list of available services & stock counts from VoltxSMS.
        """
        target_url = VOLTXSMS_SERVICES_URL or f"{self.base_url}/services"
        res = await self._send_request("GET", target_url)

        if res["success"] and isinstance(res["data"], list):
            return res["data"]

        return []

# Singleton Instance Creation
voltx_api = VoltxSMSAPI()
    
