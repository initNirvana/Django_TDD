from unittest.mock import patch

from django.db import transaction
from django.test import TestCase

from accounts.authentication import PasswordlessAuthenticationBackend, redeem_token
from accounts.models import Token, User


class RedeemTokenTest(TestCase):
    def test_creates_user_on_first_login(self):
        token = Token.objects.create(email='edith@example.com')
        user = redeem_token(token.uid)
        self.assertEqual(user, User.objects.get(email='edith@example.com'))

    def test_returns_existing_user(self):
        existing = User.objects.create(email='edith@example.com')
        token = Token.objects.create(email=existing.email)
        self.assertEqual(redeem_token(token.uid), existing)
        self.assertEqual(User.objects.count(), 1)

    def test_token_works_only_once(self):
        token = Token.objects.create(email='edith@example.com')
        redeem_token(token.uid)
        self.assertIsNone(redeem_token(token.uid))

    def test_malformed_uid_returns_none_and_keeps_tokens(self):
        Token.objects.create(email='edith@example.com')
        for uid in (None, '', 'no-such-token', 'x' * 1000, 'a\x00b', 123, ['a'], {'a': 1}):
            with self.subTest(uid=uid):
                self.assertIsNone(redeem_token(uid))
        self.assertEqual(Token.objects.count(), 1)

    def test_loses_when_another_request_redeems_first(self):
        token = Token.objects.create(email='edith@example.com')

        def redeemed_elsewhere():
            Token.objects.all().delete()
            return transaction.atomic()

        with patch('accounts.authentication.transaction') as mock_transaction:
            mock_transaction.atomic = redeemed_elsewhere
            self.assertIsNone(redeem_token(token.uid))
        self.assertEqual(User.objects.count(), 0)


class BackendTest(TestCase):
    def test_get_user(self):
        user = User.objects.create(email='edith@example.com')
        backend = PasswordlessAuthenticationBackend()
        self.assertEqual(backend.get_user('edith@example.com'), user)
        self.assertIsNone(backend.get_user('nobody@example.com'))
