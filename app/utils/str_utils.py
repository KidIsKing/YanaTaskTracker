from string import ascii_uppercase, ascii_lowercase, digits


russian_letters = "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯабвгдеёжзийклмнопрстуфхцчшщъыьэюя"
special_symbols = " _()#<>*'\""
allowed_symbols = ascii_uppercase + ascii_lowercase + russian_letters + digits + special_symbols


def util_empty_title_or_description(v: str | None) -> str | None:
    if v is None:
        return None

    v = v.strip()
    if not v:
        raise ValueError("Task or description title cannot be empty.")
    return v


def util_unknown_symbol(v: str | None) -> str | None:
    if v is None:
        return None

    for symbol in v:
        if symbol not in allowed_symbols:
            raise ValueError("Title or description must be of uppercase/lowercase letters, digits, or the symbols ' _()#<>*'\"'.")        
    return v


def util_not_only_special_symbols(v: str | None) -> str | None:
    if v is None:
        return None

    for symbol in v:
        if symbol in russian_letters + ascii_uppercase + ascii_lowercase + digits:
            return v
    raise ValueError("Title or description cannot have only specials symbols.")
