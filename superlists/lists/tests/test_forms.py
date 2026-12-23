from django.test import TestCase

from lists.forms import (
    DUPLICATE_ITEM_ERROR,
    EMPTY_ITEM_ERROR,
    ExistingListItemForm,
    ItemForm,
)
from lists.models import Item, List


class ItemFormTest(TestCase):
    def test_renders_placeholder_and_id(self):
        html = ItemForm().as_p()
        self.assertIn('placeholder="작업 아이템 입력"', html)
        self.assertIn('id="id_new_item"', html)

    def test_rejects_missing_empty_and_whitespace_items(self):
        for data in ({}, {'text': ''}, {'text': ' \t\n'}):
            with self.subTest(data=data):
                self.assertEqual(ItemForm(data=data).errors, {'text': [EMPTY_ITEM_ERROR]})


class ExistingListItemFormTest(TestCase):
    def setUp(self):
        self.list = List.objects.create()
        Item.objects.create(list=self.list, text='공작깃털 사기')

    def test_rejects_empty_item(self):
        form = ExistingListItemForm(for_list=self.list, data={'text': ''})
        self.assertEqual(form.errors, {'text': [EMPTY_ITEM_ERROR]})

    def test_rejects_duplicate_item_ignoring_surrounding_whitespace(self):
        for text in ('공작깃털 사기', '  공작깃털 사기 '):
            with self.subTest(text=text):
                form = ExistingListItemForm(for_list=self.list, data={'text': text})
                self.assertEqual(form.errors, {'text': [DUPLICATE_ITEM_ERROR]})

    def test_accepts_item_that_exists_in_another_list(self):
        form = ExistingListItemForm(for_list=List.objects.create(), data={'text': '공작깃털 사기'})
        self.assertTrue(form.is_valid())

    def test_save_adds_item_to_list(self):
        form = ExistingListItemForm(for_list=self.list, data={'text': '그물 만들기'})
        self.assertEqual(form.save().list, self.list)
