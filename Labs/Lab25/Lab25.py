import gettext
import os
from babel.numbers import format_currency, format_decimal
from babel.dates import format_date
from datetime import date


# Задание 1.1. Вынос строк в словарь (имитация ресурсного файла)
TRANSLATIONS = {
    'en': {
        'greeting': 'Hello!',
        'error': 'Error occurred',
        'menu_1': '1. Add task',
        'menu_2': '2. Exit'
    },
    'ru': {
        'greeting': 'Привет!',
        'error': 'Произошла ошибка',
        'menu_1': '1. Добавить задачу',
        'menu_2': '2. Выход'
    }
}


def get_text(locale, key):
    """Возвращает перевод по ключу для указанной локали."""
    return TRANSLATIONS.get(locale, TRANSLATIONS['en']).get(key, key)


def setup_gettext_locale(lang='en'):
    """Задание 2.1. Настройка gettext для загрузки переводов."""

    # Создаем словарь переводов для gettext
    translations = gettext.NullTranslations()

    # Имитируем загрузку .mo файла
    if lang == 'ru':
        ru_translations = {
            'welcome': 'Добро пожаловать в TaskProg!',
            'goodbye': 'До свидания!'
        }
        # Создаем объект перевода на основе словаря
        translations = gettext.GNUTranslations()
        translations._catalog = ru_translations
    else:
        en_translations = {
            'welcome': 'Welcome to TaskProg!',
            'goodbye': 'Goodbye!'
        }
        translations = gettext.GNUTranslations()
        translations._catalog = en_translations

    # Устанавливаем глобальную функцию _ для перевода
    translations.install()
    return translations.gettext


def get_greeting(lang='en'):
    """Возвращает приветствие на нужном языке."""
    _ = setup_gettext_locale(lang)
    return _('welcome')



def task_3_1_financial_report(locale_code):
    """Задание 3.1. Создание финансового отчета с форматированием."""
    amount = 1234567.89
    percent = 0.156
    transaction_date = date(2026, 11, 23)

    # Форматируем валюту (для США - USD, для Германии - EUR)
    if locale_code == 'en_US':
        currency = format_currency(amount, 'USD', locale='en_US')
    else:
        currency = format_currency(amount, 'EUR', locale='de_DE')

    # Форматируем проценты (число с десятичной дробью)
    formatted_percent = format_decimal(percent * 100, locale=locale_code) + '%'

    # Форматируем дату
    formatted_date = format_date(transaction_date, locale=locale_code)

    return {
        'currency': currency,
        'percent': formatted_percent,
        'date': formatted_date
    }



def task_project_converter(value, locale_code):

    if locale_code == 'de_DE':
        value = value.replace(',', '.')

    miles = float(value)
    km = miles * 1.60934

    # Возвращаем результат, отформатированный по правилам локали
    return format_decimal(km, locale=locale_code) + " км"