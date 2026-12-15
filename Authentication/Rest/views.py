import DNS
from allauth.account.adapter import DefaultAccountAdapter, get_adapter
from allauth.account.models import (EmailAddress, EmailConfirmation,
                                    EmailConfirmationHMAC)
from allauth.account.utils import send_email_confirmation, user_email
from allauth.socialaccount.adapter import DefaultSocialAccountAdapter
from allauth.socialaccount.models import SocialAccount
from allauth.socialaccount.providers.facebook.views import \
    FacebookOAuth2Adapter
from allauth.socialaccount.providers.google.views import GoogleOAuth2Adapter
from allauth.socialaccount.providers.oauth2.client import OAuth2Client
from allauth.utils import build_absolute_uri
#from Authentication.serializers.user_serializer import UserSerializer
from django.conf import settings
from django.contrib.auth import get_user_model, logout
from django.contrib.auth.models import User
from django.core.mail import send_mail
from django.dispatch import receiver
from django.forms import ValidationError
from django.shortcuts import render
from django.urls import reverse
from django_rest_passwordreset.signals import reset_password_token_created
# class CustomAccountAdapter2(DefaultAccountAdapter):
from rest_auth.registration.views import SocialLoginView
from rest_auth.views import LoginView
from rest_framework import status, viewsets
from rest_framework.authtoken.admin import TokenAdmin
from rest_framework.exceptions import NotFound
from rest_framework.parsers import JSONParser
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_jwt.authentication import JSONWebTokenAuthentication
from validate_email import validate_email
from Authentication import models
from Authentication.Rest.serializers.user_serializer import EmployeeSerializer


class CustomAccountAdapter(DefaultAccountAdapter):

    def save_user(self, request, sociallogin, form, commit=False):
        user = super(CustomAccountAdapter, self).save_user(request, sociallogin, form)
        user.username = user.email
        print("---------------------------User being saved now---------------------")

        print(user)
        if commit:
            user.save()

        return user

    def get_email_confirmation_url(self, request, emailconfirmation):
        # print('hi ehteree cgzdz g gdsgdd fs')
        url = settings.CUSTOM_ACCOUNT_CONFIRM_EMAIL_URL.format(emailconfirmation.key)

        ret = build_absolute_uri(
            request,
            url)
        return ret

    def is_open_for_signup(self, request):
        # is_valid = validate_email('bodzok2133121@gmail.com', verify=True)
        # print(is_valid)
        print("check")

        return False


    # Validating given email, to see if it exists in email provider
    def clean_email(self, email):
        try:
              
            is_valid =True #validate_email(email, verify=True)
            if is_valid is None:
                raise ValidationError('{0} is invalid, please use a registered email'.format(email))

        except Exception as e:
            print("------------------Email not verified-------------")
            # print(e)

        # RestrictedList = ['Your restricted list goes here.']
        # if email in RestrictedList

        return email

        return Response({"message": 'The email used is not valid'}, status=404)
        return HttpResponse(reverse("account_email_verification_sent"))

    def send_mail(self, template_prefix, email, context):
        # print('kumbirai send send')
        # print(email)
        context['current_site'] = settings.CUSTOM_DOMAIN_NAME
        # context['activate_url'] = settings.CUSTOM_ACCOUNT_CONFIRM_EMAIL_URL + \
        #    'verify-email/' + context['key']
        # print('kumbirai send send')
        print('just created an account')
        # return Response(status=404)
        msg = self.render_mail(template_prefix, email, context)
        msg.send()

        # send password reset link to user email address

class CustomLoginView(LoginView):
    def get_response(self):
        orginal_response = super().get_response()
        mydata = {"message": "some message", "status": "success"}
        employee =models.Employee.objects.get(user=self.user.id)
        employee_serial = EmployeeSerializer(employee, many=False)
  


        orginal_response.data.update({"employee":employee_serial.data})
        print(orginal_response)
        return orginal_response
    



class ResendEmailConfirmation(APIView):
    authentication_classes = (JSONWebTokenAuthentication,)
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = User.objects.get(id=request.user.id)
        user_email = EmailAddress.objects.get(user=request.user)

        print(user_email.verified)

        if '1' == '1':
            pass
            # return Response({'message': 'ballllll'}, status=status.HTTP_201_CREATED)

        if user_email.verified:
            return Response({'message': 'Email already verified'}, status=status.HTTP_201_CREATED)

        send_email_confirmation(request, request.user)
        return Response({'message': 'Email confirmation sent'}, status=status.HTTP_201_CREATED)

class ConfirmEmailView(APIView):
    permission_classes = [AllowAny]

    def get(self, *args, **kwargs):

        self.object = confirmation = self.get_object()
        confirmation.confirm(self.request)
        # A React Router Route will handle the failure scenario
        # return HttpResponseRedirect('/login/success/')
        return Response('Successfully verified email')

    def get_object(self, queryset=None):
        key = self.kwargs['key']
        email_confirmation = EmailConfirmationHMAC.from_key(key)
        if not email_confirmation:
            if queryset is None:
                queryset = self.get_queryset()
            try:
                email_confirmation = queryset.get(key=key.lower())
            except EmailConfirmation.DoesNotExist:
                # A React Router Route will handle the failure scenario
                return Response('Email verification failed')
                # return HttpResponseRedirect('/login/failure/')
        return email_confirmation

    def get_queryset(self):
        qs = EmailConfirmation.objects.all_valid()
        qs = qs.select_related("email_address__user")
        return qs


@ receiver(reset_password_token_created)
def password_reset_token_created(sender, instance, reset_password_token, *args, **kwargs):
    user_email = reset_password_token.user.email
    # , reverse('password_reset:reset-password-request')

    link = "{}?token={}".format(settings.CUSTOM_PASSWORD_RESET_PAGE_URL, reset_password_token.key)

    subject = 'Victoria Bookings Reset Password'
    message = 'Victoria Bookings Reset Passwor'
    from_email = settings.CUSTOM_DEFAULT_FROM_EMAIL
    recipient_list = [user_email]
    # link = settings.CUSTOM_FRONTEND_SITE_URL+ reverse('password_reset:reset-password-request')

    html_message = '<a class="btn btn-primary" href="{0}" target="_blank" >password reset link</a>'.format(link)

    send_mail(subject, message, from_email=from_email, recipient_list=recipient_list, fail_silently=False, html_message=html_message)

    # send_mail(
    # title:
    #    "Password Reset for {title}".format(title="Victoria Bookings Account"),
    # message:
    #    html_message=html_message,
    #    # from:
    #   "noreply@somehost.local",
    #   # to:
    #   [reset_password_token.user.email]
    # )

# class isSocialUser(APIView):
#     authentication_classes = (JSONWebTokenAuthentication,)
#     permission_classes = [IsAuthenticated]  # IsAuthenticated

#     def get(self, *args, **kwargs):
#         try:
#             # self.request.user.id
#             SocialAccount.objects.get(user_id=63)
#             return Response("user found", status=201)
#         except SocialAccount.DoesNotExist:
#             return Response("user is not found", status=404)

#         print()
#         return Response("user is found")


def get_email_signup_confirmation(request):

    return render(request, 'account/email/email_confirmation_signup_message.html')


def get_email_confirmation_message(request):

    return render(request, 'account/email/email_confirmation_message.html')
class CustomSocialAccountAdapter(DefaultSocialAccountAdapter):
    def save_user(self, request, sociallogin, form, commit=False):
        user = super(CustomSocialAccountAdapter, self).save_user(request, sociallogin, form)
        user.username = user.email

        print(user)
        print('saving user with custom social account adapter')
        # print(commit)
        if commit:pass
        user.save()
            
        return user
        # send password reset link to user email address
    
    def get_response(self):
        orginal_response = super().get_response()
        mydata = {"message": "some message", "status": "success"}
        orginal_response.data.update(mydata)
        print(orginal_response)
        return Response()


