class Category:
    today = "TODAY"
    in_plans = "IN PLANS"

    all_categoties = [today, in_plans]


class Status:
    in_process = "IN PROCESS"
    done = "DONE"
    blocked = "BLOCKED"

    all_statuses = [in_process, done, blocked]


categories = Category()
statuses = Status()


DEFAULT_TITLE = "task title"
DEFAULT_DESCRIPTION = "task description"
DEFAULT_CATEGORY = categories.today
DEFAULT_CATEGORY_ID = None
DEFAULT_STATUS = statuses.in_process
DEFAULT_DEADLINE = None

SUPPORTED_DATETIME_FORMATS = [
    # Tier 1 - ISO 8601
    "%Y-%m-%dT%H:%M:%S.%f%z",  # 2026-12-02T19:14:57.990000+05:00
    "%Y-%m-%dT%H:%M:%S%z",  # 2026-12-02T19:14:57+05:00
    "%Y-%m-%dT%H:%M:%S.%f",  # 2026-12-02T19:14:57.990000
    "%Y-%m-%dT%H:%M:%S",  # 2026-12-02T19:14:57
    "%Y-%m-%dT%H:%M",  # 2026-12-02T19:14
    "%Y-%m-%d",  # 2026-12-02
    # Tier 2 — RU-форматы
    "%d.%m.%Y %H:%M:%S%z",  # 02.12.2026 19:14:57+05:00
    "%d.%m.%Y %H:%M:%S",  # 02.12.2026 19:14:57
    "%d.%m.%Y %H:%M",  # 02.12.2026 19:14
    "%d.%m.%Y",  # 02.12.2026
    # Tier 3 — «SQL-стиль» с пробелом
    "%Y-%m-%d %H:%M:%S%z",  # 2026-12-02 19:14:57+05:00
    "%Y-%m-%d %H:%M:%S",  # 2026-12-02 19:14:57
    "%Y-%m-%d %H:%M",  # 2026-12-02 19:14
]