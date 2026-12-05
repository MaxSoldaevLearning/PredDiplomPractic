import pandas as pd
import requests
import os

# Ссылка на  датасет с Kaggle (данные о питании)
# Для теста
DATASET_URL = "https://raw.githubusercontent.com/MaxSoldaevLearning/PredDiplomPractic/46e9a61290088b65c36d30fd1333050a14b0773c/data/dataset.csv"


def download_dataset(save_path="../data/dataset.csv"):
    """
    Функция для скачивания датасета по ссылке.
    Сохраняет датасет в папку data.
    """
    print("Скачивание датасета...")
    response = requests.get(DATASET_URL)

    if response.status_code == 200:
        # Проверяем, существует ли папка data, если нет - создается папка
        os.makedirs(os.path.dirname(save_path), exist_ok=True)

        with open(save_path, 'wb') as f:
            f.write(response.content)
        print(f"Датасет успешно сохранен в {save_path}")
    else:
        print(f"Ошибка при скачивании. Код ошибки: {response.status_code}")


if __name__ == "__main__":
    download_dataset()