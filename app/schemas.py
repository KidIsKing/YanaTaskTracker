from typing import Generic, TypeVar
from string import ascii_uppercase, digits
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, field_serializer

from app.utils import str_utils
from app.utils import datetime_utils
from app.constants import (
    DEFAULT_TITLE, DEFAULT_DESCRIPTION, DEFAULT_CATEGORY, DEFAULT_CATEGORY_ID,
    DEFAULT_STATUS, DEFAULT_DEADLINE, Status
)


T = TypeVar("T")


class CategoryRequest(BaseModel):
    title: str = Field(default=DEFAULT_CATEGORY, max_length=100, description="Название категории")

    @field_validator("title")
    def correct_title(cls, v: str) -> str:
        russian_letters = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
        special_symbols = " _()#<>*'\""
        allowed_symbols = ascii_uppercase + russian_letters + digits + special_symbols
        has_letter = False  # Есть ли хоть одна буква

        for char in v:
            # Допустимые символы
            if char not in allowed_symbols:
                raise ValueError("Title must consist of uppercase letters, digits, or the symbols ' _()#<>*'\"'.")

            if char in (ascii_uppercase + russian_letters):
                has_letter = True

        # Спец. символы вместе (последовательные)
        for i in range(len(v) - 1):
            if v[i] in special_symbols and v[i+1] in special_symbols:
                raise ValueError("Title must not have two or more consecutive special symbols.")

        # В названии нет букв
        if not has_letter:
            raise ValueError("Title must be at least one letter long.")

        # Начинается со спец символов
        if v[0] in special_symbols:
            raise ValueError("Title cannot begin with '_()#<>*'.")

        return v


class CategoryResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    title: str


class TaskRequest(BaseModel):
    title: str = Field(
        default=DEFAULT_TITLE,
        min_length=2,
        max_length=100,
        description="Название задачи"
    )
    description: str | None = Field(
        default=DEFAULT_DESCRIPTION,
        min_length=2,
        max_length=250,
        description="Описание задачи"
    )
    category_id: int | None = Field(default=DEFAULT_CATEGORY_ID, description="ID категории")
    status: Status = Field(default=DEFAULT_STATUS, description="Статус задачи")
    deadline: datetime | None = Field(default=DEFAULT_DEADLINE, description="Дедлайн задачи")

    @field_validator("title", "description")
    def title_not_empty(cls, v: str | None) -> str | None:
        return str_utils.util_empty_title_or_description(v)

    @field_validator("title")
    def not_unknown_symbol_in_title_or_description(cls, v: str | None) -> str | None:
        return str_utils.util_unknown_symbol(v)

    @field_validator("title", "description")
    def not_only_special_symbols_title_or_description(cls, v: str | None) -> str | None:
        return str_utils.util_not_only_special_symbols(v)

    @field_validator("deadline")
    def actual_deadline(cls, v: datetime | None) -> datetime | None:
        return datetime_utils.util_actual_deadline(v)

    @field_validator("deadline", mode="before")
    def parse_deadline(cls, v: datetime | None) -> datetime | None:
        return datetime_utils.util_parse_deadline(v)


class TaskUpdate(BaseModel):
    title: str | None = Field(
        default=None,
        min_length=2,
        max_length=100,
        description="Название задачи"
    )
    description: str | None = Field(
        default=None,
        min_length=2,
        max_length=250,
        description="Описание задачи"
    )
    category_id: int | None = Field(default=None, description="ID категории")
    status: Status | None = Field(default=None, description="Статус задачи")
    deadline: datetime | None = Field(default=None, description="Дедлайн задачи")

    @field_validator("title", "description")
    def title_not_empty(cls, v: str | None) -> str | None:
        return str_utils.util_empty_title_or_description(v)

    @field_validator("title")
    def not_unknown_symbol_in_title_or_description(cls, v: str | None) -> str | None:
        return str_utils.util_unknown_symbol(v)

    @field_validator("title", "description")
    def not_only_special_symbols_title_or_description(cls, v: str | None) -> str | None:
        return str_utils.util_not_only_special_symbols(v)

    @field_validator("deadline")
    def actual_deadline(cls, v: datetime | None) -> datetime | None:
        return datetime_utils.util_actual_deadline(v)

    @field_validator("deadline", mode="before")
    def parse_deadline(cls, v: datetime | None) -> datetime | None:
        return datetime_utils.util_parse_deadline(v)


class TaskResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    title: str
    description: str | None
    category: CategoryResponse | None
    status: Status
    deadline: datetime | None
    created_at: datetime

    @field_serializer("deadline")
    def serialize_deadline(self, v: datetime | None) -> str | None:
        if isinstance(v, datetime):
            return v.strftime("%d.%m.%Y %H:%M%z")
        return v

    @field_serializer("created_at")
    def serialize_created_at(self, v: datetime) -> str:
        return v.strftime("%d.%m.%Y %H:%M:%S%z")


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T] = Field(description="Список элементов на текущей странице")
    total: int = Field(ge=0, description="Общее количество записей в базе")
    limit: int = Field(ge=1, description="Количество записей на странице")
    offset: int = Field(ge=0, description="Смещение от начала списка")
