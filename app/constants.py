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
