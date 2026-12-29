import os
import requests
import json
import logging

from dotenv import load_dotenv
from urllib.parse import quote
from tqdm import tqdm

# Загрузка переменных окружения
load_dotenv()

TOKEN = os.getenv("YANDEX_TOKEN")
FOLDER_NAME = "PYAPI-166"

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# Функция создания папки на Яндекс.Диске
def create_folder():
    request_headers = {
        "Authorization": f"OAuth {TOKEN}"
    }

    params = {
        "path": FOLDER_NAME
    }

    folder_response = requests.put(
    "https://cloud-api.yandex.net/v1/disk/resources",
        headers=request_headers,
        params=params
    )

    if folder_response.status_code == 201:
        print("Папка успешно создана!")
        logging.info("Папка успешно создана на Яндекс.Диске")

    elif folder_response.status_code == 409:
        print("Папка уже существует!")
        logging.info("Папка уже существует на Яндекс.Диске")

    else:
        print("Ошибка создания папки:", response.status_code)
        logging.error(
            "Ошибка создания папки. Код ответа: %s",
            folder_response.status_code
        )
        print("Подробности ошибки:", folder_response.text)

# Функция получения фотографии кошки с текстом
def get_cat_image(text):
    encoded_text = quote(text)

    url = f"https://cataas.com/cat/says/{encoded_text}"

    image_response = requests.get(
        url,
        timeout=60
    )

    image_response.raise_for_status()

    print("Фотография кошки успешно получена!")

    logging.info("Фотография кошки успешно получена")

    return image_response.content

    print("Ошибка получения фотографии:", response.status_code)
    return None

# Функция получения ссылки для загрузки на Яндекс.Диск
def get_upload_link(file_name):
    request_headers = {
        "Authorization": f"OAuth {TOKEN}"
    }
    path = f"{FOLDER_NAME}/{file_name}.jpg"

    params = {
        "path": path,
        "overwrite": "true"
    }

    upload_response = requests.get(
    "https://cloud-api.yandex.net/v1/disk/resources/upload",
        headers=request_headers,
        params=params
    )

    if upload_response.status_code == 200:
        print("Ссылка для загрузки получена!")
        return upload_response.json()["href"]

    print("Ошибка получения ссылки:", upload_response.status_code)
    return None

# Функция загрузки фотографии на Яндекс.Диск
def upload_image(upload_link, photo_data):
    upload_response = requests.put(
        upload_link,
        data=photo_data,
        timeout=60
    )
    if upload_response.status_code in (201, 202):
        with tqdm(
            total=len(image_data),
            desc="Загрузка фотографии",
            unit="B",
            unit_scale=True
        ) as progress:
            progress.update(len(photo_data))

        print("Фотография успешно загружена на Яндекс.Диск!")
        logging.info("Фотография успешно загружена на яндекс.Диск")
        return True

    print("Ошибка загрузки фотографии:", upload_response.status_code)
    print("Подробности ошибки:", upload_response.text)
    return False

# Функция сохранения информации о загруженных фотографии в JSON
def save_image_info(file_name, image_size):
    file_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "backup_info.json"
    )

    data = []

    if os.path.exists(file_path):
        with open(file_path, "r", encoding="utf-8") as file:
            try:
                data = json.load(file)
            except json.JSONDecodeError:
                data=[]

        if isinstance(data, dict):
            data = [data]

    data.append({
        "file_name": file_name,
        "size": image_size
    })

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

    print("Информация о фотографии сохранена в JSON!")
    logging.info("Информация о фотографии сохранена в JSON!")

#Основная часть программы
if not TOKEN:
    print("Токен не найден!")
else:
    headers = {
        "Authorization": f"OAuth {TOKEN}"
    }

    response = requests.get(
    "https://cloud-api.yandex.net/v1/disk",
        headers=headers
    )

    if response.status_code == 200:
        print("Подключение к Яндекс.Диску успешно!")

        create_folder()

        image_text = input("Введите текст для картинки: ")

        image_data = get_cat_image(image_text)

        if image_data:
            print(f"Размер фотографии: {len(image_data)} байт")

            upload_url = get_upload_link(image_text)

            if upload_url:
                upload_success = upload_image(upload_url, image_data)

                if upload_success:
                    save_image_info(
                        image_text,
                        len(image_data)
                    )
    else:
        print("Ошибка подключения:", response.status_code)
