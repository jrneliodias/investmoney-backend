from rest_framework import serializers


class ExcelFileUploadSerializer(serializers.Serializer):
    file = serializers.FileField(
        required=True,
        help_text="Arquivo Excel (.xlsx) com os dados para importação"
    )

    def validate_file(self, value):
        if not value.name.endswith('.xlsx'):
            raise serializers.ValidationError(
                "O arquivo deve ser um arquivo Excel (.xlsx)"
            )
        if value.size > 10 * 1024 * 1024:
            raise serializers.ValidationError(
                "O arquivo deve ter menos de 10MB"
            )
        return value
