from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import mixins, viewsets
from rest_framework.authtoken.models import Token
from rest_framework.exceptions import ValidationError
from rest_framework.filters import SearchFilter
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.authentication import redeem_token
from lists.models import Item, List

from .filters import ItemFilter, StableOrderingFilter
from .serializers import ItemSerializer, ListSerializer, LoginTokenSerializer


class TokenExchangeView(APIView):
    """이메일로 받은 일회용 로그인 토큰을 API 키로 바꿔 준다"""

    # 만료된 키를 헤더에 단 채로 와도 새 키를 받을 수 있어야 한다
    authentication_classes = []
    permission_classes = [AllowAny]
    throttle_scope = 'token'

    def post(self, request):
        serializer = LoginTokenSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = redeem_token(serializer.validated_data['uid'])
        if user is None:
            raise ValidationError({'uid': ['유효하지 않거나 이미 사용한 토큰입니다']}, code='invalid')
        token, _ = Token.objects.get_or_create(user=user)
        return Response({'token': token.key})


class ListViewSet(mixins.ListModelMixin,
                  mixins.CreateModelMixin,
                  mixins.RetrieveModelMixin,
                  mixins.DestroyModelMixin,
                  viewsets.GenericViewSet):
    serializer_class = ListSerializer

    def get_queryset(self):
        # name이 첫 아이템을 읽으므로 미리 가져오지 않으면 리스트마다 쿼리가 나간다
        return (List.objects.filter(owner=self.request.user)
                .prefetch_related('item_set')
                .order_by('-id'))

    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)


class ItemViewSet(viewsets.ModelViewSet):
    serializer_class = ItemSerializer
    filter_backends = [DjangoFilterBackend, SearchFilter, StableOrderingFilter]
    filterset_class = ItemFilter
    search_fields = ['text']
    ordering_fields = ['id', 'text']

    def get_queryset(self):
        return Item.objects.filter(list__owner=self.request.user)
