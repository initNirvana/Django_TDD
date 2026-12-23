from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from lists.models import List

User = get_user_model()


class ApiTestCase(APITestCase):
    """edith로 로그인한 클라이언트. 다른 사용자의 데이터는 francis가 가진다"""

    def setUp(self):
        self.edith = User.objects.create(email='edith@example.com')
        self.francis = User.objects.create(email='francis@example.com')
        self.my_list = List.objects.create(owner=self.edith)
        self.other_list = List.objects.create(owner=self.francis)
        self.client.force_authenticate(self.edith)

    def ids(self, response):
        return [row['id'] for row in response.data['results']]
