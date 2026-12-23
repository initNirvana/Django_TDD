from django.test import TestCase

from accounts.models import User
from lists.forms import DUPLICATE_ITEM_ERROR, EMPTY_ITEM_ERROR
from lists.models import Item, List


class HomePageTest(TestCase):
    def test_uses_home_template(self):
        response = self.client.get('/')
        self.assertTemplateUsed(response, 'home.html')
        self.assertContains(response, 'name="text"')


class NewListTest(TestCase):
    def test_saves_item_and_redirects_to_new_list(self):
        response = self.client.post('/lists/new', data={'text': '신규 작업 아이템'})
        new_item = Item.objects.get()
        self.assertEqual(new_item.text, '신규 작업 아이템')
        self.assertIsNone(new_item.list.owner)
        self.assertRedirects(response, f'/lists/{new_item.list.id}/')

    def test_invalid_input_shows_error_and_saves_nothing(self):
        for data in ({}, {'text': ''}, {'text': '   '}):
            with self.subTest(data=data):
                response = self.client.post('/lists/new', data=data)
                self.assertContains(response, EMPTY_ITEM_ERROR)
                self.assertTemplateUsed(response, 'home.html')
                self.assertEqual(List.objects.count(), 0)

    def test_get_is_not_allowed(self):
        self.assertEqual(self.client.get('/lists/new').status_code, 405)

    def test_owner_is_saved_when_logged_in(self):
        user = User.objects.create(email='edith@example.com')
        self.client.force_login(user)
        self.client.post('/lists/new', data={'text': '내 작업'})
        self.assertEqual(List.objects.get().owner, user)


class ListViewTest(TestCase):
    def setUp(self):
        self.list = List.objects.create()
        self.url = f'/lists/{self.list.id}/'

    def test_displays_only_items_for_that_list(self):
        Item.objects.create(text='itemey 1', list=self.list)
        Item.objects.create(text='itemey 2', list=self.list)
        Item.objects.create(text='other list item', list=List.objects.create())

        response = self.client.get(self.url)

        self.assertTemplateUsed(response, 'list.html')
        self.assertContains(response, '1: itemey 1')
        self.assertContains(response, '2: itemey 2')
        self.assertNotContains(response, 'other list item')

    def test_item_text_is_escaped(self):
        Item.objects.create(text='<script>alert(1)</script>', list=self.list)
        self.assertNotContains(self.client.get(self.url), '<script>')

    def test_form_posts_to_the_same_list(self):
        self.assertContains(self.client.get(self.url), f'action="{self.url}"')

    def test_post_adds_item_to_existing_list(self):
        response = self.client.post(self.url, data={'text': '추가 아이템'})
        self.assertRedirects(response, self.url)
        self.assertEqual(Item.objects.get().list, self.list)
        self.assertEqual(List.objects.count(), 1)

    def test_invalid_input_shows_error_and_saves_nothing(self):
        Item.objects.create(text='중복', list=self.list)
        for data, error in (
            ({}, EMPTY_ITEM_ERROR),
            ({'text': '  '}, EMPTY_ITEM_ERROR),
            ({'text': '중복'}, DUPLICATE_ITEM_ERROR),
        ):
            with self.subTest(data=data):
                self.assertContains(self.client.post(self.url, data=data), error)
                self.assertEqual(self.list.item_set.count(), 1)

    def test_unknown_list_returns_404(self):
        for list_id in (self.list.id + 1, 10 ** 30):
            with self.subTest(list_id=list_id):
                url = f'/lists/{list_id}/'
                self.assertEqual(self.client.get(url).status_code, 404)
                self.assertEqual(self.client.post(url, {'text': 'x'}).status_code, 404)


class OwnedListTest(TestCase):
    def setUp(self):
        self.owner = User.objects.create(email='edith@example.com')
        self.other = User.objects.create(email='francis@example.com')
        self.list = List.objects.create(owner=self.owner)
        self.url = f'/lists/{self.list.id}/'

    def assertListIsHidden(self):
        self.assertEqual(self.client.get(self.url).status_code, 404)
        self.assertEqual(self.client.post(self.url, {'text': '침입'}).status_code, 404)
        self.assertEqual(self.list.item_set.count(), 0)

    def test_owner_can_view_and_edit(self):
        self.client.force_login(self.owner)
        self.assertEqual(self.client.get(self.url).status_code, 200)
        self.assertRedirects(self.client.post(self.url, {'text': '내 작업'}), self.url)

    def test_other_user_cannot_view_or_edit(self):
        self.client.force_login(self.other)
        self.assertListIsHidden()

    def test_anonymous_user_cannot_view_or_edit(self):
        self.assertListIsHidden()

    def test_logged_in_user_can_open_anonymous_list(self):
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(f'/lists/{List.objects.create().id}/').status_code, 200)


class MyListsTest(TestCase):
    def setUp(self):
        self.owner = User.objects.create(email='edith@example.com')
        self.other = User.objects.create(email='francis@example.com')

    def test_shows_only_own_lists(self):
        for owner, text in ((self.owner, '내 작업'), (self.other, '남의 작업')):
            Item.objects.create(list=List.objects.create(owner=owner), text=text)
        self.client.force_login(self.owner)
        response = self.client.get('/lists/users/edith@example.com/')
        self.assertContains(response, '내 작업')
        self.assertNotContains(response, '남의 작업')

    def test_others_get_404(self):
        url = '/lists/users/edith@example.com/'
        self.assertEqual(self.client.get(url).status_code, 404)
        self.client.force_login(self.other)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_email_with_slash_works(self):
        user = User.objects.create(email='a/b@example.com')
        self.client.force_login(user)
        self.assertContains(self.client.get('/'), '/lists/users/a/b@example.com/')
        self.assertEqual(self.client.get('/lists/users/a/b@example.com/').status_code, 200)
