from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

label_value_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        'label': openapi.Schema(type=openapi.TYPE_STRING, description='The human-readable name'),
        'value': openapi.Schema(type=openapi.TYPE_STRING, description='The machine-readable code')
    }
)

constants_response_schema = openapi.Schema(
    type=openapi.TYPE_OBJECT,
    properties={
        'states': openapi.Schema(
            type=openapi.TYPE_ARRAY,
            items=label_value_schema,
            description='List of states with label and value'
        ),
        'document_types': openapi.Schema(
            type=openapi.TYPE_ARRAY,
            items=label_value_schema,
            description='List of document types with label and value'
        ),
        'issuing_institutions': openapi.Schema(
            type=openapi.TYPE_ARRAY,
            items=label_value_schema,
            description='List of issuing institutions with label and value'
        ),
        'countries': openapi.Schema(
            type=openapi.TYPE_ARRAY,
            items=label_value_schema,
            description='List of countries with label and value'
        )
    }
)

example_constants_response = {
    'states': [
        {'label': 'Acre', 'value': 'AC'},
        {'label': 'Alagoas', 'value': 'AL'},
        # Add more examples as necessary...
    ],
    'document_types': [
        {'label': 'Cadastro de Pessoas Físicas', 'value': 'CPF'},
        {'label': 'Cadastro Nacional da Pessoa Jurídica', 'value': 'CNPJ'},
    ],
    'issuing_institutions': [
        {'label': 'Secretaria de Segurança Pública', 'value': 'SSP'},
        {'label': 'Departamento Estadual de Trânsito', 'value': 'DETRAN'},
    ],
    'countries': [
        {'label': 'Brazil', 'value': 'BR'},
        {'label': 'United States', 'value': 'US'},
    ]
}
