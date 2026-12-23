from unittest.mock import patch

from rest_framework.validators import UniqueTogetherValidator

from lists.models import Item

from .base import ApiTestCase

URL = '/api/items/'


class ItemApiTest(ApiTestCase):

    def setUp(self):
        super().setUp()
        self.item = Item.objects.create(list=self.my_list, text='우유 사기')
        self.other_item = Item.objects.create(list=self.other_list, text='비밀')
        self.item_url = f'{URL}{self.item.id}/'

    def test_create(self):
        response = self.client.post(URL, {'list': self.my_list.id, 'text': '빵 사기'})

        self.assertEqual(response.status_code, 201)
        self.assertEqual(Item.objects.get(id=response.data['id']).list, self.my_list)

    def test_update_and_delete(self):
        self.assertEqual(self.client.patch(self.item_url, {'text': '두유 사기'}).status_code, 200)
        self.item.refresh_from_db()
        self.assertEqual(self.item.text, '두유 사기')

        self.assertEqual(self.client.delete(self.item_url).status_code, 204)
        self.assertFalse(Item.objects.filter(id=self.item.id).exists())

    def test_others_item_is_404(self):
        for method in ['get', 'put', 'patch', 'delete']:
            with self.subTest(method):
                response = getattr(self.client, method)(f'{URL}{self.other_item.id}/')
                self.assertEqual(response.status_code, 404)
        self.other_item.refresh_from_db()

    def test_cannot_create_in_or_move_to_others_list(self):
        body = {'list': self.other_list.id, 'text': '몰래 넣기'}

        for method, url in [('post', URL), ('patch', self.item_url), ('put', self.item_url)]:
            with self.subTest(method):
                response = getattr(self.client, method)(url, body)
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.data['list'][0].code, 'does_not_exist')
        self.assertEqual(self.other_list.item_set.count(), 1)


class ItemValidationTest(ApiTestCase):

    def setUp(self):
        super().setUp()
        self.item = Item.objects.create(list=self.my_list, text='우유 사기')

    def assertDuplicate(self, response):
        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json(), {'non_field_errors': ['이미 리스트에 있는 아이템입니다']}
        )

    def test_blank_text(self):
        for text in ['', '   ']:
            with self.subTest(text=text):
                response = self.client.post(URL, {'list': self.my_list.id, 'text': text})
                self.assertEqual(response.status_code, 400)
                self.assertEqual(response.data['text'][0].code, 'blank')

    def test_missing_fields(self):
        response = self.client.post(URL, {})

        self.assertEqual(response.status_code, 400)
        self.assertEqual({k: v[0].code for k, v in response.data.items()},
                         {'list': 'required', 'text': 'required'})

    def test_duplicate_on_create(self):
        self.assertDuplicate(
            self.client.post(URL, {'list': self.my_list.id, 'text': ' 우유 사기 '})
        )

    def test_same_text_in_another_list_is_allowed(self):
        second = self.edith.lists.create()
        response = self.client.post(URL, {'list': second.id, 'text': '우유 사기'})
        self.assertEqual(response.status_code, 201)

    def test_duplicate_on_patch_with_only_text(self):
        bread = Item.objects.create(list=self.my_list, text='빵 사기')
        self.assertDuplicate(self.client.patch(f'{URL}{bread.id}/', {'text': '우유 사기'}))

    def test_duplicate_on_move(self):
        moving = Item.objects.create(list=self.edith.lists.create(), text='우유 사기')
        self.assertDuplicate(self.client.patch(f'{URL}{moving.id}/', {'list': self.my_list.id}))

    def test_resending_same_text_is_not_a_duplicate(self):
        response = self.client.patch(f'{URL}{self.item.id}/', {'text': '우유 사기'})
        self.assertEqual(response.status_code, 200)

    def test_duplicate_saved_between_validation_and_save(self):
        # 검증을 건너뛰게 해서, 검증 직후 다른 요청이 먼저 저장한 상황을 만든다
        with patch.object(UniqueTogetherValidator, '__call__'):
            response = self.client.post(URL, {'list': self.my_list.id, 'text': '우유 사기'})
        self.assertDuplicate(response)
