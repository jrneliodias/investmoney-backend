from pathlib import Path
from datetime import timedelta
from dotenv import load_dotenv
import dj_database_url
import os

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

ENVIRONMENT = str(os.getenv('DJANGO_ENV', 'local'))

if ENVIRONMENT == 'production':
    dotenv_path = BASE_DIR / '.env.production'
elif ENVIRONMENT == 'testing':
    dotenv_path = BASE_DIR / '.env.testing'
elif ENVIRONMENT == 'development':
    dotenv_path = BASE_DIR / '.env.development'
else:
    dotenv_path = BASE_DIR / '.env.local'

load_dotenv(dotenv_path)


# Quick-start development settings - unsuitable for production
# See https://docs.djangoproject.com/en/5.1/howto/deployment/checklist/

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = str(os.getenv('SECRET_KEY'))

# SECURITY WARNING: don't run with debug turned on in production!

DEBUG = str(os.getenv('DEBUG', 'False') == 'True')

ALLOWED_HOSTS = ["*"]

CORS_ALLOW_ALL_ORIGINS = True

CORS_ALLOWED_ORIGINS = [
    "https://main.d57knwxknmm4l.amplifyapp.com",
    "http://localhost:3000",
]

CSRF_TRUSTED_ORIGINS = ['https://*.fly.dev']

# Application definition

INSTALLED_APPS = [
    'jazzmin',
    'corsheaders',
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',


    'rest_framework',
    'rest_framework_simplejwt',
    'rest_framework_simplejwt.token_blacklist',
    'drf_yasg',
    'django_filters',
    'storages',
    'authentication',
    'drawee',
    'assignor',
    'django_seed',
    'file_manager',
    'billing',
    'contracts',
    'geolocalization',
    'inquiries',
    'dashboard',
]

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
]

ROOT_URLCONF = 'app.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [
            BASE_DIR / 'templates',
        ],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'app.wsgi.application'


# Database
# https://docs.djangoproject.com/en/5.1/ref/settings/#databases

DATABASES = {
    'default': dj_database_url.parse(os.getenv('DATABASE_URL'), conn_max_age=600),
}

USE_S3 = str(os.getenv('USE_S3', 'False'))

if USE_S3:
    AWS_ACCESS_KEY_ID = os.getenv('AWS_ACCESS_KEY_ID')
    AWS_SECRET_ACCESS_KEY = os.getenv('AWS_SECRET_ACCESS_KEY')
    AWS_STORAGE_BUCKET_NAME = os.getenv('AWS_STORAGE_BUCKET_NAME')
    AWS_S3_REGION_NAME = os.getenv('AWS_S3_REGION_NAME')
    AWS_LOCATION = 'static'
    STATICFILES_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
    DEFAULT_FILE_STORAGE = 'storages.backends.s3boto3.S3Boto3Storage'
    # Static files settings
    STATIC_URL = f'https://{AWS_STORAGE_BUCKET_NAME}.s3.amazonaws.com/static/'

    # Media files settings

else:
    STATIC_URL = '/static/'
    # Ensure your app knows where to find static files
    STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
    STATICFILES_DIRS = [
        os.path.join(BASE_DIR, 'static'),
    ]

STORAGES = {
    "default": {
        "BACKEND": "storages.backends.s3.S3Storage",
    },
    'staticfiles': {
        'BACKEND': 'django.contrib.staticfiles.storage.StaticFilesStorage',
    },
}

STATIC_URL = '/static/'
# Ensure your app knows where to find static files

# Twilio Message

TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')

TWILIO_SMS_NUMBER = os.getenv('TWILIO_SMS_NUMBER')
TWILIO_WHATSAPP_NUMBER = os.getenv('TWILIO_WHATSAPP_NUMBER')
TWILIO_WHATSAPP_LOGIN_CONTENT_SID = os.getenv(
    'TWILIO_WHATSAPP_LOGIN_CONTENT_SID')

FRONTEND_PROD_URL = os.getenv('FRONTEND_PROD_URL')

SENDGRID_API_KEY = os.getenv('SENDGRID_API_KEY')
SENDGRID_FROM_EMAIL = os.getenv('SENDGRID_FROM_EMAIL')

INVESTMONEY_LOGO_BLACK_PNG_URL = os.getenv('INVESTMONEY_LOGO_BLACK_PNG_URL')

COBEXPRESS_ACCOUNT_ACCESS_KEY = os.getenv('COBEXPRESS_ACCOUNT_ACCESS_KEY')
COBEXPRESS_GENERAL_ACCESS_KEY = os.getenv('COBEXPRESS_GENERAL_ACCESS_KEY')

COBEXPRESS_HOMOLOG_URL_SEND_BANK_SLIP = os.getenv(
    'COBEXPRESS_HOMOLOG_URL_SEND_BANK_SLIP')
COBEXPRESS_HOMOLOG_URL_GET_BANK_SLIP = os.getenv(
    'COBEXPRESS_HOMOLOG_URL_GET_BANK_SLIP')

DATACORP_TOKEN_ID_KEY = os.getenv('DATACORP_TOKEN_ID_KEY')
DATACORP_TOKEN_SECRET_KEY = os.getenv('DATACORP_TOKEN_SECRET_KEY')
DATACORP_ACCESS_TOKEN = os.getenv('DATACORP_ACCESS_TOKEN')
DATACORP_URL_GET_ADDRESS = os.getenv('DATACORP_URL_GET_ADDRESS')

GOOGLE_API_KEY = os.getenv('GOOGLE_API_KEY')

# Password validation
# https://docs.djangoproject.com/en/5.1/ref/settings/#auth-password-validators

AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PAGINATION_CLASS': 'utils.pagination.CustomPagination',
    "DEFAULT_FILTER_BACKENDS": ["django_filters.rest_framework.DjangoFilterBackend"],
}


# Internationalization
# https://docs.djangoproject.com/en/5.1/topics/i18n/

LANGUAGE_CODE = 'pt-br'

TIME_ZONE = 'America/Sao_Paulo'


USE_I18N = True

USE_TZ = True

TIME_INPUT_FORMATS = [
    '%H:%M:%S',     # '14:30:59'
    '%H:%M',        # '14:30'
]

DATE_FORMAT = "d/M/Y"


# Static files (CSS, JavaScript, Images)
# https://docs.djangoproject.com/en/5.1/howto/static-files/


# Default primary key field type
# https://docs.djangoproject.com/en/5.1/ref/settings/#default-auto-field

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
PREFERRED_URL_SCHEME = 'https'
SWAGGER_SETTINGS = {
    'SECURITY_DEFINITIONS': {
        'Bearer': {
            'type': 'apiKey',
            'name': 'Authorization',
            'in': 'header'
        }
    },
    'DOC_EXPANSION': 'none',  # This will collapse all endpoints by default
    'DEFAULT_MODEL_DEPTH': -1
}
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(days=7),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=1),
    'BLACKLIST_AFTER_ROTATION': True,  # Enable token blacklisting after use
    'ROTATE_REFRESH_TOKENS': True,     # Rotate refresh tokens on new request
}
JAZZMIN_SETTINGS = {
    # title of the window (Will default to current_admin_site.site_title if absent or None)
    "site_title": "Investmoney",

    # Title on the login screen (19 chars max) (defaults to current_admin_site.site_header if absent or None)
    "site_header": "INVESTMONEY SA",

    # Title on the brand (19 chars max) (defaults to current_admin_site.site_header if absent or None)
    "site_brand": "INVESTMONEY",

    # Logo to use for your site, must be present in static files, used for brand on top left
    "site_logo": "Investmoney-shield-white.png",

    # Logo to use for your site, must be present in static files, used for login form logo (defaults to site_logo)
    "login_logo": "Investmoney-black.png",

    # Logo to use for login form in dark themes (defaults to login_logo)
    "login_logo_dark": "logo-shield.svg",

    # CSS classes that are applied to the logo above
    "site_logo_classes": "img-circle",

    # Relative path to a favicon for your site, will default to site_logo if absent (ideally 32x32 px)
    "site_icon": None,

    # Welcome text on the login screen
    "welcome_sign": "Bem-vindo a Administração Investmoney SA",

    # Copyright on the footer
    "copyright": "Invest Money Ltd",

    # List of model admins to search from the search bar, search bar omitted if excluded
    # If you want to use a single search field you dont need to use a list, you can use a simple string
    "search_model": ["auth.User", "auth.Group"],

    # Field name on user model that contains avatar ImageField/URLField/Charfield or a callable that receives the user
    "user_avatar": None,
    "icons": {
        "auth": "fas fa-users-cog",
        "auth.user": "fas fa-user",
        "auth.Group": "fas fa-users",

        # Ícones personalizados para o app `explorer`
        "drawee": "fas fa-globe",  # Ícone para o app drawee
        "drawee.Address": "fas fa-map-marker-alt",
        "drawee.Business": "fas fa-utensils",
        "drawee.Drawee": "fas fa-user",
        "drawee.Operation": "fas fa-file",
        "drawee.PersonalDocument": "fas fa-passport",
        "drawee.Person": "fas fa-users",
        "drawee.Spouse": "fas fa-male",
        "assignor.Assignor": "fas fa-hospital-user",
    },
}
