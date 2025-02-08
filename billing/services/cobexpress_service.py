import jwt
import time
from app.settings import COBEXPRESS_ACCOUNT_ACCESS_KEY, COBEXPRESS_GENERAL_ACCESS_KEY


class CobexpressService:
    def __init__(self):
        self.issuer = 'cobexpress'
        self.algorithm = 'HS512'
        self.account_access_key = COBEXPRESS_ACCOUNT_ACCESS_KEY
        self.general_access_key = COBEXPRESS_GENERAL_ACCESS_KEY

    def generate_token(
        self,
        account_access_key=COBEXPRESS_ACCOUNT_ACCESS_KEY,
        general_access_key=COBEXPRESS_GENERAL_ACCESS_KEY
    ):
        """Generate JWT token for Cobexpress integration"""
        header = {
            'alg': self.algorithm
        }

        payload = {
            'iat': int(time.time()),
            'exp': int(time.time()) + 600,
            'iss': self.issuer,
            'hash': account_access_key
        }

        token = jwt.encode(
            payload=payload,
            key=general_access_key,
            algorithm=self.algorithm,
            headers=header
        )

        return token
