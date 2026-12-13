from datetime import datetime, timedelta, timezone
from fastapi import status

from app.models import Task, Category
from app.constants import (
    DEFAULT_TITLE, DEFAULT_DESCRIPTION, DEFAULT_CATEGORY,
    DEFAULT_STATUS, DEFAULT_DEADLINE, Status
)


def test_get_all_category(db_session, client):
    category1 = Category(title="VERY_IMPORTANT")
    category2 = Category(title="I_JUST_WANT")
    db_session.add(category1)
    db_session.add(category2)
    db_session.commit()
    db_session.refresh(category1)
    db_session.refresh(category2)

    response = client.get("/api/v1/categories")

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data[0]["id"] == 1
    assert data[1]["id"] == 2
    assert data[0]["title"] == "VERY_IMPORTANT"
    assert data[1]["title"] == "I_JUST_WANT"


def test_create_valid_category(client):
    response = client.post(
        "/api/v1/categories",
        json={
            "title": "TEST_CATEGORY"
        }
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["id"] == 1
    assert response.json()["title"] == "TEST_CATEGORY"


def test_create_category_with_not_letters(client):
    response = client.post(
        "/api/v1/categories",
        json={
            "title": "123 94)(*)"  # Нет букв
        }
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_create_category_begin_special_symbol(client):
    response = client.post(
        "/api/v1/categories",
        json={
            "title": " SRECIAL START"  # На первом месте спец. символ
        }
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_create_category_with_lowercase_latters(client):
    response = client.post(
        "/api/v1/categories",
        json={
            "title": "loWERcase LeTTERS"  # Есть прописные буквы
        }
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_create_category_with_two_or_more_consecutive_special_symbols(client):
    response = client.post(
        "/api/v1/categories",
        json={
            "title": "SPECIAL  TOGETHER"  # Последовательные 2 или более спец. символа
        }
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_get_all_tasks(db_session, client):
    category1 = Category(title="TEST_CATEGORY")
    db_session.add(category1)
    db_session.commit()
    db_session.refresh(category1)

    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    one_week_time = datetime.now(timezone.utc) + timedelta(weeks=1)
    task1 = Task(
        title="test task 1",
        description="test 1 some info",
        category_id=1,
        status="IN_PROCESS",
        deadline=one_week_time,
    )
    task2 = Task(
        title="test task 2",
        description="test 2 some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task1)
    db_session.add(task2)
    db_session.commit()
    db_session.refresh(task1)
    db_session.refresh(task2)

    response = client.get("/api/v1/tasks")

    assert response.status_code == status.HTTP_200_OK
    assert response.json()[0]["id"] == 2  # Ранний дедлайн соответствует объекту с ID 2
    assert response.json()[1]["id"] == 1
    assert response.json()[0]["title"] == "test task 2"
    assert response.json()[1]["title"] == "test task 1"


def test_get_task_by_valid_id(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.get(f"/api/v1/tasks/{task.id}")

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["title"] == "test task"
    assert datetime.strptime(data["deadline"], "%d.%m.%Y %H:%M") > datetime.strptime(data["created_at"], "%d.%m.%Y %H:%M:%S")


def test_get_task_by_not_found_id(client):
    not_found_id = 2

    response = client.get(f"/api/v1/tasks/{not_found_id}")  # Другой ID

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"] == f"Task ID {not_found_id} not found."


def test_add_valid_task(db_session, client):
    category = Category(title="TEST_CATEGORY")
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)

    tomorrow_time_str = datetime.strftime((datetime.now(timezone.utc) + timedelta(days=1)), "%d.%m.%Y %H:%M")

    response = client.post(
        "/api/v1/tasks",
        json={
            "title": "new test task",
            "description": "test some info",
            "category_id": 1,
            "status": "IN_PROCESS",
            "deadline": tomorrow_time_str,
        }
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["title"] == "new test task"
    assert datetime.strptime(data["deadline"], "%d.%m.%Y %H:%M") > datetime.strptime(data["created_at"], "%d.%m.%Y %H:%M:%S")


def test_add_task_with_empty_request(client):  # Тест значений по умолчанию
    response = client.post("/api/v1/tasks", json={})

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == DEFAULT_TITLE
    assert data["description"] == DEFAULT_DESCRIPTION
    # assert data["category"] is None
    assert data["status"] == DEFAULT_STATUS
    assert data["deadline"] == DEFAULT_DEADLINE


def test_add_task_with_empty_title(client):

    response = client.post(
        "/api/v1/tasks",
        json={
            "title": "  "
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_add_task_with_empty_description(client):

    response = client.post(
        "/api/v1/tasks",
        json={
            "description": "  "
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_add_task_with_only_special_symbols_title(client):
    response = client.post(
        "/api/v1/tasks",
        json={
            "title": " _-()#*\"'"
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_add_task_with_unknown_symbols_title(client):
    response = client.post(
        "/api/v1/tasks",
        json={
            "title": "&%$^"
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_add_task_with_only_special_symbols_description(client):
    response = client.post(
        "/api/v1/tasks",
        json={
            "description": " _-()#*\"'"
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_add_task_with_too_much_title(client):
    response = client.post(
        "/api/v1/tasks",
        json={
            "title": "yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best "
        }
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_add_task_with_already_exists_title(db_session, client):
    task = Task(
        title="test task title",
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.post(
        "/api/v1/tasks",
        json={
            "title": "test task title"
        }
    )
    assert response.status_code == status.HTTP_409_CONFLICT


def test_add_task_with_not_found_category_id(client):
    not_found_category_id = 1

    response = client.post(
        "/api/v1/tasks",
        json={
            "category_id": not_found_category_id
        }
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"] == f"Category with ID {not_found_category_id} not found."


def test_add_task_with_custom_status(client):
    response = client.post(
        "/api/v1/tasks",
        json={
            "status": "custom status"
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert response.json()["detail"][0]["msg"] == "Input should be 'IN_PROCESS', 'DONE' or 'BLOCKED'"


def test_add_task_with_invalid_deadline(client):
    response = client.post(
        "/api/v1/tasks",
        json={
            "category": "TODAY",
            "deadline": "23.12.26 15:16"  # Год должен быть в формате YYYY
        }
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_add_task_with_missed_deadline(client):
    missed_deadline = datetime.now(timezone.utc) - timedelta(hours=1)
    response = client.post(
        "/api/v1/tasks",
        json={
            "category": "TODAY",
            "deadline": datetime.strftime(missed_deadline, "%d.%m.%Y %H:%M")
        }
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_add_task_with_deadline_later_tomorrow_and_today_category(db_session, client):
    category = Category(title="TODAY")
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)

    response = client.post(
        "/api/v1/tasks",
        json={
            "category_id": 1,
            "deadline": "23.12.2026 15:16"
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert response.json()["detail"] == "A Task in the 'TODAY' category cannot have a deadline later than tomorrow."


def test_update_valid_task(db_session, client):
    category = Category(title="TODAY")
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)

    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        category_id=1,
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.patch(
        f"/api/v1/tasks/{task.id}",
        json={
            "description": "anoter description",
        }
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["title"] == "test task"
    assert data["description"] == "anoter description"
    assert data["category"] == {"id": 1, "title": "TODAY"}
    assert data["status"] == "IN_PROCESS"
    assert datetime.strptime(data["deadline"], "%d.%m.%Y %H:%M") > datetime.strptime(data["created_at"], "%d.%m.%Y %H:%M:%S")


def test_update_task_with_empty_request(db_session, client):
    category = Category(title="NEW_CATEGORY")
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)

    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        category_id=1,
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.patch(f"/api/v1/tasks/{task.id}", json={})

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert response.json()["detail"] == "Patch request must be not empty."


def test_update_task_by_not_found_id(client):
    not_found_id = 5

    response = client.patch(
        f"/api/v1/tasks/{not_found_id}",
        json={
            "description": "anoter description",
        }
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_update_task_with_old_created_at(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    old_created_at = datetime.strftime(task.created_at, "%d.%m.%Y %H:%M:%S")

    response = client.patch(
        f"/api/v1/tasks/{task.id}",
        json={
            "description": "anoter description",
        }
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["created_at"] == old_created_at


def test_update_task_with_empty_title(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.patch(
        f"/api/v1/tasks/{task.id}",
        json={
            "title": "  "
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_update_task_with_empty_description(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.patch(
        f"/api/v1/tasks/{task.id}",
        json={
            "description": "  "
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_update_task_with_only_special_symbols_title(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.patch(
        f"/api/v1/tasks/{task.id}",
        json={
            "title": " _-()#*\"'"
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_update_task_with_unknown_symbols_title(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.patch(
        f"/api/v1/tasks/{task.id}",
        json={
            "title": "&%$^"
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_update_task_with_only_special_symbols_description(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.patch(
        f"/api/v1/tasks/{task.id}",
        json={
            "description": " _-()#*\"'"
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_update_task_with_too_much_title(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.patch(
        f"/api/v1/tasks/{task.id}",
        json={
            "description": "yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best"
        }
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_update_task_with_already_exists_title(db_session, client):
    task = Task(
        title="test task title",
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.patch(
        f"/api/v1/tasks/{task.id}",
        json={
            "title": "test task title"
        }
    )

    assert response.status_code == status.HTTP_409_CONFLICT


def test_update_task_with_not_found_category(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    not_found_category_id = 1

    response = client.patch(
        f"/api/v1/tasks/{task.id}",
        json={
            "category_id": not_found_category_id,
        }
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"] == f"Category with ID {not_found_category_id} not found."


def test_update_task_with_custom_status(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.patch(
        f"/api/v1/tasks/{task.id}",
        json={
            "status": "custom status"
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert response.json()["detail"][0]["msg"] == "Input should be 'IN_PROCESS', 'DONE' or 'BLOCKED'"


def test_update_task_with_invalid_deadline(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.patch(
        f"/api/v1/tasks/{task.id}",
        json={
            "deadline": "23.12.26 15:16"  # Год должен быть в формате YYYY
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_update_task_with_missed_deadline(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    missed_deadline = datetime.now(timezone.utc) - timedelta(hours=1)

    response = client.patch(
        f"/api/v1/tasks/{task.id}",
        json={
            "category": "TODAY",
            "deadline": datetime.strftime(missed_deadline, "%d.%m.%Y %H:%M")
        }
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_update_task_with_deadline_later_tomorrow_and_today_category(db_session, client):
    old_category = Category(title="TEST_CATEGORY")
    new_category = Category(title=DEFAULT_CATEGORY)
    db_session.add(old_category)
    db_session.add(new_category)
    db_session.commit()
    db_session.refresh(old_category)
    db_session.refresh(new_category)

    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        category_id=1,
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.patch(
        f"/api/v1/tasks/{task.id}",
        json={
            "category_id": 2,
            "deadline": datetime.strftime(tomorrow_time + timedelta(weeks=1), "%d.%m.%Y %H:%M")
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert response.json()["detail"] == "A Task in the 'TODAY' category cannot have a deadline later than tomorrow."


def test_replace_valid_task(db_session, client):
    category = Category(title=DEFAULT_CATEGORY)
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)

    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        category_id=1,
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.put(
        f"/api/v1/tasks/{task.id}",
        json={
            "description": "anoter description",
        }
    )

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["title"] == DEFAULT_TITLE
    assert data["description"] == "anoter description"  # Изменённое поле
    assert data["category"] is None
    assert data["status"] == DEFAULT_STATUS
    assert data["deadline"] == DEFAULT_DEADLINE


def test_replace_task_with_empty_request(db_session, client):
    category = Category(title="NEW_CATEGORY")
    db_session.add(category)
    db_session.commit()
    db_session.refresh(category)

    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        category_id=1,
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.put(f"/api/v1/tasks/{task.id}", json={})

    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == DEFAULT_TITLE
    assert data["description"] == DEFAULT_DESCRIPTION
    assert data["category"] is None
    assert data["status"] == DEFAULT_STATUS
    assert data["deadline"] == DEFAULT_DEADLINE


def test_replace_task_by_not_found_id(client):
    not_found_id = 5

    response = client.put(
        f"/api/v1/tasks/{not_found_id}",
        json={
            "description": "anoter description",
        }
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


def test_replace_task_with_old_created_at(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    old_created_at = datetime.strftime(task.created_at, "%d.%m.%Y %H:%M:%S")

    response = client.put(
        f"/api/v1/tasks/{task.id}",
        json={
            "description": "anoter description",
        }
    )

    assert response.status_code == status.HTTP_200_OK
    assert response.json()["created_at"] == old_created_at


def test_replace_task_with_empty_title(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.put(
        f"/api/v1/tasks/{task.id}",
        json={
            "title": "  "
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_replace_task_with_empty_description(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.put(
        f"/api/v1/tasks/{task.id}",
        json={
            "description": "  "
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_replace_task_with_only_special_symbols_title(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.put(
        f"/api/v1/tasks/{task.id}",
        json={
            "title": " _-()#*\"'"
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_replace_task_with_unknown_symbols_title(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.put(
        f"/api/v1/tasks/{task.id}",
        json={
            "title": "&%$^"
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_replace_task_with_only_special_symbols_description(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.put(
        f"/api/v1/tasks/{task.id}",
        json={
            "description": " _-()#*\"'"
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_replace_task_with_too_much_title(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.put(
        f"/api/v1/tasks/{task.id}",
        json={
            "description": "yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best yana is the best"
        }
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_replace_task_with_already_exists_title(db_session, client):
    task = Task(
        title="test task title",
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.put(
        f"/api/v1/tasks/{task.id}",
        json={
            "title": "test task title"
        }
    )

    assert response.status_code == status.HTTP_409_CONFLICT


def test_replace_task_with_not_found_category(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    not_found_category_id = 1

    response = client.put(
        f"/api/v1/tasks/{task.id}",
        json={
            "category_id": not_found_category_id
        }
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["detail"] == f"Category with ID {not_found_category_id} not found."


def test_replace_task_with_custom_status(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.put(
        f"/api/v1/tasks/{task.id}",
        json={
            "status": "custom status"
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert response.json()["detail"][0]["msg"] == "Input should be 'IN_PROCESS', 'DONE' or 'BLOCKED'"


def test_replace_task_with_invalid_deadline(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.put(
        f"/api/v1/tasks/{task.id}",
        json={
            "deadline": "23.12.26 15:16"  # Год должен быть в формате YYYY
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_replace_task_with_missed_deadline(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    missed_deadline = datetime.now(timezone.utc) - timedelta(hours=1)

    response = client.put(
        f"/api/v1/tasks/{task.id}",
        json={
            "category": "TODAY",
            "deadline": datetime.strftime(missed_deadline, "%d.%m.%Y %H:%M")
        }
    )
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


def test_replace_task_with_deadline_later_tomorrow_and_today_category(db_session, client):
    old_category = Category(title="TEST_CATEGORY")
    new_category = Category(title=DEFAULT_CATEGORY)
    db_session.add(old_category)
    db_session.add(new_category)
    db_session.commit()
    db_session.refresh(old_category)
    db_session.refresh(new_category)

    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        category_id=1,
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.put(
        f"/api/v1/tasks/{task.id}",
        json={
            "category_id": 2,
            "deadline": datetime.strftime(tomorrow_time + timedelta(weeks=1), "%d.%m.%Y %H:%M")
        }
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT
    assert response.json()["detail"] == "A Task in the 'TODAY' category cannot have a deadline later than tomorrow."


def test_delete_valid_task(db_session, client):
    tomorrow_time = datetime.now(timezone.utc) + timedelta(days=1)
    task = Task(
        title="test task",
        description="test some info",
        status="IN_PROCESS",
        deadline=tomorrow_time,
    )
    db_session.add(task)
    db_session.commit()
    db_session.refresh(task)

    response = client.delete(f"/api/v1/tasks/{task.id}")

    assert response.status_code == status.HTTP_204_NO_CONTENT


def test_delete_task_by_not_found_id(client):
    not_found_id = 5

    response = client.delete(f"/api/v1/tasks/{not_found_id}")

    assert response.status_code == status.HTTP_404_NOT_FOUND
