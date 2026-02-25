import requests
from my_token import new_token
from selenium_for_chatgpt import MySelenium
import emoji, json

bot = MySelenium()
bot.create_browser()
bot_url = f"https://api.telegram.org/bot{new_token}/"
offset = None

# загрузка при старте
try:
    with open("users.json", "r") as read_file:
        new_users = set(json.load(read_file))
except FileNotFoundError:
    new_users = set()


def get_updates(request_offset):
    params = {"timeout": 30}
    if request_offset is not None:
        params['offset'] = request_offset

    response = requests.get(bot_url + "getUpdates", params=params)
    data = response.json()

    return data["result"]


def process_updates(updates, current_offset):
    user_text_clean = ""
    should_reply = False

    for update in updates:
        message = update.get("message")  # безопасный способ
        if not message: continue

        update_id = update["update_id"]
        current_offset = update_id + 1

        chat_id = message["chat"]["id"]
        user_text = message.get("text", "")

        if is_new_user(chat_id):
            answer = "Привет! Добро пожаловать в чат с ии на базе ChatGPT4, задай мне вопрос😎"
            requests.post(bot_url + "sendMessage", data={
                "chat_id": chat_id,
                "text": answer
            })

        if user_text != "/start":
            bot_username = "my_test_isaev_pavelalex_bot"
            chat_type = message["chat"]["type"]

            if chat_type == "private":
                should_reply = True
                user_text_clean = emoji.replace_emoji(user_text, replace="")
                send_message(chat_id, user_text_clean, should_reply)
            elif chat_type in ["group", "supergroup"]:
                if message.get("entities"):
                    for entity in message["entities"]:
                        if entity["type"] == "mention":
                            # если в тексте реально есть username нашего бота
                            if f"@{bot_username}" in user_text:
                                should_reply = True
                                # безопасно убираем упоминание (без offset!)
                                user_text = user_text.replace(f"@{bot_username}", "", 1).strip()
                                # удаляем emoji, чтобы Selenium не падал
                                user_text_clean = emoji.replace_emoji(user_text, replace="")
                                break
                    send_message(chat_id, user_text_clean, should_reply)
        else:
            pass
            # answer = "Привет! Добро пожаловать в чат с ии на базе ChatGPT4, задай мне вопрос?"
            # requests.post(bot_url + "sendMessage", data={
            #     "chat_id": chat_id,
            #     "text": answer
            # })
    return current_offset


def send_message(chat_id, user_text_clean, should_reply=False):
    if should_reply:
        if not user_text_clean:
            user_text_clean = "Привет! Хочешь что то спросить?"  # стандартный текст, если пользователь написал только @бот
        answer = bot.send_text(user_text_clean)
        # print(user_text_clean)
        requests.post(bot_url + "sendMessage", data={
            "chat_id": chat_id,
            "text": answer
        })


def is_new_user(chat_id):
    if chat_id not in new_users:
        new_users.add(chat_id)
        with open("users.json", "w") as save_file:
            json.dump(list(new_users), save_file)  # сохраняем в JSON
        return True
    return False


while True:
    messages = get_updates(offset)
    offset = process_updates(messages, offset)
