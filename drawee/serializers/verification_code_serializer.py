from rest_framework import serializers
from drawee.models import Person


class PhoneVerificationCodeSerializer(serializers.Serializer):
    person = serializers.PrimaryKeyRelatedField(
        queryset=Person.objects.all())

    phone_confirmation_code = serializers.CharField(max_length=6)

    class Meta:
        model = Person
        fields = ['person_id', 'phone_confirmation_code']

    def validate(self, data):
        person = data.get('person')
        phone_confirmation_code = data.get('phone_confirmation_code')

        try:
            person = Person.objects.get(
                id=person.id, phone_confirmation_code=phone_confirmation_code)
        except Person.DoesNotExist:
            raise serializers.ValidationError("Person not found.")

        if person.phone_confirmation_code != phone_confirmation_code:
            raise serializers.ValidationError("Invalid confirmation code.")

        self.instance = person

        return data

    def save(self):
        self.instance.is_phone_confirmed = True
        self.instance.save()

        return self.instance
