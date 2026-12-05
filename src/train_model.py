import pandas as pd
import os
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report

# ==========================================
# Обучение модели
# Обучающийся: Солдаев М.Д.70203712
# Тема ВКР: Разработка экспертной системы оценки суточного рациона питания с использованием алгоритмов машинного обучения
# ==========================================

def train():
    dataset_path = "../data/dataset.csv"
    model_path = "../models/model.pkl"

    print("1. Загрузка данных...")
    if not os.path.exists(dataset_path):
        print(f"Ошибка: Файл {dataset_path} не найден.")
        return

    df = pd.read_csv(dataset_path)

    # Выводим заголовки колонок для проверки чтения данных
    print(f"Данные загружены. Колонки: {df.columns.tolist()}")
    print(f"Размер датасета: {df.shape[0]} строк, {df.shape[1]} колонок.")

    target_col = 'Health_Status'

    # Берем только числовые колонки для обучения (кроме целевой)
    X = df.drop(columns=[target_col])
    X = X.select_dtypes(include=['float64', 'int64'])  # Оставляем только числа
    y = df[target_col]

    # Делим данные по классике: 80% обучение, 20% тест
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    print("2. Обучение модели RandomForest...")
    # Используем Random Forest - простая и надежная модель для такого датасета
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)

    # оценка
    predictions = model.predict(X_test)
    accuracy = accuracy_score(y_test, predictions)
    print(f"3. Модель обучена! Точность (Accuracy): {accuracy * 100:.2f}%")

    #  отчет по метрикам
    print("\nОтчет по классификации:")
    print(classification_report(y_test, predictions))

    # сохранение обученной модели
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    joblib.dump(model, model_path)
    print(f"4. Модель сохранена в {model_path}")


if __name__ == "__main__":
    train()