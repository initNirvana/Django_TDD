import uuid

from django.db import models


class User(models.Model):
    """비밀번호 없이 이메일만으로 식별하는 사용자"""
    email = models.EmailField(primary_key=True)

    REQUIRED_FIELDS = []
    USERNAME_FIELD = 'email'
    is_anonymous = False
    is_authenticated = True
    is_active = True


class Token(models.Model):
    """이메일로 보내는 로그인 링크에 담기는 일회용 토큰"""
    email = models.EmailField()
    uid = models.CharField(default=uuid.uuid4, max_length=40)
