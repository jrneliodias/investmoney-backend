from rest_framework import serializers
from drawee.models import Drawee, Person, HistorySummary
from assignor.models import Assignor
from django.db import IntegrityError, transaction
from .person_serializer import PersonSerializer
from assignor.serializers.assignor_serializer import AssignorSerializer
from django.contrib.auth.models import User


class DraweeDetailSerializer(serializers.ModelSerializer):
    person = PersonSerializer()
    assignor = AssignorSerializer()

    class Meta:
        model = Drawee
        fields = ['id', 'person', 'assignor',
                  'status', 'history_summary', 'user']
        read_only_fields = ['created_at', 'updated_at']

    def validate(self, data):
        user = self.context['request'].user

        if user.groups.filter(name='assignor').exists():
            if data['assignor'].user != user:
                raise serializers.ValidationError(
                    "You can only create drawees for your own assignor.")

        return data

    def update(self, instance, validated_data):
        # Extract and handle nested 'person' data
        person_data = validated_data.pop('person', None)

        if person_data:
            # Update the related Person object
            for attr, value in person_data.items():
                setattr(instance.person, attr, value)
            instance.person.save()

        # Update the Drawee instance
        return super().update(instance, validated_data)


class DraweeSerializer(serializers.ModelSerializer):
    user = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(), allow_null=True, required=False)
    person = serializers.PrimaryKeyRelatedField(queryset=Person.objects.all())
    assignor = serializers.PrimaryKeyRelatedField(
        queryset=Assignor.objects.all())
    history_summary = serializers.PrimaryKeyRelatedField(
        queryset=HistorySummary.objects.all(),
        allow_null=True,
        required=False
    )

    class Meta:
        model = Drawee
        fields = ['id', 'person', 'assignor',
                  'status', 'history_summary', 'user']
        read_only_fields = ['id', 'created_at', 'updated_at']

    def validate(self, data):

        user = self.context['request'].user

        if user.groups.filter(name='assignor').exists():
            assignor_data = data.get('assignor', None)
            if not assignor_data:
                return data

            if data['assignor'].user != user:
                raise serializers.ValidationError(
                    "You can only change drawees for your own assignor.")

        return data

    @transaction.atomic
    def create(self, validated_data):
        return Drawee.objects.create(**validated_data)


class DraweePersonDetailSerializer(serializers.ModelSerializer):
    person = PersonSerializer()

    class Meta:
        model = Drawee
        fields = ['id', 'person', 'assignor',
                  'status', 'history_summary', 'user']
        read_only_fields = ['created_at', 'updated_at']
