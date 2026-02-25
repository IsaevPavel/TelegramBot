from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as ec
from selenium.common.exceptions import StaleElementReferenceException, NoSuchElementException
from time import sleep


class MySelenium:
    def __init__(self):
        self.browser = None

    def create_browser(self):
        options = Options()
        # options.add_argument("--headless")
        options.add_argument(r"user-data-dir=C:\selenium-profile")
        options.add_argument("--profile-directory=Default")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-gpu")
        options.add_argument("--window-size=1280,800")
        options.add_experimental_option("detach", True)

        self.browser = webdriver.Chrome(options=options)
        self.browser.get("https://chat.openai.com/")

    def send_text(self, user_text):
        # сколько сообщений было ДО отправки
        old_count = len(self.browser.find_elements(By.XPATH, "//div[@data-message-id]"))

        textarea = WebDriverWait(self.browser, 10).until(
            ec.element_to_be_clickable((By.XPATH, "//div[@id='prompt-textarea']/p"))
        )

        textarea.click()
        textarea.send_keys(user_text)
        textarea.send_keys(Keys.ENTER)

        # ждём пока появится +2 сообщения (твоё + ответ)
        def bot_answer_ready(driver):
            message = driver.find_elements(By.XPATH, "//div[@data-message-id]")

            if len(message) >= old_count + 2:
                return old_count + 1  # ← возвращаем ЧИСЛО (индекс)
            return False

        wait = WebDriverWait(self.browser, 30)
        bot_index = wait.until(bot_answer_ready)

        prev = ""
        cur = ""
        stable_counter = 0

        while True:
            msgs = self.browser.find_elements(By.XPATH, "//div[@data-message-id]")

            if len(msgs) <= bot_index:
                sleep(0.05)
                continue

            try:
                markdown = msgs[bot_index].find_element(By.XPATH, ".//div[contains(@class,'markdown')]")
                cur = markdown.text.strip()
            except (StaleElementReferenceException, NoSuchElementException):
                sleep(0.05)
                continue
            if cur == prev:
                stable_counter += 1
            else:
                stable_counter = 0
                prev = cur
            if stable_counter >= 3 and cur:
                break
            sleep(0.1)
        return cur

    # def close_browser(self):
    #     self.browser.quit()
# bot = MySelenium()
# bot.create_browser()
# bot.send_text("напиши одно предложение")
