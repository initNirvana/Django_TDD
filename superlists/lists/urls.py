from django.urls import path

from lists import views


urlpatterns = [
    path('new', views.new_list, name='new-list'),
    path('<int:list_id>/', views.view_list, name='view-list'),
    # 이메일의 @ 앞부분에는 '/'가 올 수 있어 str 대신 path 변환기를 쓴다.
    path('users/<path:email>/', views.my_lists, name='my-lists'),
]
