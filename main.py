#«Разработка экспертной системы оценки суточного рациона питания с использованием алгоритмов машинного обучения»
#Студент: Солдаев М.Д. 70203712

import streamlit as st
import pandas as pd
import joblib
import os

st.set_page_config(page_title="Экспертная система питания", page_icon="🥗")
st.title("🥗 Экспертная система оценки рациона")


@st.cache_resource
def load_model():
    model_path = "models/model.pkl"
    if os.path.exists(model_path):
        return joblib.load(model_path)
    return None


@st.cache_data
def load_food_db():
    path = "data/food_products.csv"
    if os.path.exists(path):
        return pd.read_csv(path)
    return None


model = load_model()
food_db = load_food_db()

if model is None:
    st.error("Модель не найдена! Запустите src/train_model.py")
else:
    with st.form("user_data"):
        st.subheader("Ваши показатели и питание")

        col1, col2 = st.columns(2)
        with col1:
            # Шаг 1 год
            age = st.number_input("Возраст (лет)", min_value=14, max_value=100, value=25, step=1)
            # Шаг 1 см
            height = st.number_input("Рост (см)", min_value=120.0, max_value=230.0, value=175.0, step=1.0)
            # Шаг 1 кг
            weight = st.number_input("Вес (кг)", min_value=35.0, max_value=250.0, value=70.0, step=1.0)

        with col2:
            # Шаг 100 ккал
            cal_consumed = st.number_input("Потреблено калорий сегодня (ккал)", min_value=800, max_value=10000,
                                           value=2000, step=100)
            # Шаг 5 г
            protein = st.number_input("Белки (г)", min_value=0, max_value=500, value=100, step=5)
            fat = st.number_input("Жиры (г)", min_value=0, max_value=400, value=70, step=5)
            carbs = st.number_input("Углеводы (г)", min_value=0, max_value=1000, value=250, step=5)
            # Шаг 0.25 л
            water = st.number_input("Вода (л)", min_value=0.0, max_value=15.0, value=2.0, step=0.25)

        submitted = st.form_submit_button("Оценить рацион")

    if submitted:
        # Логические проверки
        if weight > (height - 100) * 2.5 or weight < (height - 100) * 0.4:
            st.warning("⚠️ Внимание: введенные рост и вес выглядят нереалистично.")
            st.stop()

        height_m = height / 100
        bmi = round(weight / (height_m ** 2), 1)

        bmr = (10 * weight) + (6.25 * height) - (5 * age) - 78
        calculated_cal_req = round(bmr * 1.375)

        protein_req = round((calculated_cal_req * 0.30) / 4)
        fat_req = round((calculated_cal_req * 0.30) / 9)
        carbs_req = round((calculated_cal_req * 0.40) / 4)

        # Расчет нормы воды
        water_req = round(weight * 0.03, 2)

        st.info(f"📊 **Ваши расчетные показатели:**\n"
                f"- Индекс массы тела (ИМТ): **{bmi}**\n"
                f"- Ваша норма калорий: **{calculated_cal_req} ккал**\n"
                f"- Примерные нормы: Белки ~{protein_req}г, Жиры ~{fat_req}г, Углеводы ~{carbs_req}г\n"
                f"- Норма воды: **~{water_req} л**")

        input_data = pd.DataFrame({
            'Age': [age], 'Height_cm': [height], 'Weight_kg': [weight], 'BMI': [bmi],
            'Daily_Calorie_Consumed': [cal_consumed], 'Daily_Calorie_Requirement': [calculated_cal_req],
            'Protein_Intake_g': [protein], 'Fat_Intake_g': [fat],
            'Carbohydrate_Intake_g': [carbs], 'Water_Intake_Liters': [water]
        })

        try:
            input_data = input_data[model.feature_names_in_]
            prediction = model.predict(input_data)[0]

            translation = {'Healthy': 'Здоровый рацион', 'Obese': 'Ожирение',
                           'Overweight': 'Предожирение', 'Underweight': 'Недостаточный вес'}
            rus_prediction = translation.get(prediction, prediction)

            diff_cal = cal_consumed - calculated_cal_req

            if rus_prediction == 'Здоровый рацион' and diff_cal > 500:
                st.error(f"### Результат оценки: **Перебор калорий!**")
            elif rus_prediction == 'Здоровый рацион' and diff_cal < -500:
                st.warning(f"### Результат оценки: **Сильный недобор!**")
            else:
                st.success(f"### Результат оценки: **{rus_prediction}**")

            st.write("---")
            st.subheader("💡 Рекомендации экспертной системы:")

            recommendations = []

            # белки
            if protein < protein_req * 0.8:
                recommendations.append("🔴 **Нехватка белков.** Добавьте в рацион:")
                if food_db is not None:
                    proteins = food_db[food_db['category'].isin(['Мясо', 'Рыба', 'Яйца', 'Молочные'])].head(3)
                    for _, row in proteins.iterrows():
                        recommendations.append(f"  - {row['product_name']} ({row['protein']}г белка на 100г)")
            elif protein > protein_req * 1.5:
                recommendations.append("🟡 **Избыток белков.** Рекомендуется снизить потребление мяса и яиц.")

            # жиры
            if fat < fat_req * 0.8:
                recommendations.append("🔴 **Нехватка жиров.** Добавьте в рацион:")
                if food_db is not None:
                    fats = food_db[food_db['category'].isin(['Масла', 'Орехи', 'Рыба'])].head(3)
                    for _, row in fats.iterrows():
                        recommendations.append(f"  - {row['product_name']} ({row['fat']}г жиров на 100г)")
            elif fat > fat_req * 1.5:
                recommendations.append("🟡 **Избыток жиров.** Сократите потребление масел и орехов.")

            # углеводы
            if carbs < carbs_req * 0.8:
                recommendations.append("🔴 **Нехватка углеводов.** Добавьте в рацион:")
                if food_db is not None:
                    carbs_prods = food_db[food_db['category'].isin(['Крупы', 'Фрукты', 'Хлеб'])].head(3)
                    for _, row in carbs_prods.iterrows():
                        recommendations.append(f"  - {row['product_name']} ({row['carbs']}г углеводов на 100г)")
            elif carbs > carbs_req * 1.5:
                recommendations.append("🟡 **Избыток углеводов.** Сократите потребление сладкого и хлеба.")

            # вода
            if water < water_req * 0.7:
                recommendations.append(
                    f"💧 **Нехватка воды!** Вы выпили {water} л, а ваша норма — {water_req} л. Выпейте еще стакан воды.")
            elif water > water_req * 2.5:
                recommendations.append(
                    f"🚨 **Слишком много воды!** Выпито {water} л. Это может создать избыточную нагрузку на почки. Сократите потребление жидкости.")

            # ккал
            if diff_cal > 500:
                recommendations.append("🚨 Вы серьезно превысили суточную калорийность. Добавьте кардио-тренировку.")
            elif diff_cal < -500:
                recommendations.append("🚨 Вы сильно недоедаете. Добавьте больше круп и здоровых жиров.")

            if not recommendations:
                recommendations.append("✅ Ваш рацион сбалансирован. Продолжайте в том же духе!")
                recommendations.append("💧 Поддерживайте уровень воды не менее 1.5-2 литров в день.")

            for rec in recommendations:
                st.write(rec)

        except Exception as e:
            st.error(f"Ошибка при работе модели: {e}")