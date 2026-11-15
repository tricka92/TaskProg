import unittest
import sys
import os

# Чтобы Python видел наши модули, добавляем корневую папку в пути поиска
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

# Импортируем функции, которые будем тестировать
from Labs.Lab26_Validation import register_user_simple, validate_order, Order
from Labs.Lab23 import calculate_statistics
from functional.valid import validate_project_name, validate_task_data


# ==========================================
# ТЕСТОВЫЙ КЛАСС 1: ВАЛИДАЦИЯ ПОЛЬЗОВАТЕЛЯ
# ==========================================
class TestUserValidation(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        print("\n  [setUpClass] Начало тестирования модуля валидации пользователей")

    @classmethod
    def tearDownClass(cls):
        print("\n  [tearDownClass] Завершение тестирования модуля валидации")

    def setUp(self):
        # Вызывается ПЕРЕД КАЖДЫМ тестом
        self.valid_name = "Екатерина"
        self.valid_email = "test@mail.ru"
        self.valid_age = 25

    def tearDown(self):
        # Вызывается ПОСЛЕ КАЖДОГО теста
        pass

    def test_valid_user(self):
        """Тест: Корректные данные не вызывают ошибок."""
        result = register_user_simple(self.valid_name, self.valid_email, self.valid_age)
        self.assertEqual(result, "Пользователь успешно зарегистрирован")

    def test_empty_name(self):
        """Тест: Исключительная ситуация (пустое имя)."""
        with self.assertRaises(ValueError) as context:
            register_user_simple("", self.valid_email, self.valid_age)
        self.assertEqual(str(context.exception), "Имя не может быть пустым")

    def test_invalid_email(self):
        """Тест: Исключительная ситуация (нет @ в email)."""
        with self.assertRaises(ValueError) as context:
            register_user_simple(self.valid_name, "mail.ru", self.valid_age)
        self.assertEqual(str(context.exception), "Некорректный email (отсутствует @)")

    def test_age_too_young(self):
        """Тест: Исключительная ситуация (возраст < 18)."""
        with self.assertRaises(ValueError):
            register_user_simple(self.valid_name, self.valid_email, 15)

    def test_age_too_old(self):
        """Тест: Исключительная ситуация (возраст > 120)."""
        with self.assertRaises(ValueError):
            register_user_simple(self.valid_name, self.valid_email, 150)


# ==========================================
# ТЕСТОВЫЙ КЛАСС 2: ТЕСТИРОВАНИЕ ЗАКАЗА
# ==========================================
class TestOrderValidation(unittest.TestCase):

    def setUp(self):
        self.valid_order = Order("ORD-123", ["Товар 1", "Товар 2"], 500.0, "г. Москва, индекс 123456")

    def test_valid_order(self):
        """Тест: Корректный заказ проходит валидацию."""
        self.assertTrue(validate_order(self.valid_order))

    def test_empty_order_number(self):
        """Тест: Исключительная ситуация (пустой номер заказа)."""
        self.valid_order.number = ""
        with self.assertRaises(ValueError) as context:
            validate_order(self.valid_order)
        self.assertEqual(str(context.exception), "Номер заказа не может быть пустым")

    def test_negative_total(self):
        """Тест: Исключительная ситуация (отрицательная сумма)."""
        self.valid_order.total = -100.0
        with self.assertRaises(ValueError):
            validate_order(self.valid_order)


# ==========================================
# ТЕСТОВЫЙ КЛАСС 3: СТАТИСТИКА
# ==========================================
class TestStatistics(unittest.TestCase):

    def test_average_calculation(self):
        """Тест: Проверка правильности расчета среднего балла."""
        data = [
            {"name": "Студент 1", "score": 80},
            {"name": "Студент 2", "score": 90},
            {"name": "Студент 3", "score": 100}
        ]
        stats = calculate_statistics(data)
        self.assertEqual(stats["average"], 90.0)
        self.assertEqual(stats["max_score"], 100)
        self.assertEqual(stats["min_score"], 80)

    def test_empty_data(self):
        """Тест: Исключительная ситуация (пустой список данных)."""
        stats = calculate_statistics([])
        self.assertEqual(stats, {})


# ==========================================
# ТЕСТОВЫЙ КЛАСС 4: ВАЛИДАЦИЯ ПРОЕКТА
# ==========================================
class TestProjectValidation(unittest.TestCase):

    def test_valid_project_name(self):
        """Тест: Корректное название проекта."""
        self.assertTrue(validate_project_name("КПО 2026"))
        self.assertTrue(validate_project_name("My-Super-Project"))  # Убрали подчеркивание

    def test_invalid_project_name(self):
        """Тест: Название с запрещенными символами или слишком короткое."""
        self.assertFalse(validate_project_name("Проект@#$"))  # Запрещенные символы
        self.assertFalse(validate_project_name("A"))  # 1 символ (минимум 2)
        self.assertFalse(validate_project_name(""))  # Пустая строка

    def test_validate_task_data(self):
        """Тест: Проверка валидации задачи (пустое имя, отрицательные часы)."""
        errors = validate_task_data("", -5)
        self.assertIn("title", errors)
        self.assertIn("hours", errors)


# ==========================================
# ЗАПУСК ТЕСТОВ
# ==========================================
if __name__ == '__main__':
    unittest.main(verbosity=2)