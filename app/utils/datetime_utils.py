from datetime import datetime, timedelta, timezone

from app.constants import SUPPORTED_DATETIME_FORMATS


def util_actual_deadline(v: datetime | None) -> datetime | None:
    if v is None:
        return None

    min_timedelta_for_deadline = datetime.now(timezone.utc) + timedelta(hours=1)  # 1 час
    if v and v < min_timedelta_for_deadline:
        raise ValueError("Deadline cannot be less than one hour.")
    return v


def util_parse_deadline(v: datetime | None) -> datetime | None:
    if v is None:
        return None
    if isinstance(v, datetime):
        if v.tzinfo is None:  # naive
            return v.replace(tzinfo=timezone.utc)  # Наклеить ярлык UTC (время не меняется)
        else:  # aware
            return v.astimezone(timezone.utc)  # Перевести в UTC (время меняется)
    else:
        deadline_formats = SUPPORTED_DATETIME_FORMATS
        for dt_format in deadline_formats:
            try:
                if dt_format[-1] == "z":
                    return datetime.strptime(v, dt_format).astimezone(timezone.utc)
                else:
                    return datetime.strptime(v, dt_format).replace(tzinfo=timezone.utc)
            except ValueError:
                continue
    return v
