from django.db import IntegrityError
from django.test import TestCase

from accounts.models import User
from lists.models import Item, List


class ListModelTest(TestCase):
    def test_get_absolute_url(self):
        mylist = List.objects.create()
        self.assertEqual(mylist.get_absolute_url(), f'/lists/{mylist.id}/')

    def test_name_is_first_item_text(self):
        mylist = List.objects.create()
        self.assertEqual(mylist.name, '')
        Item.objects.create(list=mylist, text='첫 번째')
        Item.objects.create(list=mylist, text='두 번째')
        self.assertEqual(mylist.name, '첫 번째')

    def test_owner_is_optional(self):
        user = User.objects.create(email='edith@example.com')
        List.objects.create()
        owned = List.objects.create(owner=user)
        self.assertEqual(list(user.lists.all()), [owned])


class ItemModelTest(TestCase):
    def test_items_keep_insertion_order(self):
        mylist = List.objects.create()
        items = [Item.objects.create(list=mylist, text=text) for text in ('다', '가', '나')]
        self.assertEqual(list(mylist.item_set.all()), items)

    def test_duplicate_items_are_rejected_by_db(self):
        mylist = List.objects.create()
        Item.objects.create(list=mylist, text='중복')
        with self.assertRaises(IntegrityError):
            Item.objects.create(list=mylist, text='중복')

    def test_same_text_is_allowed_in_different_lists(self):
        Item.objects.create(list=List.objects.create(), text='중복')
        Item.objects.create(list=List.objects.create(), text='중복')
