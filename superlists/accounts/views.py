from urllib.parse import urlencode

from django import forms
from django.contrib import auth, messages
from django.core.mail import send_mail
from django.shortcuts import redirect
from django.urls import reverse
from django.views.decorators.http import require_POST

from accounts.models import Token


@require_POST
def send_login_email(request):
    try:
        email = forms.EmailField().clean(request.POST.get('email')).lower()
    except forms.ValidationError:
        messages.error(request, '올바른 이메일 주소를 입력해 주세요')
        return redirect('home')
    token = Token.objects.create(email=email)
    query = urlencode({'token': token.uid})
    url = request.build_absolute_uri(f"{reverse('login')}?{query}")
    send_mail(
        'To-Do 리스트 로그인 링크',
        f'아래 링크를 열면 로그인됩니다. 한 번만 사용할 수 있습니다.\n\n{url}',
        None,
        [email],
    )
    messages.success(request, '메일을 확인해 주세요. 로그인 링크를 보냈습니다')
    return redirect('home')


def login(request):
    user = auth.authenticate(request, uid=request.GET.get('token'))
    if user:
        auth.login(request, user)
    else:
        messages.error(request, '이미 사용했거나 잘못된 로그인 링크입니다')
    return redirect('home')


@require_POST
def logout(request):
    auth.logout(request)
    return redirect('home')
