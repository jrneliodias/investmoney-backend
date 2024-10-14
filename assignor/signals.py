from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Assignor
import random
import string


@receiver(post_save, sender=Assignor)
def create_assignor_user(sender, instance, created, **kwargs):
    if created:
        # Generate random password
        password = instance.fantasy_name.split()[0] + instance.cnpj[0:5]

        new_username = '.'.join(instance.fantasy_name.split())
        # Create User instance
        user = User.objects.create_user(
            username=new_username,  # You can use a more meaningful unique value if available
            email=instance.email,
            password=password
        )

        # Link the User to the Assignor instance
        instance.user = user
        instance.save()

        # Optionally, log the username and password, send an email to the assignor, etc.
        print(f'Username: {user.username}, Password: {password}')
