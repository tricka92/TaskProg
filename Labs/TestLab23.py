from Lab23 import load_test_results, calculate_statistics, print_report_to_console, save_report_to_txt, \
    generate_pdf_report


def run_tests():
    print("=" * 60)
    print("ДЕМОНСТРАЦИЯ ЛАБОРАТОРНОЙ РАБОТЫ №23 (ВЫВОД НА ПЕЧАТЬ)")
    print("=" * 60)

    print("\n[Этап 1] Загрузка данных из файла...")
    data = load_test_results()
    print(f"Загружено записей: {len(data)}")

    print("\n[Этап 2] Анализ и вычисления...")
    stats = calculate_statistics(data)

    print("\n[Этап 3] Подготовка к выводу (Консоль и TXT)...")
    print_report_to_console(data, stats)
    txt_file = save_report_to_txt(data, stats)
    print(f"Текстовый отчет сохранен в файл: {txt_file}")

    print("\n[Этап 4] Экспорт в PDF...")
    pdf_file = generate_pdf_report(data, stats)
    print(f"PDF-отчет сохранен в файл: {pdf_file}")

    print("\n" + "=" * 60)
    print("ВСЕ ЭТАПЫ ВЫПОЛНЕНЫ. ОТКРОЙТЕ lab23_report.pdf И lab23_report.txt")
    print("=" * 60)


if __name__ == "__main__":
    run_tests()