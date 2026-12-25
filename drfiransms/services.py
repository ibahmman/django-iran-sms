import requests, json
from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from zeep import Client


class ParsianWebcoIr:
    """
        token
        TemplateID
        MessageVars
        Receiver
        delay
    """
    TOKEN = None
    HEADERS = {"Content-Type": "application/x-www-form-urlencoded"}
    def __init__(self, mobile, *args, **kwargs):
        try:
            # Give TOKEN from DJANGO_IRAN_SMS { PARSIAN_WEBCO_IR { TOKEN } }
            if not hasattr(settings, 'DJANGO_IRAN_SMS'):
                raise ImproperlyConfigured('DJANGO_IRAN_SMS must be defined in settings.py .')

            if 'PARSIAN_WEBCO_IR' not in settings.DJANGO_IRAN_SMS:
                raise ImproperlyConfigured('PARSIAN_WEBCO_IR must be defined in settings.py -> DJANGO_IRAN_SMS.')

            if 'API_KEY' not in settings.DJANGO_IRAN_SMS['PARSIAN_WEBCO_IR']:
                raise ImproperlyConfigured('API_KEY must be defined in settings.py -> DJANGO_IRAN_SMS:PARSIAN_WEBCO_IR.')
        except ImproperlyConfigured as e:
            print(f"Configuration Error: {e}")
            raise
        else:
            self.TOKEN = settings.DJANGO_IRAN_SMS['PARSIAN_WEBCO_IR']['API_KEY']
        self.RECEIVER = mobile

    def send_otp_code(self, code, template_id=None):
        try:
            if not template_id:
                if not hasattr(settings, 'DJANGO_IRAN_SMS'):
                    raise ImproperlyConfigured('DJANGO_IRAN_SMS must be defined in settings.py .')

                if 'PARSIAN_WEBCO_IR' not in settings.DJANGO_IRAN_SMS:
                    raise ImproperlyConfigured('PARSIAN_WEBCO_IR must be defined in settings.py -> DJANGO_IRAN_SMS.')

                if 'TEMPLATES' not in settings.DJANGO_IRAN_SMS['PARSIAN_WEBCO_IR']:
                    raise ImproperlyConfigured('TEMPLATES must be defined in settings.py -> DJANGO_IRAN_SMS:PARSIAN_WEBCO_IR.')

                if 'OTP_CODE' not in settings.DJANGO_IRAN_SMS['PARSIAN_WEBCO_IR']['TEMPLATES']:
                    raise ImproperlyConfigured('OTP_CODE must be defined in settings.py -> DJANGO_IRAN_SMS:PARSIAN_WEBCO_IR:TEMPLATES.')

                template_id = settings.DJANGO_IRAN_SMS['PARSIAN_WEBCO_IR']['TEMPLATES']['OTP_CODE']

            api_url = 'https://api.parsianwebco.ir/webservice-send-sms/send'
            data = {
                'token': self.TOKEN,
                'TemplateID': template_id,
                'MessageVars': code,
                'Receiver': self.RECEIVER,
                'delay': 1
            }
            return json.loads(requests.post(url=api_url, data=data, headers=self.HEADERS).content)
            """
                response:
                    status:
                        200 ok
                        100 faild
                        401 no authenticated
            """
        except ImproperlyConfigured as e:
            print(f"Configuration Error: {e}")
            raise
        return False

    def send_message(self, message, template_id):
        try:
            api_url = 'https://api.parsianwebco.ir/webservice-send-sms/send'
            data = {
                'token': self.TOKEN,
                'TemplateID': template_id,
                'MessageVars': message,
                'Receiver': self.RECEIVER,
                'delay': 1
            }
            return json.loads(requests.post(url=api_url, data=data, headers=self.HEADERS).content)
            """
                response:
                    status:
                        200 ok
                        100 faild
                        401 no authenticated
            """
        except:
            return False


class MeliPayamakCom:
    '''
    username
    password
    from
    to
    text
    '''
    USERNAME = None
    PASSWORD = None
    FROM = None

    def __init__(self, mobile, *args, **kwargs):
        try:
            # Give TOKEN from DJANGO_IRAN_SMS { PARSIAN_WEBCO_IR { TOKEN } }
            if not hasattr(settings, 'DJANGO_IRAN_SMS'):
                raise ImproperlyConfigured('DJANGO_IRAN_SMS must be defined in settings.py .')

            if 'MELI_PAYAMAK_COM' not in settings.DJANGO_IRAN_SMS:
                raise ImproperlyConfigured('MELI_PAYAMAK_COM must be defined in settings.py -> DJANGO_IRAN_SMS.')

            if 'USERNAME' not in settings.DJANGO_IRAN_SMS['MELI_PAYAMAK_COM']:
                raise ImproperlyConfigured('USERNAME must be defined in settings.py -> DJANGO_IRAN_SMS:MELI_PAYAMAK_COM.')

            if 'PASSWORD' not in settings.DJANGO_IRAN_SMS['MELI_PAYAMAK_COM']:
                raise ImproperlyConfigured('PASSWORD must be defined in settings.py -> DJANGO_IRAN_SMS:MELI_PAYAMAK_COM.')
            
            if 'FROM' not in settings.DJANGO_IRAN_SMS['MELI_PAYAMAK_COM']:
                raise ImproperlyConfigured('FROM must be defined in settings.py -> DJANGO_IRAN_SMS:MELI_PAYAMAK_COM.')
        
        except ImproperlyConfigured as e:
            print(f"Configuration Error: {e}")
            raise
        else:
            self.USERNAME = settings.DJANGO_IRAN_SMS['MELI_PAYAMAK_COM']['USERNAME']
            self.PASSWORD = settings.DJANGO_IRAN_SMS['MELI_PAYAMAK_COM']['PASSWORD']
            self.FROM = settings.DJANGO_IRAN_SMS['MELI_PAYAMAK_COM']['FROM']
        self.RECEIVER = mobile

    def send_message(self, message):
        try:
            client = Client(wsdl='https://api.payamak-panel.com/post/Send.asmx?wsdl')
            data = {
                'username': self.USERNAME,
                'password': self.PASSWORD,
                'from': self.FROM,
                'to': self.RECEIVER,
                'text': message,
                'isflash': False
            }

            response = client.service.SendSimpleSMS2(**data)
            return response
            """
                response:
                    status:
                        recld (Unique value for each successful submission)
                        0   The username or password is incorrect.
                        2   Not enough credit.
                        3   Limit on daily sending.
                        4   Limit on sending volume.
                        5   The sender's number is not valid.
                        6   The system is being updated.
                        7   The text contains the filtered word.
                        9   Sending from public lines via web service is not possible.
                        10  The desired user is not active.
                        11  Not sent.
                        12  The user's credentials are not complete.
                        14  The text contains a link.
                        15  Sending to more than 1 mobile number is not possible without inserting "لغو11".
                        16  No recipient number found
                        17  The text of the SMS is empty.
                        35  In REST, it means that the number is on the blacklist of communications.
            """
        except:
            return False


class KavenegarCom:
    '''
    API_KEY
    receptor
    message
    sender
    '''
    API_KEY = None
    SENDER = None
    
    def __init__(self, mobile, *args, **kwargs):
        try:
            # Give TOKEN from DJANGO_IRAN_SMS { PARSIAN_WEBCO_IR { TOKEN } }
            if not hasattr(settings, 'DJANGO_IRAN_SMS'):
                raise ImproperlyConfigured('DJANGO_IRAN_SMS must be defined in settings.py .')

            if 'KAVENEGAR_COM' not in settings.DJANGO_IRAN_SMS:
                raise ImproperlyConfigured('KAVENEGAR_COM must be defined in settings.py -> DJANGO_IRAN_SMS.')

            if 'API_KEY' not in settings.DJANGO_IRAN_SMS['KAVENEGAR_COM']:
                raise ImproperlyConfigured('API_KEY must be defined in settings.py -> DJANGO_IRAN_SMS:KAVENEGAR_COM.')

            if 'FROM' not in settings.DJANGO_IRAN_SMS['KAVENEGAR_COM']:
                raise ImproperlyConfigured('FROM must be defined in settings.py -> DJANGO_IRAN_SMS:KAVENEGAR_COM.')

        except ImproperlyConfigured as e:
            print(f"Configuration Error: {e}")
            raise
        else:
            self.API_KEY = settings.DJANGO_IRAN_SMS['KAVENEGAR_COM']['API_KEY']
            self.SENDER = settings.DJANGO_IRAN_SMS['KAVENEGAR_COM']['FROM']
        self.RECEIVER = mobile


    def send_message(self, message):
        try:
            api_url = f'https://api.kavenegar.com/v1/{self.API_KEY}/sms/send.json'
            data = {
                'sender': self.SENDER,
                'receptor': self.RECEIVER,
                'message': message,
            }
            response = requests.post(url=api_url, data=data)
            return response
            """
                response:
                    messageid Unique identifier of this SMS (To know the status of the sent SMS, this value is the input to the Status method.)
                    status:
                        200   if status is 10 & 5 , message received.
                        400   The parameters are incomplete.
                        401   Account has been deactivated.
                        403   The API-Key identification code is not valid.
                        406   Empty mandatory parameters sent.
                        411   The recipient is invalid.
                        412   The sender is invalid.
                        413   The message is empty or the message length exceeds the allowed limit. The maximum length of the entire SMS text is 900 characters.
                        414   The request volume exceeds the allowed limit, sending SMS: maximum 200 records per call and status control: maximum 500 records per call
                        416   The originating service IP does not match the settings.
                        418   Your credit is not sufficient.
                        451   Excessive calls within a specific time period are restricted to IP addresses.
            """
        except:
            return False


class FarazSMSService:
    '''
    API_KEY
    FROM / LINE_NUMBER
    NUMBER_FORMAT
    TEMPLATES.OTP_CODE
    '''
    API_KEY = None
    LINE_NUMBER = None
    NUMBER_FORMAT = 'english'
    BASE_URL = 'https://api.farazsms.com'
    HEADERS = {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
    }

    def __init__(self, mobile, *args, **kwargs):
        try:
            if not hasattr(settings, 'DJANGO_IRAN_SMS'):
                raise ImproperlyConfigured('DJANGO_IRAN_SMS must be defined in settings.py .')

            if 'FARAZSMS_COM' not in settings.DJANGO_IRAN_SMS:
                raise ImproperlyConfigured('FARAZSMS_COM must be defined in settings.py -> DJANGO_IRAN_SMS.')

            faraz_settings = settings.DJANGO_IRAN_SMS['FARAZSMS_COM']

            if 'API_KEY' not in faraz_settings:
                raise ImproperlyConfigured('API_KEY must be defined in settings.py -> DJANGO_IRAN_SMS:FARAZSMS_COM.')

            if 'FROM' not in faraz_settings and 'LINE_NUMBER' not in faraz_settings:
                raise ImproperlyConfigured('FROM or LINE_NUMBER must be defined in settings.py -> DJANGO_IRAN_SMS:FARAZSMS_COM.')

        except ImproperlyConfigured as e:
            print(f"Configuration Error: {e}")
            raise
        else:
            self.API_KEY = faraz_settings['API_KEY']
            self.LINE_NUMBER = faraz_settings.get('LINE_NUMBER') or faraz_settings.get('FROM')
            self.NUMBER_FORMAT = faraz_settings.get('NUMBER_FORMAT', 'english')
            self.OTP_ATTRIBUTE = faraz_settings.get('OTP_ATTRIBUTE', 'code')
            self.HEADERS = {
                'Api-Key': self.API_KEY,
                'Content-Type': 'application/json',
                'Accept': 'application/json',
            }
        self.RECEIVER = mobile

    def _request(self, method, path, payload=None):
        api_url = f'{self.BASE_URL}{path}'
        if method == 'GET':
            return requests.get(url=api_url, headers=self.HEADERS)
        return requests.post(url=api_url, json=payload, headers=self.HEADERS)

    def send_message(self, message, recipients=None):
        try:
            if recipients is None:
                recipients = [self.RECEIVER]
            elif isinstance(recipients, str):
                recipients = [recipients]
            payload = {
                'text': message,
                'recipients': list(recipients),
                'line_number': self.LINE_NUMBER,
                'number_format': self.NUMBER_FORMAT or 'english',
            }
            return self._request('POST', '/ws/v1/sms/simple', payload)
            """
                response:
                    status: success | error
                    data:
                        id
                        type: simple
                        status: in-queue
            """
        except:
            return False

    def send_pattern(self, code, attributes=None, recipient=None):
        try:
            payload = {
                'code': code,
                'attributes': attributes or {},
                'recipient': recipient or self.RECEIVER,
                'line_number': self.LINE_NUMBER,
                'number_format': self.NUMBER_FORMAT or 'english',
            }
            return self._request('POST', '/ws/v1/sms/pattern', payload)
            """
                response:
                    status: success | error
                    data:
                        id
                        type: pattern
                        status: in-queue
            """
        except:
            return False

    def send_otp_code(self, code, template_id=None, attributes=None):
        try:
            if not template_id:
                if not hasattr(settings, 'DJANGO_IRAN_SMS'):
                    raise ImproperlyConfigured('DJANGO_IRAN_SMS must be defined in settings.py .')

                if 'FARAZSMS_COM' not in settings.DJANGO_IRAN_SMS:
                    raise ImproperlyConfigured('FARAZSMS_COM must be defined in settings.py -> DJANGO_IRAN_SMS.')

                faraz_settings = settings.DJANGO_IRAN_SMS['FARAZSMS_COM']

                if 'TEMPLATES' not in faraz_settings:
                    raise ImproperlyConfigured('TEMPLATES must be defined in settings.py -> DJANGO_IRAN_SMS:FARAZSMS_COM.')

                if 'OTP_CODE' not in faraz_settings['TEMPLATES']:
                    raise ImproperlyConfigured('OTP_CODE must be defined in settings.py -> DJANGO_IRAN_SMS:FARAZSMS_COM:TEMPLATES.')

                template_id = faraz_settings['TEMPLATES']['OTP_CODE']

            pattern_attributes = dict(attributes or {})
            if self.OTP_ATTRIBUTE not in pattern_attributes:
                pattern_attributes[self.OTP_ATTRIBUTE] = str(code)

            return self.send_pattern(
                code=template_id,
                attributes=pattern_attributes,
                recipient=self.RECEIVER,
            )
        except ImproperlyConfigured as e:
            print(f"Configuration Error: {e}")
            raise
        except:
            return False

    def get_balance(self):
        try:
            return self._request('GET', '/ws/v1/account/balance')
            """
                response:
                    status: success | error
                    data:
                        balanceAmount
                        balanceCount
                        details
            """
        except:
            return False


SMS_SERVICE_CLASSES = {
    'PARSIAN_WEBCO_IR': ParsianWebcoIr,
    'MELI_PAYAMAK_COM': MeliPayamakCom,
    'KAVENEGAR_COM': KavenegarCom,
    'FARAZSMS_COM': FarazSMSService,
}


def get_sms_service(backend, mobile, *args, **kwargs):
    try:
        service_cls = SMS_SERVICE_CLASSES[backend]
    except KeyError:
        raise ImproperlyConfigured(f'{backend} is not a supported SMS backend.')
    return service_cls(mobile=mobile, *args, **kwargs)
