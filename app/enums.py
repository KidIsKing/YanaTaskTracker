from enum import StrEnum


class TaskSortField(StrEnum):
    id = "id"
    title = "title"
    description = "description"
    category_id = "category_id"
    status = "status"
    deadline = "deadline"
    created_at = "created_at"


class SortOrder(StrEnum):
    asc = "asc"  # По возрастанию
    desc = "desc"  # По убыванию
