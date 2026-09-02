"""
====================================================
🦄 INFINITY X NUMBER BOT - API FILE
====================================================
All VoltxSMS API operations for the bot
====================================================
"""

import os
import logging
import requests
import json
import time
import re
from typing import Dict, List, Optional, Any
from datetime import datetime
import asyncio

# ====================================================
# LOGGING SETUP
# ====================================================
logger = logging.getLogger(__name__)

# ====================================================
# VOLTXSMS API CLASS
# ====================================================
class VoltxSMSAPI:
    """VoltxSMS API operations for Infinity X Number Bot"""
    
    def __init__(self, api_key: str, api_url: str = None):
        """Initialize API connection"""
        self.api_key = api_key
        self.base_url = api_url or f"https://api.2oo9.cloud/{api_key}/tnevs/@public/api"
        self.headers = {
            "mauthapi": api_key,
            "Content-Type": "application/json",
            "User-Agent": "InfinityXNumberBot/1.0"
        }
        self.session = requests.Session()
        self.session.headers.update(self.headers)
        self.timeout = 30
        self.max_retries = 3
        self.retry_delay = 2
        
        logger.info("✅ VoltxSMS API initialized successfully!")
        logger.info(f"📎 API Base URL: {self.base_url}")
    
    # ================================================
    # CONNECTION CHECK
    # ================================================
    
    def check_connection(self) -> bool:
        """Check if API connection is working"""
        try:
            response = self._make_request('GET', '/balance')
            if response and response.get('meta', {}).get('code') == 200:
                logger.info("✅ API connection verified!")
                return True
            else:
                logger.warning("⚠️ API connection failed!")
                return False
        except Exception as e:
            logger.error(f"❌ API connection error: {e}")
            return False
    
    # ================================================
    # REQUEST HANDLER
    # ================================================
    
    def _make_request(
        self,
        method: str,
        endpoint: str,
        data: Dict = None,
        params: Dict = None,
        retry: int = 0
    ) -> Optional[Dict]:
        """Make HTTP request to API with retry logic"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            logger.debug(f"📡 API Request: {method} {endpoint}")
            
            if method.upper() == 'GET':
                response = self.session.get(
                    url,
                    params=params,
                    timeout=self.timeout
                )
            elif method.upper() == 'POST':
                response = self.session.post(
                    url,
                    json=data,
                    timeout=self.timeout
                )
# Check if response is JSON
try:
    result = response.json()
except Exception as json_err:
    logger.error(f"❌ Non-JSON Response (Status Code {response.status_code}): {response.text[:300]}")
    return {
        'meta': {'code': response.status_code, 'status': 'invalid_json'},
        'message': f"Server returned non-JSON response: {response.status_code}"
    }

            
            # Check response status
            if response.status_code == 200:
                return result
            elif response.status_code == 429:
                logger.warning("⚠️ Rate limit exceeded! Waiting...")
                if retry < self.max_retries:
                    time.sleep(self.retry_delay * (retry + 1))
                    return self._make_request(method, endpoint, data, params, retry + 1)
                return {'meta': {'code': 429, 'status': 'rate_limit'}}
            else:
                logger.error(f"❌ API error {response.status_code}: {result}")
                return result
                
        except requests.exceptions.Timeout:
            logger.error(f"❌ Request timeout: {endpoint}")
            if retry < self.max_retries:
                time.sleep(self.retry_delay * (retry + 1))
                return self._make_request(method, endpoint, data, params, retry + 1)
            return {'meta': {'code': 408, 'status': 'timeout'}}
            
        except requests.exceptions.RequestException as e:
            logger.error(f"❌ Request error: {e}")
            if retry < self.max_retries:
                time.sleep(self.retry_delay * (retry + 1))
                return self._make_request(method, endpoint, data, params, retry + 1)
            return None
            
        except Exception as e:
            logger.error(f"❌ Unexpected error: {e}")
            return None
    
    # ================================================
    # NUMBER OPERATIONS
    # ================================================
    
    def get_number(self, rid: str) -> Dict:
        """
        Get a number from VoltxSMS API
        
        Args:
            rid: Range ID (e.g., "38267" for "38267XXX")
            
        Returns:
            Dict with number data or error
        """
        try:
            logger.info(f"📱 Getting number for rid: {rid}")
            
            response = self._make_request(
                'POST',
                '/getnum',
                data={'rid': str(rid)}
            )
            
            if not response:
                return {
                    'status': False,
                    'error': 'No response from API'
                }
            
            # Check meta code
            meta = response.get('meta', {})
            if meta.get('code') == 200:
                data = response.get('data', {})
                return {
                    'status': True,
                    'number': data.get('full_number', ''),
                    'national_number': data.get('national_number', ''),
                    'no_plus_number': data.get('no_plus_number', ''),
                    'country': data.get('country', 'Unknown'),
                    'operator': data.get('operator', 'Unknown'),
                    'rid': response.get('rid', rid),
                    'message': response.get('message', 'Number allocated')
                }
            else:
                return {
                    'status': False,
                    'error': response.get('message', 'Unknown error'),
                    'code': meta.get('code'),
                    'status_text': meta.get('status', 'error')
                }
                
        except Exception as e:
            logger.error(f"❌ Error getting number: {e}")
            return {
                'status': False,
                'error': str(e)
            }
    
    # ================================================
    # OTP OPERATIONS
    # ================================================
    
    def check_otp(self, number: str) -> Dict:
        """
        Check OTP for a specific number
        
        Args:
            number: Phone number to check OTP for
            
        Returns:
            Dict with OTP data or error
        """
        try:
            logger.debug(f"🔍 Checking OTP for number: {number}")
            
            response = self._make_request(
                'GET',
                '/success-otp'
            )
            
            if not response:
                return {
                    'status': False,
                    'error': 'No response from API'
                }
            
            # Check meta code
            meta = response.get('meta', {})
            if meta.get('code') == 200:
                data = response.get('data', {})
                otps = data.get('otps', [])
                
                # Clean number (remove + and spaces)
                clean_number = number.replace('+', '').replace(' ', '')
                
                # Find OTP for this number
                for otp in otps:
                    otp_number = otp.get('number', '')
                    if otp_number == clean_number or otp_number in number:
                        message = otp.get('message', '')
                        
                        # Extract OTP code from message
                        code = self._extract_otp_from_message(message)
                        
                        if code:
                            return {
                                'status': True,
                                'code': code,
                                'otp_id': otp.get('otp_id', ''),
                                'message': message,
                                'time': otp.get('time', 0)
                            }
                
                return {
                    'status': False,
                    'error': 'OTP not found yet',
                    'code': None
                }
            else:
                return {
                    'status': False,
                    'error': response.get('message', 'Unknown error'),
                    'code': meta.get('code')
                }
                
        except Exception as e:
            logger.error(f"❌ Error checking OTP: {e}")
            return {
                'status': False,
                'error': str(e)
            }
    
    def wait_for_otp(
        self,
        number: str,
        timeout: int = 120,
        check_interval: int = 3
    ) -> Dict:
        """
        Wait for OTP to arrive
        
        Args:
            number: Phone number to wait for
            timeout: Maximum wait time in seconds
            check_interval: Time between checks in seconds
            
        Returns:
            Dict with OTP data or error
        """
        try:
            logger.info(f"⏳ Waiting for OTP for number: {number}")
            start_time = time.time()
            
            while time.time() - start_time < timeout:
                result = self.check_otp(number)
                
                if result.get('status'):
                    logger.info(f"✅ OTP received: {result.get('code')}")
                    return result
                
                # Show progress
                elapsed = int(time.time() - start_time)
                remaining = timeout - elapsed
                logger.debug(f"⏳ Waiting... {elapsed}s elapsed, {remaining}s remaining")
                
                time.sleep(check_interval)
            
            return {
                'status': False,
                'error': 'OTP timeout'
            }
            
        except Exception as e:
            logger.error(f"❌ Error waiting for OTP: {e}")
            return {
                'status': False,
                'error': str(e)
            }
    
    # ================================================
    # OTP EXTRACTION
    # ================================================
    
    def _extract_otp_from_message(self, message: str) -> Optional[str]:
        """
        Extract OTP code from message text
        
        Args:
            message: Message containing OTP
            
        Returns:
            Extracted OTP code or None
        """
        try:
            if not message:
                return None
            
            # Various OTP patterns
            patterns = [
                r'\b\d{4,8}\b',  # 4-8 digit code
                r'code[:\s]*(\d{4,8})',  # code: 123456
                r'otp[:\s]*(\d{4,8})',  # otp: 123456
                r'verification[:\s]*(\d{4,8})',  # verification: 123456
                r'confirm[:\s]*(\d{4,8})',  # confirm: 123456
                r'(\d{4,8})\s+is your',  # 123456 is your
                r'your\s+(\d{4,8})',  # your 123456
                r'(\d{4,8})\s+code',  # 123456 code
                r'code\s+(\d{4,8})',  # code 123456
                r'otp\s+(\d{4,8})',  # otp 123456
            ]
            
            for pattern in patterns:
                match = re.search(pattern, message, re.IGNORECASE)
                if match:
                    # Get the matched code
                    code = match.group(1) if match.groups() else match.group(0)
                    # Clean up
                    code = re.sub(r'\D', '', code)  # Remove non-digits
                    if len(code) >= 4:
                        return code
            
            return None
            
        except Exception as e:
            logger.error(f"❌ Error extracting OTP: {e}")
            return None
    
    # ================================================
    # LIVE ACCESS OPERATIONS
    # ================================================
    
    def get_live_services(self) -> Dict:
        """
        Get live services from API
        
        Returns:
            Dict with services data
        """
        try:
            logger.info("📡 Fetching live services...")
            
            response = self._make_request(
                'GET',
                '/liveaccess'
            )
            
            if not response:
                return {
                    'status': False,
                    'error': 'No response from API'
                }
            
            # Check meta code
            meta = response.get('meta', {})
            if meta.get('code') == 200:
                data = response.get('data', {})
                services = data.get('services', [])
                
                # Process services
                processed_services = []
                for service in services:
                    processed_services.append({
                        'sid': service.get('sid', ''),
                        'last_at': service.get('last_at', 0),
                        'ranges': service.get('ranges', []),
                        'traffic': len(service.get('ranges', []))  # Basic traffic
                    })
                
                return {
                    'status': True,
                    'services': processed_services,
                    'cached': data.get('cached', False),
                    'message': response.get('message', 'ok')
                }
            else:
                return {
                    'status': False,
                    'error': response.get('message', 'Unknown error'),
                    'code': meta.get('code')
                }
                
        except Exception as e:
            logger.error(f"❌ Error getting live services: {e}")
            return {
                'status': False,
                'error': str(e)
            }
    
    # ================================================
    # CONSOLE OPERATIONS
    # ================================================
    
    def get_console(self) -> Dict:
        """
        Get console data from API
        
        Returns:
            Dict with console data
        """
        try:
            logger.info("📡 Fetching console data...")
            
            response = self._make_request(
                'GET',
                '/console'
            )
            
            if not response:
                return {
                    'status': False,
                    'error': 'No response from API'
                }
            
            # Check meta code
            meta = response.get('meta', {})
            if meta.get('code') == 200:
                data = response.get('data', {})
                hits = data.get('hits', [])
                
                # Process hits with country detection
                processed_hits = []
                countries = {}
                
                for hit in hits:
                    # Extract country from range or other data
                    country = self._detect_country_from_hit(hit)
                    service = hit.get('sid', 'Unknown')
                    message = hit.get('message', '')
                    range_str = hit.get('range', '')
                    
                    # Count per country
                    if country:
                        countries[country] = countries.get(country, 0) + 1
                    
                    processed_hits.append({
                        'range': range_str,
                        'sid': service,
                        'message': message,
                        'time': hit.get('time', 0),
                        'country': country
                    })
                
                # Sort countries by count
                sorted_countries = sorted(
                    countries.items(),
                    key=lambda x: x[1],
                    reverse=True
                )
                
                return {
                    'status': True,
                    'hits': processed_hits,
                    'countries': sorted_countries,
                    'cached': data.get('cached', False),
                    'message': response.get('message', 'ok')
                }
            else:
                return {
                    'status': False,
                    'error': response.get('message', 'Unknown error'),
                    'code': meta.get('code')
                }
                
        except Exception as e:
            logger.error(f"❌ Error getting console data: {e}")
            return {
                'status': False,
                'error': str(e)
            }
    
    # ================================================
    # COUNTRY DETECTION
    # ================================================
    
    def _detect_country_from_hit(self, hit: Dict) -> str:
        """
        Detect country from console hit
        
        Args:
            hit: Console hit data
            
        Returns:
            Country name or 'Unknown'
        """
        try:
            # Check if hit has country field
            if 'country' in hit:
                return hit.get('country', 'Unknown')
            
            # Extract from range
            range_str = hit.get('range', '')
            if range_str:
                # Common country prefixes
                country_prefixes = {
    '1': 'United States / Canada',
    '7': 'Russia / Kazakhstan',
    '20': 'Egypt',
    '27': 'South Africa',
    '30': 'Greece',
    '31': 'Netherlands',
    '32': 'Belgium',
    '33': 'France',
    '34': 'Spain',
    '36': 'Hungary',
    '39': 'Italy',
    '40': 'Romania',
    '41': 'Switzerland',
    '43': 'Austria',
    '44': 'United Kingdom',
    '45': 'Denmark',
    '46': 'Sweden',
    '47': 'Norway',
    '48': 'Poland',
    '49': 'Germany',
    '51': 'Peru',
    '52': 'Mexico',
    '53': 'Cuba',
    '54': 'Argentina',
    '55': 'Brazil',
    '56': 'Chile',
    '57': 'Colombia',
    '58': 'Venezuela',
    '60': 'Malaysia',
    '61': 'Australia',
    '62': 'Indonesia',
    '63': 'Philippines',
    '64': 'New Zealand',
    '65': 'Singapore',
    '66': 'Thailand',
    '81': 'Japan',
    '82': 'South Korea',
    '84': 'Vietnam',
    '86': 'China',
    '90': 'Turkey',
    '91': 'India',
    '92': 'Pakistan',
    '93': 'Afghanistan',
    '94': 'Sri Lanka',
    '95': 'Myanmar',
    '98': 'Iran',
    '211': 'South Sudan',
    '212': 'Morocco',
    '213': 'Algeria',
    '216': 'Tunisia',
    '218': 'Libya',
    '220': 'Gambia',
    '221': 'Senegal',
    '222': 'Mauritania',
    '223': 'Mali',
    '224': 'Guinea',
    '225': 'Ivory Coast',
    '226': 'Burkina Faso',
    '227': 'Niger',
    '228': 'Togo',
    '229': 'Benin',
    '230': 'Mauritius',
    '231': 'Liberia',
    '232': 'Sierra Leone',
    '233': 'Ghana',
    '234': 'Nigeria',
    '235': 'Chad',
    '236': 'Central African Republic',
    '237': 'Cameroon',
    '238': 'Cape Verde',
    '239': 'Sao Tome and Principe',
    '240': 'Equatorial Guinea',
    '241': 'Gabon',
    '242': 'Congo (Brazzaville)',
    '243': 'Congo (Kinshasa)',
    '244': 'Angola',
    '245': 'Guinea-Bissau',
    '248': 'Seychelles',
    '249': 'Sudan',
    '250': 'Rwanda',
    '251': 'Ethiopia',
    '252': 'Somalia',
    '253': 'Djibouti',
    '254': 'Kenya',
    '255': 'Tanzania',
    '256': 'Uganda',
    '257': 'Burundi',
    '258': 'Mozambique',
    '260': 'Zambia',
    '261': 'Madagascar',
    '262': 'Reunion',
    '263': 'Zimbabwe',
    '264': 'Namibia',
    '265': 'Malawi',
    '266': 'Lesotho',
    '267': 'Botswana',
    '268': 'Eswatini',
    '269': 'Comoros',
    '291': 'Eritrea',
    '351': 'Portugal',
    '352': 'Luxembourg',
    '353': 'Ireland',
    '354': 'Iceland',
    '355': 'Albania',
    '356': 'Malta',
    '357': 'Cyprus',
    '358': 'Finland',
    '359': 'Bulgaria',
    '370': 'Lithuania',
    '371': 'Latvia',
    '372': 'Estonia',
    '373': 'Moldova',
    '374': 'Armenia',
    '375': 'Belarus',
    '376': 'Andorra',
    '377': 'Monaco',
    '378': 'San Marino',
    '379': 'Vatican City',
    '380': 'Ukraine',
    '381': 'Serbia',
    '382': 'Montenegro',
    '383': 'Kosovo',
    '385': 'Croatia',
    '386': 'Slovenia',
    '387': 'Bosnia and Herzegovina',
    '389': 'North Macedonia',
    '420': 'Czech Republic',
    '421': 'Slovakia',
    '423': 'Liechtenstein',
    '501': 'Belize',
    '502': 'Guatemala',
    '503': 'El Salvador',
    '504': 'Honduras',
    '505': 'Nicaragua',
    '506': 'Costa Rica',
    '507': 'Panama',
    '509': 'Haiti',
    '591': 'Bolivia',
    '592': 'Guyana',
    '593': 'Ecuador',
    '595': 'Paraguay',
    '597': 'Suriname',
    '598': 'Uruguay',
    '670': 'East Timor',
    '673': 'Brunei',
    '674': 'Nauru',
    '675': 'Papua New Guinea',
    '676': 'Tonga',
    '677': 'Solomon Islands',
    '678': 'Vanuatu',
    '679': 'Fiji',
    '680': 'Palau',
    '685': 'Samoa',
    '686': 'Kiribati',
    '688': 'Tuvalu',
    '691': 'Micronesia',
    '692': 'Marshall Islands',
    '850': 'North Korea',
    '855': 'Cambodia',
    '856': 'Laos',
    '880': 'Bangladesh',
    '886': 'Taiwan',
    '960': 'Maldives',
    '961': 'Lebanon',
    '962': 'Jordan',
    '963': 'Syria',
    '964': 'Iraq',
    '965': 'Kuwait',
    '966': 'Saudi Arabia',
    '967': 'Yemen',
    '968': 'Oman',
    '970': 'Palestine',
    '971': 'United Arab Emirates',
    '972': 'Israel',
    '973': 'Bahrain',
    '974': 'Qatar',
    '975': 'Bhutan',
    '976': 'Mongolia',
    '977': 'Nepal',
    '992': 'Tajikistan',
    '993': 'Turkmenistan',
    '994': 'Azerbaijan',
    '995': 'Georgia',
    '996': 'Kyrgyzstan',
    '998': 'Uzbekistan',
    '1242': 'Bahamas',
    '1246': 'Barbados',
    '1268': 'Antigua and Barbuda',
    '1473': 'Grenada',
    '1758': 'Saint Lucia',
    '1767': 'Dominica',
    '1784': 'Saint Vincent and the Grenadines',
    '1809': 'Dominican Republic',
    '1868': 'Trinidad and Tobago',
    '1869': 'Saint Kitts and Nevis',
    '1876': 'Jamaica',
}
                
                # Check if range starts with any prefix
                for prefix, country in country_prefixes.items():
                    if range_str.startswith(prefix):
                        return country
            
            return 'Unknown'
            
        except Exception as e:
            logger.error(f"❌ Error detecting country: {e}")
            return 'Unknown'
    
    # ================================================
    # BALANCE OPERATIONS
    # ================================================
    
    def get_balance(self) -> Dict:
        """
        Get API balance
        
        Returns:
            Dict with balance data
        """
        try:
            logger.info("💰 Fetching API balance...")
            
            response = self._make_request(
                'GET',
                '/balance'
            )
            
            if not response:
                return {
                    'status': False,
                    'error': 'No response from API'
                }
            
            # Check meta code
            meta = response.get('meta', {})
            if meta.get('code') == 200:
                data = response.get('data', {})
                return {
                    'status': True,
                    'balance': data.get('balance', 0.0),
                    'currency': data.get('currency', 'BDT'),
                    'pending': data.get('pending', 0.0),
                    'message': response.get('message', 'ok')
                }
            else:
                return {
                    'status': False,
                    'error': response.get('message', 'Unknown error'),
                    'code': meta.get('code')
                }
                
        except Exception as e:
            logger.error(f"❌ Error getting balance: {e}")
            return {
                'status': False,
                'error': str(e)
            }
    
    # ================================================
    # AUTO UPDATE DATA
    # ================================================
    
    def get_full_update_data(self) -> Dict:
        """
        Get full update data from API
        
        Returns:
            Dict with services, countries, and ranges data
        """
        try:
            logger.info("🔄 Fetching full update data...")
            
            # Get services
            services_data = self.get_live_services()
            
            # Get console data
            console_data = self.get_console()
            
            # Combine data
            result = {
                'status': True,
                'services': [],
                'countries': [],
                'ranges': [],
                'timestamp': datetime.now().isoformat()
            }
            
            # Process services
            if services_data.get('status'):
                services = services_data.get('services', [])
                for service in services:
                    service_name = service.get('sid', '')
                    ranges = service.get('ranges', [])
                    
                    result['services'].append({
                        'name': service_name,
                        'traffic': service.get('traffic', 0)
                    })
                    
                    # Process ranges
                    for range_str in ranges:
                        rid = range_str.replace('XXX', '')
                        result['ranges'].append({
                            'service': service_name,
                            'rid': rid,
                            'range': range_str
                        })
            
            # Process countries
            if console_data.get('status'):
                countries = console_data.get('countries', [])
                for country, count in countries:
                    result['countries'].append({
                        'name': country,
                        'traffic': count
                    })
            
            logger.info(f"✅ Got {len(result['services'])} services, "
                       f"{len(result['countries'])} countries, "
                       f"{len(result['ranges'])} ranges")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Error getting full update data: {e}")
            return {
                'status': False,
                'error': str(e)
            }
    
    # ================================================
    # RANGE VALIDATION
    # ================================================
    
    def validate_range(self, rid: str) -> bool:
        """
        Validate if a range exists and is active
        
        Args:
            rid: Range ID
            
        Returns:
            True if valid, False otherwise
        """
        try:
            # Try to get a number from this range
            result = self.get_number(rid)
            
            if result.get('status'):
                return True
            else:
                return False
                
        except Exception as e:
            logger.error(f"❌ Error validating range {rid}: {e}")
            return False
    
    # ================================================
    # BULK NUMBER OPERATIONS
    # ================================================
    
    def get_multiple_numbers(self, rids: List[str]) -> List[Dict]:
        """
        Get multiple numbers from multiple ranges
        
        Args:
            rids: List of range IDs
            
        Returns:
            List of number data
        """
        try:
            results = []
            
            for rid in rids:
                result = self.get_number(rid)
                if result.get('status'):
                    results.append(result)
                
                # Small delay to avoid rate limiting
                time.sleep(0.5)
            
            return results
            
        except Exception as e:
            logger.error(f"❌ Error getting multiple numbers: {e}")
            return []
    
    # ================================================
    # ASYNC SUPPORT
    # ================================================
    
    async def async_get_number(self, rid: str) -> Dict:
        """Async version of get_number"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.get_number, rid)
    
    async def async_check_otp(self, number: str) -> Dict:
        """Async version of check_otp"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.check_otp, number)
    
    async def async_wait_for_otp(
        self,
        number: str,
        timeout: int = 120,
        check_interval: int = 3
    ) -> Dict:
        """Async version of wait_for_otp"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            None,
            self.wait_for_otp,
            number,
            timeout,
            check_interval
        )
    
    async def async_get_live_services(self) -> Dict:
        """Async version of get_live_services"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.get_live_services)
    
    async def async_get_console(self) -> Dict:
        """Async version of get_console"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.get_console)
    
    async def async_get_balance(self) -> Dict:
        """Async version of get_balance"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self.get_balance)

# ====================================================
# END OF FILE
# 🦄 Infinity X Number Bot - api.py
# ====================================================
