from lists.models import Item

from .base import ApiTestCase

URL = '/api/items/'


class ItemListingTest(ApiTestCase):

    def add(self, *texts, to=None):
        return [Item.objects.create(list=to or self.my_list, text=t).id for t in texts]

    def test_pages_have_no_gap_or_overlap(self):
        ids = self.add(*(f'할 일 {n}' for n in range(25)))

        first = self.client.get(URL)
        second = self.client.get(first.data['next'])

        self.assertEqual(first.data['count'], 25)
        self.assertEqual(len(first.data['results']), 20)
        self.assertEqual(self.ids(first) + self.ids(second), ids)
        self.assertIsNone(second.data['next'])

    def test_lists_are_paged_newest_first(self):
        ids = [self.my_list.id] + [self.edith.lists.create().id for _ in range(20)]

        first = self.client.get('/api/lists/')
        second = self.client.get('/api/lists/', {'page': 2})

        self.assertEqual(self.ids(first) + self.ids(second), ids[::-1])

    def test_page_out_of_range_is_404(self):
        self.assertEqual(self.client.get(URL, {'page': 99}).status_code, 404)

    def test_filter_by_list(self):
        self.add('첫 리스트')
        wanted = self.add('둘째 리스트', to=self.edith.lists.create())
        second = Item.objects.get(id=wanted[0]).list_id

        self.assertEqual(self.ids(self.client.get(URL, {'list': second})), wanted)

    def test_filter_does_not_reveal_that_others_list_exists(self):
        others = self.client.get(URL, {'list': self.other_list.id})
        missing = self.client.get(URL, {'list': 99999})

        self.assertEqual(others.status_code, 400)
        self.assertEqual((others.status_code, others.data), (missing.status_code, missing.data))

    def test_search_text(self):
        milk, _ = self.add('우유 사기', '빵 굽기')
        self.add('우유 사기', to=self.other_list)

        self.assertEqual(self.ids(self.client.get(URL, {'search': '우유'})), [milk])

    def test_ordering(self):
        b, a = self.add('b', 'a')

        self.assertEqual(self.ids(self.client.get(URL, {'ordering': 'text'})), [a, b])
        self.assertEqual(self.ids(self.client.get(URL, {'ordering': '-id'})), [a, b])

    def test_same_text_is_ordered_by_id(self):
        # my_list가 먼저 만들어졌지만 아이템은 나중 리스트에 먼저 넣는다
        ids = self.add('같은 일', to=self.edith.lists.create()) + self.add('같은 일')

        self.assertEqual(self.ids(self.client.get(URL, {'ordering': 'text'})), ids)

    def test_field_outside_allowlist_is_ignored(self):
        ids = self.add('b', 'a')

        self.assertEqual(self.ids(self.client.get(URL, {'ordering': '-list__owner'})), ids)

    def test_query_count_does_not_grow_with_items(self):
        self.add(*(str(n) for n in range(20)))

        # 전체 개수, 아이템
        with self.assertNumQueries(2):
            self.client.get(URL)
