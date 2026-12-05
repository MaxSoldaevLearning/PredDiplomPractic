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


model = load_model()

if model is None:
    st.error("Модель не найдена! Запустите src/train_model.py")
else:
    with st.form("user_data"):
        st.subheader("Ваши показатели и питание")

        col1, col2 = st.columns(2)
        with col1:
            age = st.number_input("Возраст (лет)", min_value=14, max_value=100, value=25)
            height = st.number_input("Рост (см)", min_value=120.0, max_value=230.0, value=175.0)
            weight = st.number_input("Вес (кг)", min_value=35.0, max_value=250.0, value=70.0)

        with col2:
            cal_consumed = st.number_input("Потреблено калорий сегодня (ккал)", min_value=800, max_value=6000,
                                           value=2000)
            protein = st.number_input("Белки (г)", min_value=0, max_value=400, value=100)
            fat = st.number_input("Жиры (г)", min_value=0, max_value=300, value=70)
            carbs = st.number_input("Углеводы (г)", min_value=0, max_value=800, value=250)
            water = st.number_input("Вода (л)", min_value=0.0, max_value=15.0, value=2.0)

        submitted = st.form_submit_button("Оценить рацион")

    if submitted:
        # немного проверок на совсем уж превышение
        if weight > (height - 100) * 2.5 or weight < (height - 100) * 0.4:
            st.warning("⚠️ Внимание: введенные рост и вес выглядят нереалистично. Пожалуйста, проверьте данные.")
            st.stop()

        if cal_consumed == 0:
            st.warning("⚠️ Вы не указали потребление калорий. Модель не может дать оценку.")
            st.stop()

        # расчет имт (индекса массы тела)
        height_m = height / 100
        bmi = round(weight / (height_m ** 2), 1)

        # расчет нормы калорий в достаточно грубом усредненном виде
        bmr = (10 * weight) + (6.25 * height) - (5 * age) - 78
        # берем коэф относительно легкой активности за среднее значение
        calculated_cal_req = round(bmr * 1.375)

        # промежуточные расчеты
        st.info(f"📊 **Ваши расчетные показатели:**\n"
                f"- Индекс массы тела (ИМТ): **{bmi}**\n"
                f"- Ваша норма калорий: **{calculated_cal_req} ккал**")

        # DataFrame для модели
        input_data = pd.DataFrame({
            'Age': [age],
            'Height_cm': [height],
            'Weight_kg': [weight],
            'BMI': [bmi],
            'Daily_Calorie_Consumed': [cal_consumed],
            'Daily_Calorie_Requirement': [calculated_cal_req],  # расчетная норма
            'Protein_Intake_g': [protein],
            'Fat_Intake_g': [fat],
            'Carbohydrate_Intake_g': [carbs],
            'Water_Intake_Liters': [water]
        })

        try:
            input_data = input_data[model.feature_names_in_]
            prediction = model.predict(input_data)[0]

            translation = {
                'Healthy': 'Здоровый рацион (Норма)',
                'Obese': 'Ожирение (Избыточный вес)',
                'Overweight': 'Избыточный вес (Предожирение)',
                'Underweight': 'Недостаточный вес',
                'Normal': 'Здоровый рацион (Норма)'
            }

            rus_prediction = translation.get(prediction, prediction)

            st.success(f"### Результат оценки: **{rus_prediction}**")

            st.write("---")
            st.subheader("💡 Рекомендации экспертной системы:")

            # логика рекомендаций с учетом разницы калорий
            diff = cal_consumed - calculated_cal_req

            if prediction in ['Obese', 'Overweight']:
                st.write("- Рекомендуется снизить суточную калорийность на 15-20%.")
                st.write("- Увеличьте потребление белка и клетчатки.")
                st.write("- Обратите внимание на физическую активность.")
                if diff > 200:
                    st.write(f"- Вы превысили норму на {diff} ккал. Постарайтесь убрать перекусы.")
            elif prediction == 'Underweight':
                st.write("- Рекомендуется увеличить калорийность рациона.")
                st.write("- Добавьте больше полезных жиров и сложных углеводов.")
                if diff < -200:
                    st.write(f"- Вы недоедаете {abs(diff)} ккал. Добавьте питательный перекус.")
            else:
                st.write("- Ваш рацион сбалансирован. Продолжайте в том же духе!")
                st.write("- Поддерживайте уровень воды не менее 1.5-2 литров в день.")

        except Exception as e:
            st.error(f"Ошибка при работе модели: {e}")