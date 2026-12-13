from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session
from fastapi import FastAPI, status, HTTPException, Depends

from app.config import settings
from app.database import Base, engine
from app.dependency import get_db
from app.schemas import TaskRequest, TaskUpdate, TaskResponse, CategoryRequest, CategoryResponse
from app.models import Task, Category
from app.constants import categories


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


@app.get("/api/v1/tasks", response_model=list[TaskResponse])
def get_all_tasks(db: Session = Depends(get_db)) -> list[TaskResponse]:
    return db.query(Task).order_by(Task.deadline).all()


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
