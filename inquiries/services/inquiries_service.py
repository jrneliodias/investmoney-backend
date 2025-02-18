import requests
from app.settings import DATACORP_ACCESS_TOKEN, DATACORP_TOKEN_ID_KEY, DATACORP_TOKEN_SECRET_KEY

class InquiriesService:
    def __init__(self):
        self.base_url = "https://plataforma.bigdatacorp.com.br/marketplace"
        self.token_id = DATACORP_TOKEN_ID_KEY
        self.access_token = DATACORP_ACCESS_TOKEN
        self.dataset = 'partner_quod_credit_risk_details_person'

    def consultar_detalhe_negativo(self, documento):
        url = f"{self.base_url}"
        headers = {
            'AccessToken': self.access_token,
            'tokenId': self.token_id,
            'Content-Type': 'application/json'
        }
        
        payload = {
            "Datasets": self.dataset,
            "q": f"doc{{{documento}}}"
        }

        try:
            response = requests.post(url, json=payload, headers=headers)
            response.raise_for_status()
            return response.json()
        except requests.HTTPError as e:
            return {"erro": f"Erro na requisição: {str(e)}"}
