from datetime import datetime, timezone
from sqlalchemy import DateTime, func, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base
from app.constants import (
    DEFAULT_TITLE, DEFAULT_DESCRIPTION, DEFAULT_CATEGORY,
    DEFAULT_CATEGORY_ID, DEFAULT_STATUS, DEFAULT_DEADLINE, Status
)


class Task(Base):
    __tablename__ = "task"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(default=DEFAULT_TITLE)
    description: Mapped[str | None] = mapped_column(default=DEFAULT_DESCRIPTION)
    category_id: Mapped[int | None] = mapped_column(ForeignKey("category.id", ondelete="SET NULL"), default=DEFAULT_CATEGORY_ID)
    category: Mapped["Category | None"] = relationship(back_populates="tasks", passive_deletes=True)
    status: Mapped[Status] = mapped_column(SQLEnum(Status), default=DEFAULT_STATUS)
    deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), default=DEFAULT_DEADLINE)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Category(Base):
    __tablename__ = "category"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(default=DEFAULT_CATEGORY)
    tasks: Mapped[list["Task"]] = relationship(back_populates="category")
