from datetime import datetime, timedelta, timezone
from sqlalchemy import asc, desc, select, func
from sqlalchemy.orm import Session
from fastapi import FastAPI, status, HTTPException, Depends, Query
from fastapi_filter import FilterDepends

from app.config import settings
from app.database import Base, engine
from app.dependency import get_db
from app.schemas import TaskRequest, TaskUpdate, TaskResponse, PaginatedResponse, CategoryRequest, CategoryResponse
from app.enums import TaskSortField, SortOrder
from app.filters import TaskFilter
from app.models import Task, Category
from app.constants import categories


# Список сортируемых полей
SORT_COLUMNS = {
    TaskSortField.id: Task.id,
    TaskSortField.title: Task.title,
    TaskSortField.description: Task.description,
    TaskSortField.category_id: Task.category_id,
    TaskSortField.status: Task.status,
    TaskSortField.deadline: Task.deadline,
    TaskSortField.created_at: Task.created_at,
}


app = FastAPI(
    title=settings.title,
    debug=settings.debug,
    description=settings.description
)

Base.metadata.create_all(bind=engine)


@app.get("/api/v1/categories", response_model=list[CategoryResponse])
def get_all_categories(db: Session = Depends(get_db)) -> list[CategoryResponse]:
    return db.query(Category).all()


@app.post("/api/v1/categories", response_model=CategoryResponse)
def create_category(category: CategoryRequest, db: Session = Depends(get_db)) -> CategoryResponse:
    category_with_already_exists_title = db.query(Category).filter(Category.title == category.title).first()
    if category_with_already_exists_title:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"The category '{category.title}' already exists."
        )

    new_category = Category(title=category.title)
    db.add(new_category)
    db.commit()
    return new_category


@app.get("/api/v1/tasks", response_model=PaginatedResponse[TaskResponse])
def get_all_tasks(
    task_filter: TaskFilter = FilterDepends(TaskFilter),
    sort_by: str = Query(
        default="deadline",
        description="Поля через запятую: 'title, id'."
    ),
    order: str = Query(
        default="asc",
        description="Порядок через запятую: 'asc, desc'."
    ),
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db)
):
    if task_filter.category.title__ilike is not None:
        query = select(Task).outerjoin(Category, Task.category_id == Category.id)
    else:
        query = select(Task)
    query = task_filter.filter(query)

    # Парсим и нормализуем списки сортировок и их режимов
    try:
        sort_by = [TaskSortField(s.strip()) for s in sort_by.split(",") if s.strip()]
        order = [SortOrder(s.strip()) for s in order.split(",") if s.strip()]
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Unknown field or mode of sorting."
        )

    # Нормализуем поля для сортировки и формат сортировки для каждого
    if sort_by != [] and len(order) > len(sort_by):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Order cannot be longer than sorting fields."
        )
    if sort_by == []:
        order = []
    else:
        order += [SortOrder.asc] * (len(sort_by) - len(order))

    # Встроенная сортировка
    if TaskSortField.id not in sort_by:
        sort_by.append(TaskSortField.id)
        order.append(SortOrder.asc)

    expressions = [desc(SORT_COLUMNS[f]) if o == SortOrder.desc else asc(SORT_COLUMNS[f]) for f, o in zip(sort_by, order)]
    stmt = query.order_by(*expressions)

    total_query = select(func.count()).select_from(query.subquery())
    total = db.scalar(total_query)

    items_query = stmt.limit(limit).offset(offset)
    items = db.scalars(items_query).all()

    return {
        "items": items,
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@app.get("/api/v1/tasks/{task_id}", response_model=TaskResponse)
def get_task_by_id(
    task_id: int,
    db: Session = Depends(get_db)
) -> TaskResponse:
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task ID {task_id} not found."
        )
    return task


@app.post("/api/v1/tasks", response_model=TaskResponse)
def add_task(
    task_data: TaskRequest,
    db: Session = Depends(get_db),
) -> TaskResponse:
    task_with_already_exists_title = db.query(Task).filter(Task.title == task_data.title).first()
    if task_with_already_exists_title:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"The task '{task_data.title}' already exists."
        )

    if task_data.category_id is not None:
        category = db.query(Category).filter(Category.id == task_data.category_id).first()
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Category with ID {task_data.category_id} not found."
            )
        task_category_id = category.id
    else:
        task_category_id = None

    if task_data.deadline and task_data.category_id:
        now = datetime.now(timezone.utc)
        start_of_today = now.replace(hour=0, minute=0, second=0, microsecond=0)
        start_after_tomorrow = start_of_today + timedelta(days=2)

        if (
            category.title == categories.today and
            task_data.deadline >= start_after_tomorrow
        ):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="A Task in the 'TODAY' category cannot have a deadline later than tomorrow."
            )

    new_task = Task(
        title=task_data.title,
        description=task_data.description,
        category_id=task_category_id,
        status=task_data.status,
        deadline=task_data.deadline,
    )
    db.add(new_task)
    db.commit()

    return new_task


@app.patch("/api/v1/tasks/{task_id}", response_model=TaskResponse)
def update_task(
    task_id: int,
    new_task_data: TaskUpdate,
    db: Session = Depends(get_db),
) -> TaskResponse:
    if not new_task_data.model_fields_set:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Patch request must be not empty."
        )

    task_with_already_exists_title = db.query(Task).filter(Task.title == new_task_data.title).first()
    if task_with_already_exists_title:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"The task '{new_task_data.title}' already exists."
        )

    if new_task_data.category_id is not None:
        category = db.query(Category).filter(Category.id == new_task_data.category_id).first()
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Category with ID {new_task_data.category_id} not found."
            )
        new_task_data.category_id = category.id

    if new_task_data.deadline and new_task_data.category_id:
        now = datetime.now(timezone.utc)
        start_of_today = now.replace(hour=0, minute=0, second=0, microsecond=0)
        start_after_tomorrow = start_of_today + timedelta(days=2)

        if (
            category.title == categories.today and
            new_task_data.deadline >= start_after_tomorrow
        ):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="A Task in the 'TODAY' category cannot have a deadline later than tomorrow."
            )

    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task ID {task_id} not found."
        )

    update_data = new_task_data.model_dump(exclude_unset=True)
    # Обновляем атрибуты найденного объекта
    for key, value in update_data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)

    return task


@app.put("/api/v1/tasks/{task_id}", response_model=TaskResponse)
def replace_task(
    task_id: int,
    new_task_data: TaskRequest,
    db: Session = Depends(get_db)
) -> TaskResponse:
    task_with_already_exists_title = db.query(Task).filter(Task.title == new_task_data.title).first()
    if task_with_already_exists_title:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"The task '{new_task_data.title}' already exists."
        )

    if new_task_data.category_id is not None:
        category = db.query(Category).filter(Category.id == new_task_data.category_id).first()
        if not category:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Category with ID {new_task_data.category_id} not found."
            )
        new_task_data.category_id = category.id

    if new_task_data.deadline and new_task_data.category_id:
        now = datetime.now(timezone.utc)
        start_of_today = now.replace(hour=0, minute=0, second=0, microsecond=0)
        start_after_tomorrow = start_of_today + timedelta(days=2)

        if (
            category.title == categories.today and
            new_task_data.deadline >= start_after_tomorrow
        ):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
                detail="A Task in the 'TODAY' category cannot have a deadline later than tomorrow."
            )

    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task ID {task_id} not found."
        )

    update_data = new_task_data.model_dump()
    # Обновляем атрибуты найденного объекта
    for key, value in update_data.items():
        setattr(task, key, value)

    db.commit()
    db.refresh(task)

    return task


@app.delete("/api/v1/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.query(Task).filter(Task.id == task_id).first()

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Task ID {task_id} not found."
        )

    db.delete(task)
    db.commit()
