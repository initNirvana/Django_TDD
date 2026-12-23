import django_filters
from rest_framework.filters import OrderingFilter

from lists.models import Item, List


def own_lists(request):
    return List.objects.filter(owner=request.user)


class ItemFilter(django_filters.FilterSet):
    # 남의 리스트와 없는 리스트가 같은 오류를 내도록 선택지를 내 리스트로 좁힌다
    list = django_filters.ModelChoiceFilter(queryset=own_lists)

    class Meta:
        model = Item
        fields = ['list']


class StableOrderingFilter(OrderingFilter):
    """값이 같은 행도 순서가 정해지도록 마지막에 id로 정렬한다"""

    def get_ordering(self, request, queryset, view):
        ordering = super().get_ordering(request, queryset, view)
        return [*ordering, 'id'] if ordering else ordering
