import jwt
import time
from app.settings import COBEXPRESS_ACCOUNT_ACCESS_KEY, COBEXPRESS_GENERAL_ACCESS_KEY, COBEXPRESS_HOMOLOG_URL_SEND_BANK_SLIP
import requests
from rest_framework import serializers
from billing.models.cobexpress_charge import CobexpressCharge
from ..serializers.cobexpress_serializer import CobexpressResponseSerializer
from typing import Dict, Any
from assignor.models import Assignor
from drawee.models import Drawee
from contracts.models import DraweeContract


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
        if not account_access_key:
            raise ValueError("Account access key is required")
        if not general_access_key:
            raise ValueError("General access key is required")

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

    def create_charge(
        self,
        charge_data: Dict[str, Any],
        assignor: Assignor,
        drawee: Drawee,
        contract: DraweeContract

    ):
        """Create a charge in CobExpress and save to database"""
        try:
            # Generate token

            token = self.generate_token()

            # Create initial charge instance
            charge = CobexpressCharge.objects.create(
                assignor=assignor,
                drawee=drawee,
                contract=contract,
                **charge_data,
            )

            # Prepare payload for CobExpress
            payload = {
                "token": token,
                "titulo": charge_data
            }

            # Make request to CobExpress
            response = requests.post(
                COBEXPRESS_HOMOLOG_URL_SEND_BANK_SLIP,
                json=payload
            )
            response_data = response.json()

            response_json = response_data[0]

            charge.status_retorno = response_json['status_retorno']
            charge.descricao = response_json['descricao']
            charge.save()

            # Validate response format
            response_serializer = CobexpressResponseSerializer(
                data=response_json)
            response_serializer.is_valid(raise_exception=True)

            # Update charge with response data
            dados_titulo = response_json['dados_titulo']

            charge.status_retorno = response_json['status_retorno']
            charge.descricao = response_json['descricao']
            charge.linha_digitavel = dados_titulo.get('linha_digitavel')
            charge.codigo_barras = dados_titulo.get('codigo_barras')
            charge.valor_juros = dados_titulo.get('valor_juros')

            charge.valor_desconto_1 = dados_titulo.get('valor_desconto_1')
            charge.data_limite_desconto_1 = dados_titulo.get(
                'data_limite_desconto_1')
            charge.id_boleto = dados_titulo.get('id_boleto')

            charge.save()

            return charge

        except serializers.ValidationError as e:
            raise e
