from selenium.webdriver.common.by import By

from functional_tests.base import FunctionalTest


class NewVisitorTest(FunctionalTest):
    def test_can_start_a_list(self):
        # 에디스가 홈페이지에 접속한다
        self.browser.get(self.live_server_url)
        self.assertIn('To-Do', self.browser.title)
        self.assertIn('To-Do', self.browser.find_element(By.TAG_NAME, 'h1').text)

        # 작업을 추가하면 목록 페이지에 번호와 함께 표시된다
        self.submit_item('공작깃털 사기')
        self.wait_for_items('1: 공작깃털 사기')

        # 추가로 입력한 작업은 같은 리스트에 쌓인다
        list_url = self.browser.current_url
        self.submit_item('공작깃털을 이용해서 그물 만들기')
        self.wait_for_items('1: 공작깃털 사기', '2: 공작깃털을 이용해서 그물 만들기')
        self.assertEqual(self.browser.current_url, list_url)

    def test_multiple_users_have_separate_urls(self):
        self.browser.get(self.live_server_url)
        self.submit_item('공작깃털 사기')
        self.wait_for_items('1: 공작깃털 사기')
        edith_list_url = self.browser.current_url
        self.assertRegex(edith_list_url, r'/lists/\d+/$')

        # 프란시스가 새로운 브라우저 세션으로 접속한다
        self.browser = self.open_browser()
        self.browser.get(self.live_server_url)
        self.assertNotIn('공작깃털 사기', self.browser.find_element(By.TAG_NAME, 'body').text)

        # 프란시스의 리스트는 전용 URL을 갖고 에디스의 아이템이 섞이지 않는다
        self.submit_item('우유 사기')
        self.wait_for_items('1: 우유 사기')
        self.assertRegex(self.browser.current_url, r'/lists/\d+/$')
        self.assertNotEqual(self.browser.current_url, edith_list_url)
