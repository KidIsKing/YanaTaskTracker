from string import ascii_uppercase, digits
from datetime import datetime, timedelta
from pydantic import BaseModel, Field, field_validator, field_serializer

from app.constants import (
    DEFAULT_TITLE, DEFAULT_DESCRIPTION, DEFAULT_CATEGORY,
    DEFAULT_STATUS, DEFAULT_DEADLINE, categories, statuses
)


class TaskRequest(BaseModel):
    title: str = Field(default=DEFAULT_TITLE, max_length=100, description="Название задачи")
    description: str | None = Field(default=DEFAULT_DESCRIPTION, max_length=250, description="Описание задачи")
    category: str = Field(default=DEFAULT_CATEGORY, max_length=100, description="Категория задачи")
    status: str = Field(default=DEFAULT_STATUS, max_length=100, description="Статус задачи")
    deadline: datetime | None = Field(default=DEFAULT_DEADLINE, description="Дедлайн задачи. Строго в формате: 'ДЕНЬ.МЕСЯЦ.ГОД ЧАСЫ:МИНУТЫ'")

    @field_validator("title")
    def title_not_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Task title cannot be empty.")
        return v

    @field_validator("category")
    def not_custom_category(cls, v: str) -> str:
        if v not in categories.all_categoties:
            raise ValueError(
                "Task's category cannot be custom. "
                f"Try: '{categories.all_categoties}' or create a new category."
            )
        return v

    @field_validator("status")
    def not_custom_status(cls, v: str) -> str:
        if v not in statuses.all_statuses:
            raise ValueError(
                "Task's status cannot be custom. "
                f"Try: '{statuses.all_statuses}'."
            )
        return v

    @field_validator("deadline")
    def actual_deadline(cls, v: datetime) -> datetime:
        min_timedelta_for_deadline = datetime.now() + timedelta(hours=1)  # 1 час
        if v and v < min_timedelta_for_deadline:
            raise ValueError("Deadline cannot be less than one hour.")
        return v

    @field_validator("deadline", mode="before")
    def parse_deadline(cls, v: datetime | None) -> datetime | None:
        if v is None:
            return None
        return datetime.strptime(v, "%d.%m.%Y %H:%M")


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=100, description="Название задачи")
    description: str | None = Field(default=None, max_length=250, description="Описание задачи")
    category: str | None = Field(default=None, max_length=100, description="Категория задачи")
    status: str | None = Field(default=None, max_length=100, description="Статус задачи")
    deadline: datetime | None = Field(default=None, description="Дедлайн задачи. Строго в формате: 'ДЕНЬ.МЕСЯЦ.ГОД ЧАСЫ:МИНУТЫ'")

    @field_validator("title")
    def title_not_empty(cls, v: str) -> str:
        if v is None:
            return None

        v = v.strip()
        if not v:
            raise ValueError("Task title cannot be empty.")
        return v

    @field_validator("category")
    def not_custom_category(cls, v: str) -> str:
        if v is None:
            return None

        if v not in categories.all_categoties:
            raise ValueError(
                "Task's category cannot be custom. "
                f"Try: '{categories.all_categoties}' or create a new category."
            )
        return v

    @field_validator("status")
    def not_custom_status(cls, v: str) -> str:
        if v is None:
            return None

        if v not in statuses.all_statuses:
            raise ValueError(
                "Task's status cannot be custom. "
                f"Try: '{statuses.all_statuses}'."
            )
        return v

    @field_validator("deadline")
    def actual_deadline(cls, v: datetime) -> datetime:
        if v is None:
            return None

        min_timedelta_for_deadline = datetime.now() + timedelta(hours=1)  # 1 час
        if v and v < min_timedelta_for_deadline:
            raise ValueError("Deadline cannot be less than one hour.")
        return v

    @field_validator("deadline", mode="before")
    def parse_deadline(cls, v: datetime | None) -> datetime | None:
        if v is None:
            return None
        return datetime.strptime(v, "%d.%m.%Y %H:%M")


class TaskResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    title: str
    description: str | None
    category: str
    status: str
    deadline: datetime | None
    created_at: datetime

    @field_serializer("deadline")
    def serialize_deadline(self, v: datetime | None) -> str | None:
        if isinstance(v, datetime):
            return v.strftime("%d.%m.%Y %H:%M")
        return v

    @field_serializer("created_at")
    def serialize_created_at(self, v: datetime) -> str:
        return v.strftime("%d.%m.%Y %H:%M:%S")


class CategoryRequest(BaseModel):
    title: str = Field(default=DEFAULT_CATEGORY, max_length=100, description="Название категории")

    @field_validator("title")
    def not_lowercase_title(cls, v: str) -> str:
        russian_letters = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
        special_symbols = " _-()#*"
        allowed_symbols = ascii_uppercase + russian_letters + digits + special_symbols

        not_letters = False  # В названии нет букв

        for char in v:
            # Допустимые символы
            if char not in allowed_symbols:
                raise ValueError("Title must consist of uppercase letters, digits, or the symbols '_()#<>*'.")

            if char in (ascii_uppercase + russian_letters):
                not_letters = False
            else:
                not_letters = True

        # Спец. символы вместе (последовательные)
        for i in range(len(v) - 1):
            if v[i] in special_symbols and v[i+1] in special_symbols:
                raise ValueError("Title must not have two or more consecutive special symbols.")

        # В названии нет букв
        if not_letters:
            raise ValueError("Title must be at least one letter long.")

        # Начинается со спец символов
        if v[0] in special_symbols:
            raise ValueError("Title cannot begin with '_()#<>*'.")

        return v


class CategoryResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    title: str
