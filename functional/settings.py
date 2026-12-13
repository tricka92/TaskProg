"""Параметры планировщика, синхронизированные с конфигурацией приложения."""

from config import AppConfig

MAX_HOURS_PER_DAY = AppConfig.MAX_HOURS_PER_DAY
MAX_TASKS_PER_DAY = AppConfig.MAX_TASKS_PER_DAY
DEFAULT_TASK_HOURS = AppConfig.DEFAULT_TASK_HOURS
PLAN_HORIZON_DAYS = AppConfig.PLAN_HORIZON_DAYS
VISIBLE_DAYS = AppConfig.VISIBLE_DAYS