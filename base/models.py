from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

# UserProfile model to store additional user information like password status
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    is_password_set = models.BooleanField(default=False)  # Flag to check if password is set

    def __str__(self):
        return self.user.username

# Signal to automatically create/update the UserProfile whenever a User is created or updated
@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    if created:
        # If the user is created, create a corresponding UserProfile
        UserProfile.objects.create(user=instance)
    else:
        # If the user is updated, save the UserProfile
        instance.userprofile.save()

