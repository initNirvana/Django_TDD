from django.db import transaction

from accounts.models import Token, User


# shortcut: 토큰에 만료 시각이 없어 쓰지 않은 링크가 계속 유효하다, 실제 메일을 발송하기 전에 Token에 생성 시각을 추가해 만료시킨다
def redeem_token(uid):
    """returns User or None; creates the user on first login; deletes the token; safe for malformed uid"""
    token = Token.objects.filter(uid=uid).first()
    if token is None:
        return None
    with transaction.atomic():
        # 같은 링크가 동시에 두 번 열려도 실제로 행을 지운 쪽만 통과한다.
        deleted, _ = Token.objects.filter(pk=token.pk).delete()
        if not deleted:
            return None
        user, _ = User.objects.get_or_create(email=token.email)
    return user


class PasswordlessAuthenticationBackend:
    def authenticate(self, request, uid):
        return redeem_token(uid)

    def get_user(self, email):
        return User.objects.filter(pk=email).first()
