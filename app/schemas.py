from string import ascii_uppercase, digits
from datetime import datetime, timedelta, timezone
from pydantic import BaseModel, Field, field_validator, field_serializer

from app.utils.datetime_utils import util_parse_deadline
from app.constants import (
    DEFAULT_TITLE, DEFAULT_DESCRIPTION, DEFAULT_CATEGORY, DEFAULT_CATEGORY_ID,
    DEFAULT_STATUS, DEFAULT_DEADLINE, statuses, SUPPORTED_DATETIME_FORMATS
)


class CategoryRequest(BaseModel):
    title: str = Field(default=DEFAULT_CATEGORY, max_length=100, description="Название категории")

    @field_validator("title")
    def not_lowercase_title(cls, v: str) -> str:
        russian_letters = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
        special_symbols = " _-()#*"
        allowed_symbols = ascii_uppercase + russian_letters + digits + special_symbols

        has_letter = False  # Есть ли хоть одна буква

        for char in v:
            # Допустимые символы
            if char not in allowed_symbols:
                raise ValueError("Title must consist of uppercase letters, digits, or the symbols '_()#<>*'.")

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
    title: str = Field(default=DEFAULT_TITLE, max_length=100, description="Название задачи")
    description: str | None = Field(default=DEFAULT_DESCRIPTION, max_length=250, description="Описание задачи")
    category_id: int | None = Field(default=DEFAULT_CATEGORY_ID, description="ID категории")
    status: str = Field(default=DEFAULT_STATUS, max_length=100, description="Статус задачи")
    deadline: datetime | None = Field(default=DEFAULT_DEADLINE, description="Дедлайн задачи. Строго в формате: 'ДЕНЬ.МЕСЯЦ.ГОД ЧАСЫ:МИНУТЫ'")

    @field_validator("title")
    def title_not_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("Task title cannot be empty.")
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
        min_timedelta_for_deadline = datetime.now(timezone.utc) + timedelta(hours=1)  # 1 час
        if v and v < min_timedelta_for_deadline:
            raise ValueError("Deadline cannot be less than one hour.")
        return v

    # @field_validator("deadline", mode="before")
    # def parse_deadline(cls, v: datetime | None) -> datetime | None:
    #     if v is None:
    #         return None
    #     if isinstance(v, datetime):
    #         if v.tzinfo is None:  # naive
    #             return v.replace(tzinfo=timezone.utc)  # Наклеить ярлык UTC (время не меняется)
    #         else:  # aware
    #             return v.astimezone(timezone.utc)  # Перевести в UTC (время меняется)
    #     else:
    #         deadline_formats = SUPPORTED_DATETIME_FORMATS
    #         for dt_format in deadline_formats:
    #             try:
    #                 if dt_format[-1] == "z":
    #                     return datetime.strptime(v, dt_format).astimezone(timezone.utc)
    #                 else:
    #                     return datetime.strptime(v, dt_format).replace(tzinfo=timezone.utc)
    #             except ValueError:
    #                 continue
    #     return v

    @field_validator("deadline", mode="before")
    def parse_deadline(cls, v: datetime | None) -> datetime | None:
        return util_parse_deadline(v)


class TaskUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=100, description="Название задачи")
    description: str | None = Field(default=None, max_length=250, description="Описание задачи")
    category_id: int | None = Field(default=None, description="ID категории")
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

        min_timedelta_for_deadline = datetime.now(timezone.utc) + timedelta(hours=1)  # 1 час
        if v and v < min_timedelta_for_deadline:
            raise ValueError("Deadline cannot be less than one hour.")
        return v

    @field_validator("deadline", mode="before")
    def parse_deadline(cls, v: datetime | None) -> datetime | None:
        return util_parse_deadline(v)


class TaskResponse(BaseModel):
    model_config = {"from_attributes": True}

    id: int
    title: str
    description: str | None
    category: CategoryResponse | None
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
