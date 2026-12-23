import re

from django.core import mail
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

from functional_tests.base import FunctionalTest

EMAIL = 'edith@example.com'


class LoginTest(FunctionalTest):
    def log_in(self):
        self.browser.get(self.live_server_url)
        self.browser.find_element(By.NAME, 'email').send_keys(EMAIL, Keys.ENTER)
        self.wait_for_text('.messages', '메일을 확인해 주세요')

        message = mail.outbox[-1]
        self.assertEqual(message.to, [EMAIL])
        login_url = re.search(r'http://\S+', message.body).group()
        self.assertTrue(login_url.startswith(self.live_server_url))
        self.browser.get(login_url)
        self.wait_for_text('header', EMAIL)
        return login_url

    def test_login_link_logs_in_only_once(self):
        login_url = self.log_in()

        self.browser.find_element(By.ID, 'id_logout').click()
        self.wait_for(lambda: self.browser.find_element(By.NAME, 'email'))

        # 이미 사용한 링크로는 다시 로그인할 수 없다
        self.browser.get(login_url)
        self.wait_for_text('.messages', '이미 사용했거나 잘못된 로그인 링크입니다')
        self.assertNotIn(EMAIL, self.browser.find_element(By.TAG_NAME, 'header').text)

    def test_logged_in_users_lists_are_saved_as_my_lists(self):
        self.log_in()
        self.browser.get(self.live_server_url)
        self.submit_item('그물 만들기')
        self.wait_for_items('1: 그물 만들기')
        list_url = self.browser.current_url

        # 리스트는 첫 번째 아이템을 이름으로 '내 리스트'에 나타난다
        self.browser.find_element(By.LINK_TEXT, '내 리스트').click()
        self.wait_for(lambda: self.browser.find_element(By.LINK_TEXT, '그물 만들기')).click()
        self.wait_for(lambda: self.assertEqual(self.browser.current_url, list_url))

        # 로그인하지 않은 다른 사람은 이 URL을 알아도 볼 수 없다
        self.browser = self.open_browser()
        self.browser.get(list_url)
        self.assertNotIn('그물 만들기', self.browser.find_element(By.TAG_NAME, 'body').text)
