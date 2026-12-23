import os
import time

from django.test import LiveServerTestCase
from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys

MAX_WAIT = 10


class FunctionalTest(LiveServerTestCase):
    def setUp(self):
        self.browser = self.open_browser()

    def open_browser(self):
        """쿠키를 공유하지 않는 새 크롬 세션을 연다. HEADED=1이면 창을 띄운다"""
        options = webdriver.ChromeOptions()
        if not os.environ.get('HEADED'):
            options.add_argument('--headless=new')
        browser = webdriver.Chrome(options=options)
        self.addCleanup(browser.quit)
        return browser

    def wait_for(self, fn):
        """화면이 바뀌는 중에 나는 오류는 MAX_WAIT초까지 다시 시도한다"""
        start = time.monotonic()
        while True:
            try:
                return fn()
            except (AssertionError, WebDriverException):
                if time.monotonic() - start > MAX_WAIT:
                    raise
                time.sleep(0.1)

    def submit_item(self, text):
        self.browser.find_element(By.ID, 'id_new_item').send_keys(text, Keys.ENTER)

    def wait_for_items(self, *expected):
        self.wait_for(lambda: self.assertEqual(
            [row.text for row in self.browser.find_elements(By.CSS_SELECTOR, '#id_list_table tr')],
            list(expected),
        ))

    def wait_for_text(self, selector, text):
        self.wait_for(lambda: self.assertIn(
            text, self.browser.find_element(By.CSS_SELECTOR, selector).text
        ))
