


# User account preferences
SITE_ID = 1
ACCOUNT_AUTHENTICATION_METHOD = "email"
#ACCOUNT_EMAIL_REQUIRED = True
ACCOUNT_EMAIL_VERIFICATION = None
ACCOUNT_USERNAME_REQUIRED = True
ACCOUNT_SIGNUP_PASSWORD_ENTER_TWICE = False
ACCOUNT_EMAIL_REQUIRED = True
USERNAME_FIELD = 'email'

REST_AUTH_REGISTER_SERIALIZERS = {
        'REGISTER_SERIALIZER': 'Authentication.Rest.serializers.all_serializer.RegisterSerializer',
}

#ACCOUNT_ADAPTER = 'Authentication.Rest.views.CustomAccountAdapter'
SOCIALACCOUNT_ADAPTER = 'Authentication.Rest.views.CustomSocialAccountAdapter'

# ACCOUNT_USER_MODEL_USERNAME_FIELD = 'email'
# # ACCOUNT_AUTHENTICATION_METHOD = 'email'
# ACCOUNT_EMAIL_REQUIRED = True   
# ACCOUNT_USERNAME_REQUIRED = True
# SOCIALACCOUNT_ADAPTER = 'Authentication.views.CustomSocialAccountAdapter'


# ACCOUNT_EMAIL_CONFIRMATION_AUTHENTICATED_REDIRECT_URL = 'http://localhost/4200/'
# ACCOUNT_EMAIL_CONFIRMATION_ANONYMOUS_REDIRECT_URL = 'http://localhost/4200/'
ADMINS = (
    ('Stones', 'tradingstoneslife@gmail.com'),
)
MANAGERS = ADMINS
# ALLOWED_HOSTS = []
# SOCIALACCOUNT_ADAPTER = 'Authentication.rest.views.CustomSocialAccountAdapter'
# v = Authentication.views import CustomAccountAdapter
# An email verification URL that the client will pick up.

SOCIALACCOUNT_PROVIDERS = {
    'google': {
        # For each OAuth based provider, either add a ``SocialApp``
        # (``socialaccount`` app) containing the required client
        # credentials, or list them here:
        'APP': {
            'client_id': '711092276684-66athsos5fua65gluf6orl0mggn9odtu.apps.googleusercontent.com',
            'secret': 'bl_ZZ49LBF7myDqZjVI88J1z',
            'key': ''
        }
    },

}

# Rest Framework Preferences


# sigup email verification
# ACCOUNT_ADAPTER = 'common.accountadapter.CustomAccountAdapter'


'''REST_REGISTRATION2 = {

    'REGISTER_VERIFICATION_EMAIL_TEMPLATES': {
        'subject': 'rest_registration/register/subject.txt',
        'html_body': 'rest_registration/register/body.html',
    },
}'''

'''SOCIALACCOUNT_PROVIDERS = {
    'google': {
        'SCOPE': [
            'profile',
            'email',
        ],

        'AUTH_PARAMS': {
            'access_type': 'online',
        }
    }
}'''
# REGISTER_VERIFICATION_ENABLED = True
# REGISTER_VERIFICATION_AUTO_LOGIN = True
# ACCOUNT_EMAIL_VERIFICATION = 'mandatory'

# ACCOUNT_EMAIL_CONFIRMATION_ANONYMOUS_REDIRECT_URL = '/?verification=1'
# ACCOUNT_EMAIL_CONFIRMATION_AUTHENTICATED_REDIRECT_URL = '/?verification=1'
