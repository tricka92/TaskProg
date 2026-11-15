from datetime import date
from Lab26_Validation import *

def run_tests():
    print("="*60)
    print("ДЕМОНСТРАЦИЯ ВАЛИДАЦИИ ДАННЫХ (ЛАБА 26)")
    print("="*60)

    print("\n--- МОДУЛЬ 1: ПРОСТАЯ ВАЛИДАЦИЯ ---")
    print("[Задание 1.1] Регистрация пользователя")
    try:
        register_user_simple("Иван", "ivanmail.ru", 25) # Ошибка в email
    except ValueError as e:
        print(f"  Перехвачена ошибка: {e}")

    print("\n[Задание 1.2] Валидация заказа")
    bad_order = Order("", [], -100, "Москва")
    try:
        validate_order(bad_order)
    except ValueError as e:
        print(f"  Перехвачена ошибка: {e}")

    print("\n[Задание 1.3] Валидация бронирования")
    try:
        validate_booking(date(2020, 1, 1), date(2020, 1, 5), date(2026, 11, 1))
    except ValueError as e:
        print(f"  Перехвачена ошибка: {e}")

    print("\n--- МОДУЛЬ 2: ВАЛИДАЦИЯ С АННОТАЦИЯМИ (PYDANTIC) ---")
    print("[Задание 2.2] Проверка объекта User с некорректными данными")
    try:
        UserPydantic(name="Ив", email="test", age=15, password="12345")
    except Exception as e:
        print(f"  Ошибки валидации:\n{e}")

    print("\n--- МОДУЛЬ 3: ВАЛИДАЦИЯ ВХОДЯЩИХ ДАННЫХ ---")
    print("[Задание 3.1] Валидация статьи")
    try:
        ArticleRequest(title="Новость", content="Текст", category="Еда")
    except Exception as e:
        print(f"  Ошибка: {e}")

    print("\n[Задание 3.2] Валидация JSON (API)")
    bad_json = {"name": "Товар", "price": -50, "category": "Техника"}
    print(f"  Результат: {handle_api_product(bad_json)}")

    print("\n[Задание 3.3] Импорт из CSV (создаем тестовый файл)")
    with open("clients_test.csv", "w", encoding="utf-8") as f:
        f.write("name,email,phone,age\n")
        f.write("Иван,ivan@mail.ru,+79123456789,25\n")
        f.write("Петр,petrmail.ru,8912,abc\n")
    valid, err_count = import_clients_from_csv("clients_test.csv", "clients_errors.csv")
    print(f"  Успешно импортировано: {len(valid)} строк")
    print(f"  Найдено ошибок: {err_count} (сохранены в clients_errors.csv)")

    print("\n--- МОДУЛЬ 4: КОМПЛЕКСНЫЕ СЦЕНАРИИ ---")
    print("[Задание 4.1] Перевод денег")
    try:
        validate_transfer(amount=5000, balance=3000, daily_limit=10000)
    except ValueError as e:
        print(f"  Ошибка: {e}")

    print("\n[Задание 4.2] Целостность данных (склад)")
    order_items = [{"id": 1, "qty": 2}, {"id": 2, "qty": 10}]
    db_stock = {1: 10, 2: 5}
    try:
        validate_order_stock(order_items, db_stock)
    except ValueError as e:
        print(f"  Ошибка: {e}")

    print("\n[Задание 4.3] Отчет о валидации (Заявка)")
    bad_app = Application(name="A", email="mail", age=16, comment="x"*600)
    report = validate_application(bad_app)
    print(f"  Отчет об ошибках: {report}")

if __name__ == "__main__":
    run_tests()