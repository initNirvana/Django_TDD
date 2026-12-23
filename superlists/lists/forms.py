from django import forms

from lists.models import Item

EMPTY_ITEM_ERROR = '빈 아이템은 추가할 수 없습니다'
DUPLICATE_ITEM_ERROR = '이미 리스트에 있는 아이템입니다'


class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = ['text']
        widgets = {
            'text': forms.TextInput(attrs={
                'id': 'id_new_item',
                'placeholder': '작업 아이템 입력',
                'aria-label': '작업 아이템',
            }),
        }
        error_messages = {'text': {'required': EMPTY_ITEM_ERROR}}


class ExistingListItemForm(ItemForm):
    def __init__(self, for_list, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.instance.list = for_list

    # Django 5.0의 fields 기반 UniqueConstraint는 violation_error_message를 쓰지 않고,
    # ModelForm은 폼에 없는 list 필드가 낀 제약을 검사에서 빼기 때문에 직접 확인한다.
    def clean_text(self):
        text = self.cleaned_data['text']
        if self.instance.list.item_set.filter(text=text).exists():
            raise forms.ValidationError(DUPLICATE_ITEM_ERROR)
        return text
