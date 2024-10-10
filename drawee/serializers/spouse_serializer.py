from rest_framework import serializers
from drawee.models import Spouse
from .personal_document_serializer import PersonalDocumentSerializer


class SpouseSerializer(serializers.ModelSerializer):
    spouse_documents = PersonalDocumentSerializer(many=True)

    class Meta:
        model = Spouse
        exclude = ['user']
