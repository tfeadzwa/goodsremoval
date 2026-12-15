from django.contrib.auth.models import User
from rest_framework import serializers


#Serializer for the default user Model
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id','username','first_name','last_name','email']


