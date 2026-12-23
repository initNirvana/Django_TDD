from unittest.mock import patch

from django.contrib import auth
from django.test import TestCase

from accounts.models import Token, User


class SendLoginEmailTest(TestCase):
    @patch('accounts.views.send_mail')
    def test_mails_login_link(self, mock_send_mail):
        response = self.client.post(
            '/accounts/send_login_email', data={'email': 'Edith@Example.com'}, follow=True
        )

        token = Token.objects.get()
        self.assertEqual(token.email, 'edith@example.com')
        mock_send_mail.assert_called_once()
        _, body, _, to_list = mock_send_mail.call_args.args
        self.assertIn(f'http://testserver/accounts/login?token={token.uid}', body)
        self.assertEqual(to_list, ['edith@example.com'])
        self.assertContains(response, '메일을 확인해 주세요')

    @patch('accounts.views.send_mail')
    def test_invalid_email_sends_nothing(self, mock_send_mail):
        for data in ({}, {'email': ''}, {'email': 'edith'}, {'email': 'a@b.com\nBcc: c@d.com'}):
            with self.subTest(data=data):
                response = self.client.post('/accounts/send_login_email', data=data, follow=True)
                self.assertContains(response, '올바른 이메일 주소를 입력해 주세요')
        mock_send_mail.assert_not_called()
        self.assertEqual(Token.objects.count(), 0)

    def test_get_is_not_allowed(self):
        self.assertEqual(self.client.get('/accounts/send_login_email').status_code, 405)


class LoginTest(TestCase):
    @patch('accounts.views.auth')
    def test_passes_token_to_authenticate(self, mock_auth):
        mock_auth.authenticate.return_value = None
        response = self.client.get('/accounts/login?token=abcd123')
        mock_auth.authenticate.assert_called_once_with(response.wsgi_request, uid='abcd123')
        mock_auth.login.assert_not_called()

    def test_valid_token_logs_in(self):
        token = Token.objects.create(email='edith@example.com')
        response = self.client.get(f'/accounts/login?token={token.uid}')
        self.assertRedirects(response, '/')
        self.assertEqual(auth.get_user(self.client).email, 'edith@example.com')

    def test_used_bad_or_missing_token_does_not_log_in(self):
        token = Token.objects.create(email='edith@example.com')
        self.client.get(f'/accounts/login?token={token.uid}')
        self.client.post('/accounts/logout')
        for query in (f'?token={token.uid}', '?token=bad', ''):
            with self.subTest(query=query):
                response = self.client.get(f'/accounts/login{query}', follow=True)
                self.assertContains(response, '이미 사용했거나 잘못된 로그인 링크입니다')
                self.assertFalse(auth.get_user(self.client).is_authenticated)


class LogoutTest(TestCase):
    def test_logout_is_post_only(self):
        self.client.force_login(User.objects.create(email='edith@example.com'))
        self.assertEqual(self.client.get('/accounts/logout').status_code, 405)
        self.assertTrue(auth.get_user(self.client).is_authenticated)
        self.assertRedirects(self.client.post('/accounts/logout'), '/')
        self.assertFalse(auth.get_user(self.client).is_authenticated)
