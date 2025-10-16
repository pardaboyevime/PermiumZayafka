from pyrogram import Client
from pyrogram.errors import BadRequest, SessionPasswordNeeded
from typing import Optional, Union
from pyrogram.types import User, TermsOfService


class Login:
    def __init__(self, api_id: int, api_hash: str, session_name: str):
        self.api_id = api_id
        self.api_hash = api_hash
        self.session_name = session_name
        self.client = None
        self.phone_code_hash = None
    
    async def send_code(self, phone_number: str) -> tuple[bool, str]:
        try:
            self.client = Client(self.session_name, self.api_id, self.api_hash)
            await self.client.connect()
            
            sent_code = await self.client.send_code(phone_number)
            self.phone_code_hash = sent_code.phone_code_hash
            return True, self.phone_code_hash
        except Exception as e:
            print(f"Error sending code: {e}")
            return False, None
    
    async def sign_in(self, phone_number: str, phone_code: str, phone_code_hash: str) -> Union[User, TermsOfService, bool, None]:
        if not self.phone_code_hash:
            return None
        
        try:
            result = await self.client.sign_in(
                phone_number=phone_number,
                phone_code_hash=phone_code_hash,
                phone_code=phone_code
            )
            return result
        except SessionPasswordNeeded:
            return "2FA_REQUIRED"
        except BadRequest as e:
            print(f"Bad request error: {e}")
            return None
        except Exception as e:
            print(f"Sign in error: {e}")
            return None
    
    def get_phone_code_hash(self) -> str:
        return self.phone_code_hash
    
    async def check_2fa(self, password: str) -> Union[User, bool]:
        try:
            if not self.client or not self.client.is_connected:
                raise Exception("Client not connected")
                
            signed_in = await self.client.check_password(password)
            if signed_in:
                return await self.client.get_me()
            return False
        except Exception as e:
            print(f"2FA error: {e}")
            return False
    
    async def disconnect(self):
        if self.client:
            await self.client.disconnect()
    
    def get_session_name(self) -> str:
        return self.session_name
    
    def is_connected(self) -> bool:
        return self.client and self.client.is_connected 