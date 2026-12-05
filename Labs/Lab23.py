import csv
import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

def load_test_results(filepath="lab23_data.csv"):
    if not os.path.exists(filepath):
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

def calculate_statistics(data):
    if not data:
        return {}
    scores = [item['score'] for item in data]
    return {
        "total_students": len(data),
        "average": round(sum(scores) / len(scores), 2),
        "max_score": max(scores),
        "min_score": min(scores)
    }

def print_report_to_console(data, stats):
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

def generate_pdf_report(data, stats, filename="lab23_report.pdf"):
    font_path = "C:\\Windows\\Fonts\\arial.ttf"
    if not os.path.exists(font_path):
        font_path = "C:\\Windows\\Fonts\\times.ttf"

    pdfmetrics.registerFont(TTFont('Arial', font_path))

    doc = SimpleDocTemplate(filename, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    styles['Title'].fontName = 'Arial'
    styles['Normal'].fontName = 'Arial'

    title = Paragraph("Отчет по результатам тестирования", styles['Title'])
    elements.append(title)
    elements.append(Spacer(1, 20))

    table_data = [['Студент', 'Баллы']]
    for item in data:
        table_data.append([item['name'], str(item['score'])])

    t = Table(table_data, colWidths=[200, 100])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, -1), 'Arial'),
        ('FONTNAME', (0, 0), (-1, 0), 'Arial'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    elements.append(t)
    elements.append(Spacer(1, 20))

    stats_text = f"""
    <font name="Arial"><b>Всего студентов:</b> {stats['total_students']}<br/></font>
    <font name="Arial"><b>Средний балл:</b> {stats['average']}<br/></font>
    <font name="Arial"><b>Максимальный балл:</b> {stats['max_score']}<br/></font>
    <font name="Arial"><b>Минимальный балл:</b> {stats['min_score']}</font>
    """
    elements.append(Paragraph(stats_text, styles['Normal']))

    doc.build(elements)
    return filename