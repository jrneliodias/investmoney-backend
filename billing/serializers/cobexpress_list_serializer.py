from rest_framework import serializers
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from billing.models.cobexpress_charge import CobexpressCharge
from drawee.serializers.drawee_serializer import DraweePersonDetailSerializer
from assignor.serializers.assignor_serializer import AssignorSerializer
from contracts.serializers.drawee_contract_serializer import DraweeContractSerializer


class CobexpressChargeListSerializer(serializers.ModelSerializer):
    assignor = AssignorSerializer(read_only=True)
    drawee = DraweePersonDetailSerializer(read_only=True)
    contract = DraweeContractSerializer(read_only=True)

    class Meta:
        model = CobexpressCharge
        fields = [
            'id',
            'sequencial',
            'status',
            # Relationships
            'assignor',
            'drawee',
            'contract',

            # Request Fields
            'ocorrencia_remessa',
            'nosso_numero',
            'numero_documento',
            'data_emissao',
            'data_vencimento',
            'valor_documento',
            'especie_documento',
            'tipo_protesto_negativacao',
            'prazo_protesto_negativacao',
            'controle_participante',
            'pagamento_parcial',
            'qtde_pagamento_parcial',
            'percentual_juros',
            'valor_juros',
            'percentual_multa',
            'valor_desconto_1',
            'data_limite_desconto_1',
            'valor_abatimento',
            'codigo_pagador',
            'tipo_inscricao_pagador',
            'inscricao_pagador',
            'nome_pagador',
            'logradouro_pagador',
            'numero_logradouro_pagador',
            'complemento_logradouro_pagador',
            'cep_pagador',
            'bairro_pagador',
            'municipio_pagador',
            'uf_pagador',
            'endereco_eletronico_pagador',
            'linhas_mensagem',

            # Response Fields
            'status_retorno',
            'descricao',
            'linha_digitavel',
            'codigo_barras',
            'id_boleto',

            # Audit Fields
            'created_at',
            'updated_at'
        ]
        read_only_fields = [
            # Response Fields
            'status_retorno',
            'descricao',
            'linha_digitavel',
            'codigo_barras',
            'id_boleto',
            'sequencial',
            'status',
            'id',
            # Audit Fields
            'created_at',
            'updated_at'
        ]
