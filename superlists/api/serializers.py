from django.db import IntegrityError, transaction
from rest_framework import serializers
from rest_framework.validators import UniqueTogetherValidator

from lists.models import Item, List

DUPLICATE_ITEM = '이미 리스트에 있는 아이템입니다'


class LoginTokenSerializer(serializers.Serializer):
    uid = serializers.CharField()


class ListSerializer(serializers.ModelSerializer):
    class Meta:
        model = List
        fields = ['id', 'owner', 'name']
        read_only_fields = ['owner']


class OwnListField(serializers.PrimaryKeyRelatedField):
    """요청한 사용자의 리스트만 고를 수 있는 필드"""

    def get_queryset(self):
        return List.objects.filter(owner=self.context['request'].user)


class ItemSerializer(serializers.ModelSerializer):
    list = OwnListField()

    class Meta:
        model = Item
        fields = ['id', 'list', 'text']
        # 모델의 default=''가 필드로 넘어와 text를 빼도 통과하므로 필수로 되돌린다
        extra_kwargs = {'text': {'required': True}}
        # 자동 생성되는 validator는 제약 조건의 violation_error_message를 쓰지 않는다
        validators = [
            UniqueTogetherValidator(
                queryset=Item.objects.all(),
                fields=['list', 'text'],
                message=DUPLICATE_ITEM,
            ),
        ]

    def save(self, **kwargs):
        # 검증과 저장 사이에 다른 요청이 같은 아이템을 먼저 저장할 수 있다
        try:
            with transaction.atomic():
                return super().save(**kwargs)
        except IntegrityError:
            raise serializers.ValidationError(
                {'non_field_errors': [DUPLICATE_ITEM]}, code='unique'
            )
