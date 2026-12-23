import uuid

from django.db import models
from django.utils.crypto import salted_hmac


class User(models.Model):
    """비밀번호 없이 이메일만으로 식별하는 사용자"""
    email = models.EmailField(primary_key=True)

    REQUIRED_FIELDS = []
    USERNAME_FIELD = 'email'
    is_anonymous = False
    is_authenticated = True
    is_active = True

    # Django 6.1부터 login()이 항상 호출한다. 비밀번호가 없으므로 이메일로 만든다
    def get_session_auth_hash(self):
        return salted_hmac('accounts.User', self.email, algorithm='sha256').hexdigest()


class Token(models.Model):
    """이메일로 보내는 로그인 링크에 담기는 일회용 토큰"""
    email = models.EmailField()
    uid = models.CharField(default=uuid.uuid4, max_length=40)
