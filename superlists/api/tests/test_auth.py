from django.core.cache import cache
from rest_framework.authtoken.models import Token as ApiToken
from rest_framework.test import APIClient, APITestCase

from accounts.models import Token as LoginToken, User

TOKEN_URL = '/api/auth/token/'


class TokenExchangeTest(APITestCase):

    def setUp(self):
        # 요청 횟수는 캐시에 쌓이므로 비우지 않으면 앞 테스트의 횟수가 이어진다
        cache.clear()

    def exchange(self, email='edith@example.com'):
        login_token = LoginToken.objects.create(email=email)
        return self.client.post(TOKEN_URL, {'uid': str(login_token.uid)})

    def test_exchanges_login_token_for_api_key(self):
        response = self.exchange()

        self.assertEqual(response.status_code, 200)
        api_token = ApiToken.objects.get(key=response.data['token'])
        self.assertEqual(api_token.user, User.objects.get(email='edith@example.com'))

    def test_issued_key_authenticates_requests(self):
        key = self.exchange().data['token']

        self.client.credentials(HTTP_AUTHORIZATION=f'Token {key}')

        self.assertEqual(self.client.get('/api/lists/').status_code, 200)

    def test_same_user_gets_same_key(self):
        self.assertEqual(self.exchange().data, self.exchange().data)

    def test_login_token_works_only_once(self):
        uid = str(LoginToken.objects.create(email='edith@example.com').uid)
        self.client.post(TOKEN_URL, {'uid': uid})

        response = self.client.post(TOKEN_URL, {'uid': uid})

        self.assertEqual(response.status_code, 400)

    def test_missing_uid_and_invalid_uid_have_different_errors(self):
        missing = self.client.post(TOKEN_URL, {})
        invalid = self.client.post(TOKEN_URL, {'uid': 'no-such-uid'})

        self.assertEqual(missing.status_code, 400)
        self.assertEqual(missing.data['uid'][0].code, 'required')
        self.assertEqual(invalid.status_code, 400)
        self.assertEqual(invalid.data['uid'][0].code, 'invalid')

    def test_stale_api_key_does_not_block_reissue(self):
        self.client.credentials(HTTP_AUTHORIZATION='Token revoked')

        self.assertEqual(self.exchange().status_code, 200)

    def test_sixth_attempt_in_a_minute_is_throttled(self):
        statuses = [
            # 헤더를 바꿔 다른 IP인 척해도 같은 클라이언트로 센다
            self.client.post(TOKEN_URL, {'uid': 'guess'}, HTTP_X_FORWARDED_FOR=f'10.0.0.{n}').status_code
            for n in range(6)
        ]

        self.assertEqual(statuses, [400] * 5 + [429])


class AuthenticationTest(APITestCase):

    def test_anonymous_request_is_401(self):
        for url in ['/api/lists/', '/api/items/']:
            with self.subTest(url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 401)
                self.assertEqual(response['WWW-Authenticate'], 'Token')

    def test_unknown_key_is_401(self):
        self.client.credentials(HTTP_AUTHORIZATION='Token nope')
        self.assertEqual(self.client.get('/api/lists/').status_code, 401)

    def test_session_user_needs_csrf_token_to_write(self):
        browser = APIClient(enforce_csrf_checks=True)
        browser.force_login(User.objects.create(email='edith@example.com'))

        self.assertEqual(browser.get('/api/lists/').status_code, 200)
        self.assertEqual(browser.post('/api/lists/').status_code, 403)
