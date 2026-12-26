import unittest
from unittest.mock import MagicMock, patch

import django
import requests
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.test import override_settings


MOBILE = '09123456789'
API_KEY = 'test-api-key'
LINE_NUMBER = '90008361'
PATTERN_CODE = 'otp-pattern'

FARAZ_SETTINGS = {
    'AUTHENTICATION': 'rest_framework_simplejwt',
    'SMS_BACKEND': 'FARAZSMS_COM',
    'FARAZSMS_COM': {
        'API_KEY': API_KEY,
        'FROM': LINE_NUMBER,
        'NUMBER_FORMAT': 'english',
        'TEMPLATES': {
            'OTP_CODE': PATTERN_CODE,
        },
    },
}


def _configure_django():
    if not settings.configured:
        settings.configure(
            SECRET_KEY='test-secret-key',
            USE_TZ=True,
            DJANGO_IRAN_SMS=FARAZ_SETTINGS,
        )
        django.setup()


_configure_django()

from drfiransms.services import FarazSMSService, get_sms_service  # noqa: E402


def _success_response(payload=None, status_code=200):
    response = MagicMock()
    response.status_code = status_code
    response.json.return_value = payload or {
        'status': 'success',
        'message': '',
        'data': {'id': 6976329, 'type': 'simple', 'status': 'in-queue'},
    }
    return response


class FarazSMSServiceTests(unittest.TestCase):
    def _service(self):
        return FarazSMSService(mobile=MOBILE)

    @override_settings(DJANGO_IRAN_SMS=FARAZ_SETTINGS)
    @patch('drfiransms.services.requests.post')
    def test_simple_send_posts_expected_url_headers_and_payload(self, mock_post):
        mock_post.return_value = _success_response()

        response = self._service().send_message('hello from faraz')

        mock_post.assert_called_once()
        kwargs = mock_post.call_args.kwargs
        self.assertEqual(kwargs['url'], 'https://api.farazsms.com/ws/v1/sms/simple')
        self.assertEqual(kwargs['headers'], {
            'Api-Key': API_KEY,
            'Content-Type': 'application/json',
            'Accept': 'application/json',
        })
        self.assertEqual(kwargs['json'], {
            'text': 'hello from faraz',
            'recipients': [MOBILE],
            'line_number': LINE_NUMBER,
            'number_format': 'english',
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['status'], 'success')

    @override_settings(DJANGO_IRAN_SMS=FARAZ_SETTINGS)
    @patch('drfiransms.services.requests.post')
    def test_pattern_otp_send_posts_expected_url_headers_and_payload(self, mock_post):
        mock_post.return_value = _success_response({
            'status': 'success',
            'message': '',
            'data': {'id': 6976330, 'type': 'pattern', 'status': 'in-queue'},
        })

        response = self._service().send_otp_code(code='123456')

        mock_post.assert_called_once()
        kwargs = mock_post.call_args.kwargs
        self.assertEqual(kwargs['url'], 'https://api.farazsms.com/ws/v1/sms/pattern')
        self.assertEqual(kwargs['headers']['Api-Key'], API_KEY)
        self.assertEqual(kwargs['headers']['Content-Type'], 'application/json')
        self.assertEqual(kwargs['headers']['Accept'], 'application/json')
        self.assertEqual(kwargs['json'], {
            'code': PATTERN_CODE,
            'attributes': {'code': '123456'},
            'recipient': MOBILE,
            'line_number': LINE_NUMBER,
            'number_format': 'english',
        })
        self.assertEqual(response.json()['data']['type'], 'pattern')

    @override_settings(DJANGO_IRAN_SMS=FARAZ_SETTINGS)
    @patch('drfiransms.services.requests.post')
    def test_send_pattern_accepts_custom_attributes(self, mock_post):
        mock_post.return_value = _success_response()

        self._service().send_pattern(
            code='custom-pattern',
            attributes={'var1': '1', 'var2': '2'},
            recipient=MOBILE,
        )

        self.assertEqual(mock_post.call_args.kwargs['json'], {
            'code': 'custom-pattern',
            'attributes': {'var1': '1', 'var2': '2'},
            'recipient': MOBILE,
            'line_number': LINE_NUMBER,
            'number_format': 'english',
        })

    @override_settings(DJANGO_IRAN_SMS=FARAZ_SETTINGS)
    @patch('drfiransms.services.requests.get')
    def test_get_balance_uses_account_endpoint_and_auth_headers(self, mock_get):
        mock_get.return_value = _success_response({
            'status': 'success',
            'message': '',
            'data': {'balanceAmount': 1000, 'balanceCount': 10, 'details': []},
        })

        response = self._service().get_balance()

        mock_get.assert_called_once_with(
            url='https://api.farazsms.com/ws/v1/account/balance',
            headers={
                'Api-Key': API_KEY,
                'Content-Type': 'application/json',
                'Accept': 'application/json',
            },
        )
        self.assertEqual(response.json()['data']['balanceAmount'], 1000)

    @override_settings(DJANGO_IRAN_SMS=FARAZ_SETTINGS)
    @patch('drfiransms.services.requests.post', side_effect=requests.RequestException('network down'))
    def test_simple_send_returns_false_on_request_error(self, mock_post):
        self.assertIs(self._service().send_message('hello'), False)
        mock_post.assert_called_once()

    @override_settings(DJANGO_IRAN_SMS=FARAZ_SETTINGS)
    @patch('drfiransms.services.requests.post', side_effect=requests.RequestException('network down'))
    def test_pattern_send_returns_false_on_request_error(self, mock_post):
        self.assertIs(self._service().send_otp_code(code='123456'), False)
        mock_post.assert_called_once()

    @override_settings(DJANGO_IRAN_SMS=FARAZ_SETTINGS)
    @patch('drfiransms.services.requests.get', side_effect=requests.RequestException('network down'))
    def test_get_balance_returns_false_on_request_error(self, mock_get):
        self.assertIs(self._service().get_balance(), False)
        mock_get.assert_called_once()

    @override_settings(DJANGO_IRAN_SMS={
        'AUTHENTICATION': 'rest_framework_simplejwt',
        'SMS_BACKEND': 'FARAZSMS_COM',
    })
    def test_missing_faraz_settings_raises_improperly_configured(self):
        with self.assertRaises(ImproperlyConfigured):
            FarazSMSService(mobile=MOBILE)

    @override_settings(DJANGO_IRAN_SMS={
        'AUTHENTICATION': 'rest_framework_simplejwt',
        'SMS_BACKEND': 'FARAZSMS_COM',
        'FARAZSMS_COM': {
            'FROM': LINE_NUMBER,
        },
    })
    def test_missing_api_key_raises_improperly_configured(self):
        with self.assertRaises(ImproperlyConfigured):
            FarazSMSService(mobile=MOBILE)

    @override_settings(DJANGO_IRAN_SMS={
        'AUTHENTICATION': 'rest_framework_simplejwt',
        'SMS_BACKEND': 'FARAZSMS_COM',
        'FARAZSMS_COM': {
            'API_KEY': API_KEY,
            'FROM': LINE_NUMBER,
        },
    })
    def test_otp_without_template_raises_improperly_configured(self):
        with self.assertRaises(ImproperlyConfigured):
            FarazSMSService(mobile=MOBILE).send_otp_code(code='123456')

    @override_settings(DJANGO_IRAN_SMS=FARAZ_SETTINGS)
    def test_factory_returns_faraz_sms_service(self):
        service = get_sms_service('FARAZSMS_COM', mobile=MOBILE)
        self.assertIsInstance(service, FarazSMSService)
        self.assertEqual(service.RECEIVER, MOBILE)
        self.assertEqual(service.HEADERS['Api-Key'], API_KEY)

    def test_factory_rejects_unknown_backend(self):
        with self.assertRaises(ImproperlyConfigured):
            get_sms_service('UNKNOWN_BACKEND', mobile=MOBILE)


if __name__ == '__main__':
    unittest.main()
