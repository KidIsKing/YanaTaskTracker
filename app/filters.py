from typing import Annotated
from datetime import datetime
from pydantic import Field, field_validator, BeforeValidator
from fastapi_filter import FilterDepends, with_prefix
from fastapi_filter.contrib.sqlalchemy import Filter

from app.utils import datetime_utils
from app.constants import Status
from app.models import Category, Task


# Настраиваем порядок валидаторов, чтобы собственный парсинг сработал раньше pydantic решения для дат
DeadlineFilterField = Annotated[datetime | None, BeforeValidator(datetime_utils.util_parse_deadline)]


class CategoryFilter(Filter):
    title__ilike: str | None = Field(
        default=None,
        description="Название категории, поиск по подстроке."
    )

    class Constants(Filter.Constants):
        model = Category


class TaskFilter(Filter):
    # По подстроке
    title__ilike: str | None = Field(
        default=None,
        description="Название задачи, поиск по подстроке."
    )
    description__ilike: str | None = Field(
        default=None,
        description="Описание задачи, поиск по подстроке."
    )
    category: CategoryFilter = FilterDepends(with_prefix("category", CategoryFilter))

    # Точное совпадение
    status: Status | None = Field(
        default=None,
        description="Статус, поиск по точному совпадению."
    )

    # Диапазон дат
    deadline__gte: DeadlineFilterField | None = Field(
        default=None,
        description="Дедлайн с какого момента показать, нестрогое сравнение."
    )
    deadline__lt: DeadlineFilterField | None = Field(
        default=None,
        description="Дедлайн до какого момента показать, строгое сравнение."
    )
    created_at__gte: DeadlineFilterField | None = Field(
        default=None,
        description="Время создания с какого момента показать, нестрогое сравнение."
    )
    created_at__lt: DeadlineFilterField | None = Field(
        default=None,
        description="Время создания до какого момента показать, строгое сравнение."
    )

    # Фильтрация по None значениям
    description__isnull: bool | None = None
    category_id__isnull: bool | None = None
    deadline__isnull: bool | None = None

    class Constants(Filter.Constants):
        model = Task

    @field_validator(
        "deadline__gte",
        "deadline__lt",
        "created_at__gte",
        "created_at__lt",
        mode="before"
    )
    @classmethod
    def parse_deadline(cls, v: datetime | None) -> datetime | None:
        return datetime_utils.util_parse_deadline(v)
