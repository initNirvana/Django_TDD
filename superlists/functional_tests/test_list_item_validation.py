from selenium.webdriver.common.by import By

from functional_tests.base import FunctionalTest


class ItemValidationTest(FunctionalTest):
    def test_cannot_add_empty_items(self):
        # 빈 입력은 브라우저가 요청을 보내기 전에 막는다
        self.browser.get(self.live_server_url)
        self.submit_item('')
        self.wait_for(lambda: self.browser.find_element(By.CSS_SELECTOR, '#id_new_item:invalid'))

        # 공백은 브라우저 검사를 통과하므로 서버가 오류를 보여준다
        self.submit_item('   ')
        self.wait_for_text('.errorlist', '빈 아이템은 추가할 수 없습니다')

        # 제대로 입력하면 리스트가 만들어진다
        self.browser.find_element(By.ID, 'id_new_item').clear()
        self.submit_item('우유 사기')
        self.wait_for_items('1: 우유 사기')

    def test_cannot_add_duplicate_items(self):
        self.browser.get(self.live_server_url)
        self.submit_item('콜라 사기')
        self.wait_for_items('1: 콜라 사기')

        self.submit_item('콜라 사기')
        self.wait_for_text('.errorlist', '이미 리스트에 있는 아이템입니다')
        self.wait_for_items('1: 콜라 사기')
