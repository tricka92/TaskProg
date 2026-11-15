import re
import csv
from datetime import date
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator, ValidationError


# ==========================================
# МОДУЛЬ 1: ПРОСТАЯ ВАЛИДАЦИЯ НА УРОВНЕ МЕТОДА
# ==========================================

# Задание 1.1. Валидация параметров метода.
def register_user_simple(name: str, email: str, age: int):
    """Ручная валидация с выбросом исключений."""
    if not name or not name.strip():
        raise ValueError("Имя не может быть пустым")
    if "@" not in email:
        raise ValueError("Некорректный email (отсутствует @)")
    if not (18 <= age <= 120):
        raise ValueError("Возраст должен быть от 18 до 120 лет")
    return "Пользователь успешно зарегистрирован"


# Задание 1.2. Валидация сложного объекта.
class Order:
    def __init__(self, number: str, items: list, total: float, address: str):
        self.number = number
        self.items = items
        self.total = total
        self.address = address


def validate_order(order: Order):
    """Проверка заказа."""
    if not order.number:
        raise ValueError("Номер заказа не может быть пустым")
    if not order.items:
        raise ValueError("Список товаров не может быть пустым")
    if order.total <= 0:
        raise ValueError("Сумма заказа должна быть положительной")
    if not re.search(r'\d{6}', order.address):  # Простая проверка индекса (6 цифр)
        raise ValueError("Адрес должен содержать почтовый индекс (6 цифр)")
    return True


# Задание 1.3. Кастомная логика валидации.
def validate_booking(checkin_date: date, checkout_date: date, today: date):
    """Проверка дат бронирования."""
    if checkin_date < today:
        raise ValueError("Дата заезда не может быть в прошлом")
    if checkout_date <= checkin_date:
        raise ValueError("Дата выезда должна быть позже даты заезда")
    return True


# ==========================================
# МОДУЛЬ 2: ВАЛИДАЦИЯ С ИСПОЛЬЗОВАНИЕМ АННОТАЦИЙ (PYDANTIC)
# ==========================================

# Задание 2.1. Аннотирование модели данных.
# Задание 2.3. Создание собственной аннотации @StrongPassword (реализуем через кастомный валидатор)
class UserPydantic(BaseModel):
    name: str = Field(..., min_length=5, max_length=20, description="Имя")
    email: str = Field(..., description="Email")
    age: int = Field(..., ge=18, description="Возраст (>= 18)")
    password: str = Field(..., description="Пароль")

    @field_validator('email')
    @classmethod
    def validate_email(cls, v):
        if "@" not in v:
            raise ValueError('Email должен содержать @')
        return v

    @field_validator('password')
    @classmethod
    def validate_strong_password(cls, v):
        # Аналог @StrongPassword: наличие цифр и спецсимволов
        if not re.search(r'\d', v):
            raise ValueError('Пароль должен содержать хотя бы одну цифру')
        if not re.search(r'[!@#$%^&*(),.?":{}|<>]', v):
            raise ValueError('Пароль должен содержать спецсимвол')
        return v


# ==========================================
# МОДУЛЬ 3: ВАЛИДАЦИЯ ВХОДЯЩИХ ДАННЫХ
# ==========================================

# Задание 3.1. Валидация данных веб-формы (модель).
class ArticleRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=100)
    content: str = Field(..., min_length=1)
    category: str

    @field_validator('category')
    @classmethod
    def validate_category(cls, v):
        allowed = ['Наука', 'Спорт', 'Технологии']
        if v not in allowed:
            raise ValueError(f'Категория должна быть одной из: {allowed}')
        return v


# Задание 3.2. Валидация JSON-запроса API (Имитация обработчика).
class ProductRequest(BaseModel):
    name: str
    price: float = Field(..., gt=0)  # gt = greater than (больше нуля)
    category: str


def handle_api_product(json_data: dict):
    """Обработчик POST-запроса /api/products."""
    try:
        product = ProductRequest(**json_data)
        return f"Товар {product.name} успешно добавлен. Цена: {product.price}"
    except ValidationError as e:
        return f"Ошибка валидации JSON: {e.errors()}"


# Задание 3.3. Валидация данных при импорте из CSV.
def import_clients_from_csv(filepath: str, error_filepath: str):
    """Читает CSV, валидирует строки, плохие пишет в отдельный файл."""
    valid_rows = []
    error_rows = []

    # Представим, что у нас есть файл со столбцами: name, email, phone, age
    with open(filepath, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, start=2):  # start=2, т.к. 1-я строка заголовки
            errors = []
            # Проверка email
            if not re.match(r'[^@]+@[^@]+\.[^@]+', row.get('email', '')):
                errors.append("некорректный email")
            # Проверка телефона (упрощенно: только цифры, длина 10-15)
            if not re.match(r'^\+?\d{10,15}$', row.get('phone', '')):
                errors.append("некорректный телефон")
            # Проверка возраста
            try:
                age = int(row.get('age', 0))
                if not (18 <= age <= 120): raise ValueError
            except ValueError:
                errors.append("возраст должен быть числом 18-120")

            if errors:
                row['errors'] = "; ".join(errors)
                error_rows.append(row)
            else:
                valid_rows.append(row)

    # Записываем ошибки в файл
    if error_rows:
        with open(error_filepath, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=error_rows[0].keys())
            writer.writeheader()
            writer.writerows(error_rows)

    return valid_rows, len(error_rows)


# ==========================================
# МОДУЛЬ 4: КОМПЛЕКСНЫЕ И ПРИКЛАДНЫЕ СЦЕНАРИИ
# ==========================================

# Задание 4.1. Валидация с учётом состояния системы.
def validate_transfer(amount: float, balance: float, daily_limit: float):
    if amount <= 0:
        raise ValueError("Сумма перевода должна быть положительной")
    if amount > balance:
        raise ValueError("Недостаточно средств на счете")
    if amount > daily_limit:
        raise ValueError("Превышен дневной лимит")
    return True


# Задание 4.2. Валидация целостности данных.
def validate_order_stock(order_items: list, db_stock: dict):
    """
    order_items: [{'id': 1, 'qty': 2}]
    db_stock: {1: 10, 2: 5}
    """
    for item in order_items:
        prod_id = item['id']
        qty = item['qty']
        if prod_id not in db_stock:
            raise ValueError(f"Товар с ID {prod_id} не существует в базе")
        if db_stock[prod_id] < qty:
            raise ValueError(f"Товара с ID {prod_id} недостаточно на складе")
    return True


# Задание 4.3. Создание отчёта о валидации.
class Application:
    """Заявка с множеством полей."""

    def __init__(self, name, email, age, comment):
        self.name = name
        self.email = email
        self.age = age
        self.comment = comment


def validate_application(app: Application) -> dict:
    """Собирает ВСЕ ошибки, а не только первую."""
    report = {
        "errors": {},
        "warnings": {}
    }

    if not app.name:
        report["errors"]["name"] = "Имя обязательно"
    elif len(app.name) < 3:
        report["warnings"]["name"] = "Имя слишком короткое"

    if "@" not in app.email:
        report["errors"]["email"] = "Некорректный email"

    if app.age < 18:
        report["errors"]["age"] = "Возраст меньше 18 лет"

    if len(app.comment) > 500:
        report["warnings"]["comment"] = "Комментарий слишком длинный (лимит 500)"

    return report