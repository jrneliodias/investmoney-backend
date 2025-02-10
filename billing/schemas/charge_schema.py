from drf_yasg import openapi
from django.utils.translation import gettext_lazy as _
from ..serializers import CobexpressChargeSerializer

create_charge_schema = {
    'operation_summary': "Create a new charge",
    'operation_description': "Creates a new charge in CobExpress system",
    'request_body': openapi.Schema(
        type=openapi.TYPE_OBJECT,
        required=[
            'drawee_id',
            'ocorrencia_remessa',
            'numero_documento',
            'data_emissao',
            'data_vencimento',
            'valor_documento',
            'especie_documento',
            'tipo_protesto_negativacao',
            'codigo_pagador',
            'tipo_inscricao_pagador',
            'inscricao_pagador',
            'nome_pagador',
            'logradouro_pagador',
            'numero_logradouro_pagador',
            'cep_pagador',
            'bairro_pagador',
            'municipio_pagador',
            'uf_pagador'
        ],
        properties={
            'drawee_id': openapi.Schema(
                type=openapi.TYPE_INTEGER,
                description=_('ID do sacado')
            ),
            'ocorrencia_remessa': openapi.Schema(
                type=openapi.TYPE_STRING,
                enum=['1', '2', '4', '5', '6', '8', '9',
                      '18', '19', '31', '45', '46', '47'],
                description=_('Ocorrência de remessa')
            ),
            'nosso_numero': openapi.Schema(
                type=openapi.TYPE_STRING,
                description=_('Número do Título (Nosso Número sem o dígito)'),
                maxLength=11
            ),
            'numero_documento': openapi.Schema(
                type=openapi.TYPE_STRING,
                description=_('Número do Cliente (Seu Número)'),
                maxLength=10
            ),
            'data_emissao': openapi.Schema(
                type=openapi.TYPE_STRING,
                format=openapi.FORMAT_DATE,
                description=_('Data de Emissão do Título (YYYY-MM-DD)')
            ),
            'data_vencimento': openapi.Schema(
                type=openapi.TYPE_STRING,
                format=openapi.FORMAT_DATE,
                description=_('Data de Vencimento do Título (YYYY-MM-DD)')
            ),
            'valor_documento': openapi.Schema(
                type=openapi.TYPE_NUMBER,
                format=openapi.FORMAT_DECIMAL,
                description=_('Valor Nominal do Título')
            ),
            'especie_documento': openapi.Schema(
                type=openapi.TYPE_STRING,
                description=_('Código da Espécie do Título'),
                maxLength=2,
                pattern=r'^\d{2}$'
            ),
            'tipo_protesto_negativacao': openapi.Schema(
                type=openapi.TYPE_STRING,
                enum=['0', '1', '2'],
                description=_('Tipo de Protesto/Negativação')
            ),
            'prazo_protesto_negativacao': openapi.Schema(
                type=openapi.TYPE_INTEGER,
                minimum=5,
                maximum=99,
                description=_('Prazo para Protesto/Negativação')
            ),
            'percentual_juros': openapi.Schema(
                type=openapi.TYPE_NUMBER,
                format=openapi.FORMAT_DECIMAL,
                description=_('Percentual Mensal de Juros'),
                maximum=99.99
            ),
            'valor_juros': openapi.Schema(
                type=openapi.TYPE_NUMBER,
                format=openapi.FORMAT_DECIMAL,
                description=_('Valor Diário de Juros')
            ),
            'percentual_multa': openapi.Schema(
                type=openapi.TYPE_NUMBER,
                format=openapi.FORMAT_DECIMAL,
                description=_('Percentual de Multa'),
                maximum=99.99
            ),
            'valor_desconto_1': openapi.Schema(
                type=openapi.TYPE_NUMBER,
                format=openapi.FORMAT_DECIMAL,
                description=_('Valor do Desconto')
            ),
            'data_limite_desconto_1': openapi.Schema(
                type=openapi.TYPE_STRING,
                format=openapi.FORMAT_DATE,
                description=_('Data Limite para Desconto (YYYY-MM-DD)')
            ),
            'codigo_pagador': openapi.Schema(
                type=openapi.TYPE_STRING,
                maxLength=15,
                description=_('Código do Pagador')
            ),
            'tipo_inscricao_pagador': openapi.Schema(
                type=openapi.TYPE_STRING,
                enum=['1', '2'],
                description=_('Tipo de Inscrição (1-CPF, 2-CNPJ)')
            ),
            'inscricao_pagador': openapi.Schema(
                type=openapi.TYPE_STRING,
                description=_('CPF/CNPJ do Pagador'),
                maxLength=14
            ),
            'nome_pagador': openapi.Schema(
                type=openapi.TYPE_STRING,
                maxLength=70,
                description=_('Nome do Pagador')
            ),
            'logradouro_pagador': openapi.Schema(
                type=openapi.TYPE_STRING,
                maxLength=40,
                description=_('Endereço do Pagador')
            ),
            'numero_logradouro_pagador': openapi.Schema(
                type=openapi.TYPE_STRING,
                maxLength=10,
                description=_('Número do Endereço')
            ),
            'complemento_logradouro_pagador': openapi.Schema(
                type=openapi.TYPE_STRING,
                maxLength=15,
                description=_('Complemento do Endereço')
            ),
            'cep_pagador': openapi.Schema(
                type=openapi.TYPE_STRING,
                pattern=r'^\d{8}$',
                description=_('CEP do Pagador')
            ),
            'bairro_pagador': openapi.Schema(
                type=openapi.TYPE_STRING,
                maxLength=40,
                description=_('Bairro do Pagador')
            ),
            'municipio_pagador': openapi.Schema(
                type=openapi.TYPE_STRING,
                maxLength=30,
                description=_('Município do Pagador')
            ),
            'uf_pagador': openapi.Schema(
                type=openapi.TYPE_STRING,
                maxLength=2,
                description=_('UF do Pagador')
            ),
            'endereco_eletronico_pagador': openapi.Schema(
                type=openapi.TYPE_STRING,
                format=openapi.FORMAT_EMAIL,
                maxLength=70,
                description=_('Email do Pagador')
            ),
            'linhas_mensagem': openapi.Schema(
                type=openapi.TYPE_ARRAY,
                items=openapi.Schema(type=openapi.TYPE_STRING),
                description=_('Linhas de Mensagem')
            ),
        }
    ),
    'responses': {
        200: openapi.Response(
            description="Charge created successfully",
            schema=CobexpressChargeSerializer
        ),
        400: openapi.Response(
            description="Bad request",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    'detail': openapi.Schema(type=openapi.TYPE_STRING)
                }
            )
        ),
        404: openapi.Response(
            description="Drawee not found",
            schema=openapi.Schema(
                type=openapi.TYPE_OBJECT,
                properties={
                    'detail': openapi.Schema(type=openapi.TYPE_STRING)
                }
            )
        )
    }
}
