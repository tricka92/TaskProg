import unittest
import sys
import os
import re

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from Labs.Lab26_Validation import register_user_simple, validate_order, Order
from Labs.Lab23 import calculate_statistics


# Валидация названия проекта
def validate_project_name(name):
    if not name or len(name) < 2:
        return False
    if not re.match(r'^[A-Za-zА-Яа-я0-9\s\-]+$', name):
        return False
    return True


# Валидация данных задачи
def validate_task_data(title, hours):
    errors = {}
    if not title or not title.strip():
        errors["title"] = "Название задачи не может быть пустым"
    if hours is None or hours < 0:
        errors["hours"] = "Количество часов не может быть отрицательным"
    return errors


# Задание 1: Валидация пользователя
class TestUserValidation(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        pass

    @classmethod
    def tearDownClass(cls):
        pass

    def setUp(self):
        self.valid_name = "Екатерина"
        self.valid_email = "test@mail.ru"
        self.valid_age = 25

    def tearDown(self):
        pass

    def test_valid_user(self):
        result = register_user_simple(self.valid_name, self.valid_email, self.valid_age)
        self.assertEqual(result, "Пользователь успешно зарегистрирован")

    def test_empty_name(self):
        with self.assertRaises(ValueError) as context:
            register_user_simple("", self.valid_email, self.valid_age)
        self.assertEqual(str(context.exception), "Имя не может быть пустым")

    def test_invalid_email(self):
        with self.assertRaises(ValueError) as context:
            register_user_simple(self.valid_name, "mail.ru", self.valid_age)
        self.assertEqual(str(context.exception), "Некорректный email (отсутствует @)")

    def test_age_too_young(self):
        with self.assertRaises(ValueError):
            register_user_simple(self.valid_name, self.valid_email, 15)

    def test_age_too_old(self):
        with self.assertRaises(ValueError):
            register_user_simple(self.valid_name, self.valid_email, 150)


# Задание 2: Тестирование заказа
class TestOrderValidation(unittest.TestCase):

    def setUp(self):
        self.valid_order = Order("ORD-123", ["Товар 1", "Товар 2"], 500.0, "г. Москва, индекс 123456")

    def test_valid_order(self):
        self.assertTrue(validate_order(self.valid_order))

    def test_empty_order_number(self):
        self.valid_order.number = ""
        with self.assertRaises(ValueError) as context:
            validate_order(self.valid_order)
        self.assertEqual(str(context.exception), "Номер заказа не может быть пустым")

    def test_negative_total(self):
        self.valid_order.total = -100.0
        with self.assertRaises(ValueError):
            validate_order(self.valid_order)


# Задание 3: Статистика
class TestStatistics(unittest.TestCase):

    def test_average_calculation(self):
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
        stats = calculate_statistics([])
        self.assertEqual(stats, {})


# Задание 4: Валидация проекта
class TestProjectValidation(unittest.TestCase):

    def test_valid_project_name(self):
        self.assertTrue(validate_project_name("КПО 2026"))
        self.assertTrue(validate_project_name("My-Super-Project"))

    def test_invalid_project_name(self):
        self.assertFalse(validate_project_name("Проект@#$"))
        self.assertFalse(validate_project_name("A"))
        self.assertFalse(validate_project_name(""))

    def test_validate_task_data(self):
        errors = validate_task_data("", -5)
        self.assertIn("title", errors)
        self.assertIn("hours", errors)


if __name__ == '__main__':
    unittest.main(verbosity=2)