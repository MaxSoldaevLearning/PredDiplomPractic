import unittest
import pandas as pd
import os
import sys

# путь к корню проекта, чтобы тесты видели папки data и models
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class TestNutritionSystem(unittest.TestCase):

    def test_dataset_exists(self):
    # проверка наличия файла датасета
        path = os.path.join(BASE_DIR, "data", "dataset.csv")
        self.assertTrue(os.path.exists(path), "Файл датасета не найден!")

    def test_bmi_calculation(self):
    # проверка расчета ИМТ
        height = 175.0
        weight = 70.0
        height_m = height / 100
        expected_bmi = round(weight / (height_m ** 2), 1)
        self.assertEqual(expected_bmi, 22.9, "Ошибка в расчете ИМТ")

    def test_calorie_calculation(self):
    # проверка расчета нормы калорий
        age, height, weight = 25, 175.0, 70.0
        bmr = (10 * weight) + (6.25 * height) - (5 * age) - 78
        calculated = round(bmr * 1.375)
        self.assertTrue(2000 < calculated < 2300, "Ошибка в расчете калорий")

    def test_invalid_weight(self):
    # тест на нереалистичный вес
        height = 150.0
        weight = 500.0
        is_unrealistic = weight > (height - 100) * 2.5
        self.assertTrue(is_unrealistic, "Система должна была отловить нереалистичный вес")

    def test_model_exists(self):
    # проверка наличия сохраненной модели

        path = os.path.join(BASE_DIR, "models", "model.pkl")
        self.assertTrue(os.path.exists(path), f"Файл модели не найден по пути: {path}")

if __name__ == '__main__':
    unittest.main()