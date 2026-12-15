from re import U
from typing import List

from Authentication.Serializers.UserSerializer import UserSerializer
from rest_framework import serializers

from .models import Asset,Organization



class AssetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Asset

        fields = '__all__'

class OrganizationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Organization

        fields = '__all__'



