from rest_framework import serializers
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from billing.models.cobexpress_charge import CobexpressCharge
from assignor.models import Assignor
from drawee.models import Drawee
from decimal import Decimal


class CobexpressChargeSerializer(serializers.ModelSerializer):
    assignor = serializers.PrimaryKeyRelatedField(
        queryset=Assignor.objects.all(),
        write_only=True
    )
    drawee = serializers.PrimaryKeyRelatedField(
        queryset=Drawee.objects.all(),
        write_only=True
    )

    valor_documento = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        min_value=Decimal('0.01'),
        max_value=Decimal('999999999.99')
    )

    valor_juros = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        min_value=Decimal('0.00'),
        max_value=Decimal('999999999.99'),
        required=False
    )

    valor_desconto_1 = serializers.DecimalField(
        max_digits=15,
        decimal_places=2,
        min_value=Decimal('0.00'),
        max_value=Decimal('999999999.99'),
        required=False
    )

    class Meta:
        model = CobexpressCharge
        fields = [
            # Relationships
            'assignor',
            'drawee',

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

            # Audit Fields
            'created_at',
            'updated_at'
        ]

    def to_representation(self, instance):
        """
        Transform the model instance into API representation
        """
        data = super().to_representation(instance)

        # Add related data
        data['assignor'] = {
            'id': instance.assignor.id,
            'name': instance.assignor.fantasy_name
        }
        data['drawee'] = {
            'id': instance.drawee.id,
            'name': instance.drawee.person.full_name
        }

        # Format decimal values
        decimal_fields = [
            'valor_documento',
            'percentual_juros',
            'valor_juros',
            'percentual_multa',
            'valor_desconto_1',
            'valor_abatimento'
        ]
        for field in decimal_fields:
            if data.get(field):
                data[field] = f"{float(data[field]):.2f}"

        # Format dates
        date_fields = [
            'data_emissao',
            'data_vencimento',
            'data_limite_desconto_1'
        ]
        for field in date_fields:
            if data.get(field):
                data[field] = data[field]  # Already in YYYY-MM-DD format

        return data

    def validate(self, data):
        """
        Custom validation for interdependent fields
        """
        # Validate data_emissao not in future
        if data.get('data_emissao') and data['data_emissao'] > timezone.now().date():
            raise serializers.ValidationError({
                'data_emissao': _('Data de emissão não pode ser maior que a data atual')
            })

        # Validate data_vencimento after data_emissao
        if data.get('data_emissao') and data.get('data_vencimento'):
            if data['data_vencimento'] < data['data_emissao']:
                raise serializers.ValidationError({
                    'data_vencimento': _('Data de vencimento deve ser maior ou igual à data de emissão')
                })

        # Validate prazo_protesto_negativacao when required
        if data.get('tipo_protesto_negativacao') in ['1', '2']:
            if not data.get('prazo_protesto_negativacao'):
                raise serializers.ValidationError({
                    'prazo_protesto_negativacao': _('Prazo é obrigatório para protesto/negativação')
                })
            if data.get('prazo_protesto_negativacao', 0) < 5:
                raise serializers.ValidationError({
                    'prazo_protesto_negativacao': _('Prazo mínimo é de 5 dias após o vencimento')
                })

        # Validate desconto_1
        if data.get('valor_desconto_1') and not data.get('data_limite_desconto_1'):
            raise serializers.ValidationError({
                'data_limite_desconto_1': _('Data limite é obrigatória quando há valor de desconto')
            })

        # Validate juros fields
        if data.get('percentual_juros') and data.get('valor_juros'):
            raise serializers.ValidationError(
                _('Não é permitido informar percentual e valor de juros simultaneamente')
            )

        # Validate pagamento_parcial
        if data.get('pagamento_parcial') == 'S' and not data.get('qtde_pagamento_parcial'):
            raise serializers.ValidationError({
                'qtde_pagamento_parcial': _('Quantidade de pagamentos parciais é obrigatória quando pagamento parcial é S')
            })

        # Validate address length
        address_length = (
            len(str(data.get('logradouro_pagador', ''))) +
            len(str(data.get('numero_logradouro_pagador', ''))) +
            len(str(data.get('complemento_logradouro_pagador', '')))
        )
        if address_length > 40:
            raise serializers.ValidationError(
                _('O comprimento total do endereço não pode exceder 40 caracteres')
            )

        # Validate CPF/CNPJ length based on tipo_inscricao_pagador
        inscricao = data.get('inscricao_pagador', '')
        tipo_inscricao = data.get('tipo_inscricao_pagador')

        if tipo_inscricao == '1' and len(inscricao) != 11:  # CPF
            raise serializers.ValidationError({
                'inscricao_pagador': _('CPF deve conter 11 dígitos')
            })
        elif tipo_inscricao == '2' and len(inscricao) != 14:  # CNPJ
            raise serializers.ValidationError({
                'inscricao_pagador': _('CNPJ deve conter 14 dígitos')
            })

        return data

    def validate_linhas_mensagem(self, value):
        """
        Validate linhas_mensagem format
        """
        if value and not isinstance(value, list):
            raise serializers.ValidationError(
                _('Linhas mensagem deve ser uma lista de strings')
            )
        return value

    def validate_valor_documento(self, value):
        """
        Validate valor_documento format and value
        """
        if value <= 0:
            raise serializers.ValidationError(
                _('Valor do documento deve ser maior que zero')
            )
        return value

    def validate_cep_pagador(self, value):
        """
        Validate CEP format
        """
        if not value.isdigit() or len(value) != 8:
            raise serializers.ValidationError(
                _('CEP deve conter 8 dígitos numéricos')
            )
        return value

    def validate_codigo_pagador(self, value):
        """
        Validate codigo_pagador format
        """
        if ' ' in value:
            raise serializers.ValidationError(
                _('Código do pagador não pode conter espaços')
            )
        return value


class CobexpressInconsistencySerializer(serializers.Serializer):
    codigo_inconsistencia = serializers.IntegerField()
    descricao_inconsistencia = serializers.CharField()


class CobexpressResponseSerializer(serializers.Serializer):
    """
    Serializer for CobExpress API responses, handling both success and error cases
    """
    status_retorno = serializers.CharField()
    descricao = serializers.CharField()
    dados_titulo = serializers.DictField(required=False)
    inconsistencias = CobexpressInconsistencySerializer(
        many=True, required=False)

    def validate(self, data):
        """
        Validate response data and raise error if status_retorno is not "0"
        """
        if data['status_retorno'] != "0":
            error_response = {
                'status_retorno': data['status_retorno'],
                'descricao': data['descricao']
            }

            if 'inconsistencias' in data:
                error_response['inconsistencias'] = data['inconsistencias']
            raise serializers.ValidationError(error_response)
        return data
