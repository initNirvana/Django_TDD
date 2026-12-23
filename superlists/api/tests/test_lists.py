from lists.models import Item, List

from .base import ApiTestCase


class ListApiTest(ApiTestCase):

    def test_shows_only_my_lists(self):
        List.objects.create()  # 웹에서 로그인 없이 만든 리스트

        response = self.client.get('/api/lists/')

        self.assertEqual(self.ids(response), [self.my_list.id])

    def test_retrieve(self):
        Item.objects.create(list=self.my_list, text='우유 사기')

        response = self.client.get(f'/api/lists/{self.my_list.id}/')

        self.assertEqual(response.data, {
            'id': self.my_list.id,
            'owner': 'edith@example.com',
            'name': '우유 사기',
        })

    def test_owner_is_request_user_whatever_the_body_says(self):
        response = self.client.post('/api/lists/', {'owner': self.francis.pk})

        self.assertEqual(response.status_code, 201)
        self.assertEqual(List.objects.get(id=response.data['id']).owner, self.edith)

    def test_delete(self):
        response = self.client.delete(f'/api/lists/{self.my_list.id}/')

        self.assertEqual(response.status_code, 204)
        self.assertFalse(List.objects.filter(id=self.my_list.id).exists())

    def test_others_and_anonymous_lists_are_404(self):
        for hidden in [self.other_list, List.objects.create()]:
            for method in ['get', 'delete']:
                with self.subTest(method=method, owner=hidden.owner):
                    response = getattr(self.client, method)(f'/api/lists/{hidden.id}/')
                    self.assertEqual(response.status_code, 404)
                    self.assertTrue(List.objects.filter(id=hidden.id).exists())

    def test_list_cannot_be_updated(self):
        response = self.client.put(f'/api/lists/{self.my_list.id}/', {})
        self.assertEqual(response.status_code, 405)

    def test_query_count_does_not_grow_with_lists(self):
        for _ in range(10):
            Item.objects.create(list=List.objects.create(owner=self.edith), text='x')

        # 전체 개수, 리스트, 아이템
        with self.assertNumQueries(3):
            self.client.get('/api/lists/')
