from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from django.contrib.auth.models import User, Group
from rest_framework import serializers
from enum import Enum
from assignor.models import Assignor
from drawee.models import PreRegister, Drawee


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)

        self.add_user_info(data)
        self.add_related_group_data(data)

        return data

    def add_user_info(self, data):
        data['username'] = self.user.username
        data['groups'] = list(self.user.groups.values_list('name', flat=True))

    def add_related_group_data(self, data):
        groups = data.get('groups', [])

        if 'assignor' in groups:
            self.add_assignor_data(data)

        if 'drawee' in groups:
            self.add_drawee_data(data)

    def add_assignor_data(self, data):
        assignor = Assignor.objects.filter(user=self.user).first()
        if assignor is not None:
            data['assignor'] = {
                'id': assignor.id,
                'fantasy_name': assignor.fantasy_name,
                'cnpj': assignor.cnpj
            }

    def add_drawee_data(self, data):
        drawee = Drawee.objects.filter(user=self.user).first()
        pre_register = PreRegister.objects.filter(
            cpf=self.user.username).first()

        drawee_data = {
            'pre_register_id': None,
            'full_name': None,
            'drawee_id': None
        }

        if pre_register:
            drawee_data['pre_register_id'] = pre_register.id
            drawee_data['full_name'] = pre_register.name

        if drawee:
            drawee_data['drawee_id'] = drawee.id

        data['drawee'] = drawee_data


class UserGroup(Enum):
    ASSIGNOR = 'assignor'
    DRAWE = 'drawee'
    ADMIN = 'admin'


class UserSerializer(serializers.ModelSerializer):
    groups = serializers.SlugRelatedField(
        many=False,
        slug_field='name',
        queryset=Group.objects.all(),
        help_text="List of group the user belongs to: assignor, drawee, admin."
    )

    class Meta:
        model = User
        # Specify fields you want to serialize
        fields = ['id', 'username', 'password', 'email',
                  'first_name', 'last_name', 'groups']
        extra_kwargs = {
            'password': {'write_only': True, 'help_text': 'Password for the user account.'},
            'email': {'required': False, 'help_text': 'Optional email address of the user.'},
            'first_name': {'required': False, 'help_text': 'Optional first name of the user.'},
            'last_name': {'required': False, 'help_text': 'Optional last name of the user.'},
        }

    def create(self, validated_data):
        group_data = validated_data.pop('groups', None)
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', ''),
            password=validated_data['password']
        )
        user.groups.add(group_data)
        user.save()
        return user

    def update(self, instance, validated_data):
        groups_data = validated_data.pop('groups', '')

        instance.username = validated_data.get('username', instance.username)
        instance.email = validated_data.get('email', instance.email)
        instance.first_name = validated_data.get(
            'first_name', instance.first_name)
        instance.last_name = validated_data.get(
            'last_name', instance.last_name)
        password = validated_data.get('password', None)
        if password:
            instance.set_password(password)
        instance.save()
        if groups_data:
            instance.groups.clear()
            instance.groups.add(groups_data)
        return instance


class UserDetailSerializer(serializers.ModelSerializer):
    from drawee.serializers.drawee_serializer import DraweeDetailSerializer

    from assignor.serializers.assignor_serializer import AssignorSerializer

    assignor_profile = AssignorSerializer()
    drawee_profile = DraweeDetailSerializer()
    groups = serializers.SlugRelatedField(
        many=True,
        slug_field='name',
        read_only=True,
        help_text="List of groups the user belongs to."
    )

    class Meta:
        model = User
        # Specify fields you want to serialize
        fields = ['id', 'username', 'password',
                  'assignor_profile', 'drawee_profile', 'email',
                  'first_name', 'last_name', 'groups']
