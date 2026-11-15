import csv
import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


# ==========================================
# ЭТАП 1: ВВОД И ОБРАБОТКА ДАННЫХ
# ==========================================
def load_test_results(filepath="lab23_data.csv"):
    """Загружает данные из файла (создаем тестовый файл, если его нет)."""
    if not os.path.exists(filepath):
        # Используем utf-8-sig для корректного отображения кириллицы в Excel
        # Используем delimiter=';' так как русский Excel ждет именно его
        with open(filepath, 'w', encoding='utf-8-sig', newline='') as f:
            writer = csv.writer(f, delimiter=';')
            writer.writerow(["Студент", "Баллы"])
            writer.writerow(["Иванов", 85])
            writer.writerow(["Петров", 92])
            writer.writerow(["Сидоров", 67])
            writer.writerow(["Кузнецова", 95])
            writer.writerow(["Смирнов", 78])

    data = []
    with open(filepath, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f, delimiter=';')
        for row in reader:
            data.append({"name": row["Студент"], "score": int(row["Баллы"])})
    return data


# ==========================================
# ЭТАП 2: АНАЛИЗ И ВЫЧИСЛЕНИЯ
# ==========================================
def calculate_statistics(data):
    """Считает среднее, максимум и минимум."""
    if not data:
        return {}

    scores = [item['score'] for item in data]
    return {
        "total_students": len(data),
        "average": round(sum(scores) / len(scores), 2),
        "max_score": max(scores),
        "min_score": min(scores)
    }


# ==========================================
# ЭТАП 3: ПОДГОТОВКА К ВЫВОДУ (Текстовая таблица)
# ==========================================
def print_report_to_console(data, stats):
    """Красивый вывод в консоль."""
    print("\n" + "=" * 40)
    print(" ОТЧЕТ ПО РЕЗУЛЬТАТАМ ТЕСТИРОВАНИЯ")
    print("=" * 40)
    print(f"{'Студент':<15} | {'Баллы':<10}")
    print("-" * 40)
    for item in data:
        print(f"{item['name']:<15} | {item['score']:<10}")
    print("-" * 40)
    print(f"Всего студентов: {stats['total_students']}")
    print(f"Средний балл:    {stats['average']}")
    print(f"Максимальный:    {stats['max_score']}")
    print(f"Минимальный:     {stats['min_score']}")
    print("=" * 40 + "\n")


def save_report_to_txt(data, stats, filename="lab23_report.txt"):
    """Сохранение отчета в текстовый файл."""
    with open(filename, 'w', encoding='utf-8') as f:
        f.write("ОТЧЕТ ПО РЕЗУЛЬТАТАМ ТЕСТИРОВАНИЯ\n")
        f.write("=" * 40 + "\n")
        f.write(f"{'Студент':<15} | {'Баллы':<10}\n")
        f.write("-" * 40 + "\n")
        for item in data:
            f.write(f"{item['name']:<15} | {item['score']:<10}\n")
        f.write("-" * 40 + "\n")
        f.write(f"Средний балл: {stats['average']}\n")
        f.write(f"Максимальный: {stats['max_score']}\n")
    return filename


# ==========================================
# ЭТАП 4: ЭКСПОРТ (Генерация PDF)
# ==========================================
def generate_pdf_report(data, stats, filename="lab23_report.pdf"):
    """Создает красивый PDF-документ с таблицей (с поддержкой кириллицы)."""

    # Подключаем шрифт Arial из Windows для поддержки русских букв
    font_path = "C:\\Windows\\Fonts\\arial.ttf"
    if not os.path.exists(font_path):
        font_path = "C:\\Windows\\Fonts\\times.ttf"  # Запасной вариант

    pdfmetrics.registerFont(TTFont('Arial', font_path))

    doc = SimpleDocTemplate(filename, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    # Устанавливаем русский шрифт для заголовка и текста
    styles['Title'].fontName = 'Arial'
    styles['Normal'].fontName = 'Arial'

    # Заголовок
    title = Paragraph("Отчет по результатам тестирования", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 20))

    # Данные для таблицы (заголовки + строки)
    table_data = [['Студент', 'Баллы']]
    for item in data:
        table_data.append([item['name'], str(item['score'])])

    # Создание таблицы
    t = Table(table_data, colWidths=[200, 100])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, -1), 'Arial'),  # Применяем Arial ко всей таблице
        ('FONTNAME', (0, 0), (-1, 0), 'Arial'),
        # Шапка (жирный не сработает без отдельного файла шрифта, оставим просто Arial)
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    elements.append(t)
    elements.append(Spacer(1, 20))

    # Статистика (оборачиваем в тег font, чтобы гарантировать применение шрифта)
    stats_text = f"""
    <font name="Arial"><b>Всего студентов:</b> {stats['total_students']}<br/></font>
    <font name="Arial"><b>Средний балл:</b> {stats['average']}<br/></font>
    <font name="Arial"><b>Максимальный балл:</b> {stats['max_score']}<br/></font>
    <font name="Arial"><b>Минимальный балл:</b> {stats['min_score']}</font>
    """
    elements.append(Paragraph(stats_text, styles['Normal']))

    # Сохранение
    doc.build(elements)
    return filename