from django.urls import path
from rest_framework import routers

from .views import ItemViewSet, ListViewSet, TokenExchangeView

router = routers.SimpleRouter()
router.register('lists', ListViewSet, basename='api-list')
router.register('items', ItemViewSet, basename='api-item')

urlpatterns = [
    path('auth/token/', TokenExchangeView.as_view(), name='api-token'),
    *router.urls,
]
