from django.conf.urls import include, url
from django.contrib import admin
from django.urls import include, path
from rest_framework import routers
from rest_framework.urlpatterns import format_suffix_patterns
# from rest_framework.authtoken.views import ObtainAuthToken
from rest_framework_jwt.views import obtain_jwt_token, refresh_jwt_token

from . import views


urlpatterns = [
    path('signup/', include('rest_auth.registration.urls')),
    path('login/', views.CustomLoginView.as_view(), name='my_custom_login'),
    path('password_reset/', include('django_rest_passwordreset.urls', namespace='password_reset')),
    path('signup/account-confirm-email/<key>', views.ConfirmEmailView.as_view(), name='account_confirm_email'),
    path('signup/resend-account-confirm-email/', views.ResendEmailConfirmation.as_view(), name='resend_account_confirm_email'),



    #path('login/', obtain_jwt_token),  # remove this line

    #path('accounts/', include('allauth.urls')),
    # path('', include('rest_auth.urls')),

   
    #path('rest/signup/', include('rest_auth.registration.urls')),

    # path('auth/refresh-token/', refresh_jwt_token),
]
# urlpatterns = format_suffix_patterns(urlpatterns)
