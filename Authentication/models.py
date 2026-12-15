from django.contrib.auth.models import User
from django.db import models

from Assets.models import Organization


class Employee(models.Model):
    class Role(models.TextChoices):
        ICT = "collector", "ICT staff"
        ASSETS = "assets", "Asset Management"
        HOD = "hod", "Head of Department"
        SECURITY = "security", "Campus Security"

    id = models.AutoField(primary_key=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    ec = models.CharField(max_length=30)
    id_number = models.TextField(max_length=100, blank=True)
    phone = models.TextField(max_length=100, blank=True)
    job_post = models.CharField(max_length=255, default=Role.ICT, choices=Role.choices)
    organization = models.ForeignKey(Organization, on_delete=models.PROTECT)

    def __str__(self):
        return self.user.get_full_name() or self.user.get_username()

class LoginChallenge(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    digest = models.CharField(max_length=64)
    expires_at = models.DateTimeField()
    attempts = models.PositiveSmallIntegerField(default=0)

