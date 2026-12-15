from allauth.account import app_settings as allauth_settings
from allauth.account.adapter import get_adapter
from allauth.account.utils import setup_user_email
from allauth.utils import email_address_exists
from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from validate_email import validate_email


class RegisterSerializer(serializers.Serializer):
   
    email = serializers.EmailField(required=allauth_settings.EMAIL_REQUIRED)
    first_name = serializers.CharField(required=True, write_only=True)
    last_name = serializers.CharField(required=True, write_only=True)
    username = serializers.CharField(required=False, write_only=True)
    password1 = serializers.CharField(required=True, write_only=True)
    password2 = serializers.CharField(required=True, write_only=True)

    def validate_email(self, email):
        email = get_adapter().clean_email(email)
        if allauth_settings.UNIQUE_EMAIL:
            if email and email_address_exists(email):
                raise serializers.ValidationError(
                    ("A user is already registered with this e-mail address."))
     
        # try:
            is_valid =True # validate_email(email, verify=True)
            if is_valid is None:
                raise ValidationError('{0} is invalid, please use a registered email'.format(email))

        # except Exception as e:
            # print(e)
            # return None
            




        return email

    def validate_password1(self, password):
        return get_adapter().clean_password(password)

    def validate_username(self, username):
        print('user name here validate')
        return get_adapter().clean_username('here')

    def validate(self, data):
        print('user name here')
        if data['password1'] != data['password2']:
            raise serializers.ValidationError(
                ("The two password fields didn't match."))
        return data

    def get_cleaned_data(self):
        print('user name here cleaned')
        return {
            'username': self.validated_data.get('email', 'this is'),
            'first_name': self.validated_data.get('first_name', ''),
            'last_name': self.validated_data.get('last_name', ''),
            'password1': self.validated_data.get('password1', ''),
            'email': self.validated_data.get('email', ''),
            
        }

    def save(self, request):
        # print('user name here')
        adapter = get_adapter()
        user = adapter.new_user(request)
        self.cleaned_data = self.get_cleaned_data()
        adapter.save_user(request, user, self)
        setup_user_email(request, user, [])
        
        user.save()
        return user
