from django.contrib.auth.models import User
from rest_framework import serializers
from Authentication.models import Employee

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        #fields = ['__all__']
        fields = ['username','first_name','last_name','email']

class GetUsersSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['username','email']

class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = '__all__'
   