import django
from django.conf import settings


if not settings.configured:
    settings.configure(
        SECRET_KEY='test-secret-key',
        USE_TZ=True,
        DJANGO_IRAN_SMS={
            'AUTHENTICATION': 'rest_framework_simplejwt',
            'SMS_BACKEND': 'FARAZSMS_COM',
            'FARAZSMS_COM': {
                'API_KEY': 'test-api-key',
                'FROM': '90008361',
                'NUMBER_FORMAT': 'english',
                'TEMPLATES': {
                    'OTP_CODE': 'otp-pattern',
                },
            },
        },
    )

django.setup()
