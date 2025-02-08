import jwt
import time


class CobexpressService:
    def __init__(self):
        self.issuer = 'cobexpress'
        self.algorithm = 'HS512'

    def generate_token(self, account_access_key, general_access_key):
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
