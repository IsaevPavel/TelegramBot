# Официальная документация по TG Ботам
# https://core.telegram.org/bots/api

# --- ШПАРГАЛКА по сокращениям с словами True/None ---
# x != None  -  x is not None:
# x == None  -  x is None:
# x != True  -  not x:
# x == True  -  x:

# --- Теория ---
# TG бот - Это способ общения с программой на платформе Telegram.
# TG бот - Это чат с программой (в виде текстовой передачи и приема данных)
# Способ общения = ВХОДНЫЕ ДАННЫЕ -> ОБРАБОТКА ПРОГРАММОЙ -> ВЫХОДНЫЕ ДАННЫЕ
# В Telegram можно зайти через: (Мобильное приложение, Приложение для ПК, Веб-версию)
# Веб версия: https://web.telegram.org/k/
# Пример TG бота -> @BotFather (Бот для создания других ботов)
# Токен - это уникальный символьный идентификатор программы

# --- То из чего состоит TG Бот ---
# 1 часть. Регистрация бота в @BotFather (сам бот).
# 2 часть. Программа на Python прикрепленная к боту через токен.

# --- То какими способами можно написать код для TG Бота ---
# 1 способ. Руками самостоятельно, используя библиотеку "request".
# 2 способ. Руками самостоятельно, используя Webhook.
# 3 способ. Более простой метод, при помощи библиотеки "telebot".

# --- Инструкция как создать телеграмм бота ---
# 1. Найти аккаунт "BotFather"
# 2. Ввести /start -> /newbot
# 3. Вводим (Название бота) Любое "MyTestBot"
# 4. Вводим (Username бота) Уникальное "my_test_3811_bot"
# 5. Записать Token (в config.py) Токен это доступ к нашему боту
# 6. /mybots -> Выбрать своего бота -> Настройки вашего бота
# 7. Написание программного кода для вашего бота.

# --- Добавление команд в БОТ ---
# "Привет" - Пример Вводимого ТЕКСТА
# "/hello" - Пример Вводимой КОМАНДЫ
# Регистрация команды в боте (для быстрого доступа):
# /mybots -> Выбор бота -> Edit Bot -> Edit Commands -> Ввод заготовки -> Success
# Пример заготовки:
#    time - Показать время
#    date - Показать дату

import requests  # Для запросов и ответов на сервер
from my_token import token  # Для идентификации конкретного БОТА с программой ниже
from time import sleep  # Для паузы

# Адрес по которому идет ВСЕ взаимодействие с нашим ботом на программном уровне
URL = "https://api.telegram.org/bot" + token + "/"

old_update_id = None
offset = None


# Отправить сообщение с текстом "text" в чат c номером "chat_id"
def send_message(chat_id, text, method="POST"):
    if method == "GET":
        url = URL + "sendMessage?chat_id={}&text={}".format(chat_id, text)  # Дополняем URL методом для отправки сбщ
        requests.get(url)  # Посылаем запрос на "url"
    if method == "POST":
        url = URL + "sendMessage"  # Дополняем URL методом для отправки сбщ
        data = {"chat_id": chat_id, "text": text}  # Необходимые данные
        requests.post(url, data=data)  # Посылаем запрос на "url" и передаем "data"


# Получить последнее сообщение и вернуть его
def get_message(request_offset, method="GET"):
    # Получить ОБНОВЛЕНИЕ (всего JSON из БОТА)
    def get_update():
        if method == "GET":
            url = URL + "getUpdates"  # Дополняем URL методом для получения сообщения
            response = requests.get(url)  # Посылаем запрос на "url"
            return response.json()  # Все данные
        if method == "POST":
            url = URL + "getUpdates"  # Дополняем URL методом для получения сообщения
            response = requests.post(url, data={})  # Посылаем запрос на "url"
            return response.json()  # Все данные

    def get_update_offsets():
        params = {"timeout": 30}
        if request_offset is not None:
            params['offset'] = request_offset
        if method == "GET":
            url = URL + "getUpdates"
            response = requests.get(url, params=params).json()
            return response["result"]
            # Получил все обновление

    data = get_update_offsets()
    for update in data:
        message = update.get("message")  # безопасный способ
        if not message: continue

        update_id = update["update_id"]
        request_offset = update_id + 1

        chat_id = message["chat"]["id"]
        user_text = message.get("text", "")
        print(user_text)
        return {"text": user_text, "chat_id": chat_id, "offset": request_offset}
    return None

    # data = get_update_offsets()
    #
    # global old_update_id
    # new_update_id = data["result"][-1]["update_id"]
    #
    # if old_update_id != new_update_id:
    #
    #     # Перезаписываем Старый ID сбщ, новым ID сбщ (которое [только пришло] + [нужно ответить])
    #     old_update_id = new_update_id
    #
    #     # Берем самое нужное (Для простых ответов)
    #     chat_id = data["result"][-1]["message"]["chat"]["id"]  # ID чата из которого пришло сообщение
    #     text = data["result"][-1]["message"]["text"]
    #     # ХОРОШИЙ Возвращаем только те данные которые нам нужны
    #     return {"text": text, "chat_id": chat_id, "update_id": new_update_id}
    # else:
    #     # ПЛОХОЙ Возвращаем ничего
    #     return None


send_message(chat_id=6217189173, text="Программа работы бота была запущена!")

# ГЛАВНЫЙ ЦИКЛ БОТА
while True:
    try:
        message = get_message(offset, method="GET")  # Получаем последнее сообщение (Обновление из бота)
        if message is not None:  # Если СООБЩЕНИЕ ЕСТЬ (и нам нужно на него ответить)
            # ЛОГИКА РАБОТЫ БОТА
            if message["text"] == "привет":
                send_message(chat_id=message["chat_id"], text="И тебе привет!")
            if message["text"] == "пока":
                send_message(chat_id=message["chat_id"], text="И тебе пока!")
        else:  # Если СООБЩЕНИЯ НЕТ (или мы уже дали на него ответ)
            pass
        if offset:
            offset = message["offset"]
    except IndexError:
        print("Сообщений нет! (Отправьте что-то новое в бот)")
    sleep(1)
