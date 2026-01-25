from datetime import datetime, timezone

from fastapi.templating import Jinja2Templates


def to_iso_with_tz(dt):
    """
    Конвертирует datetime в ISO формат с timezone информацией.
    Теперь datetime объекты приходят с timezone info из БД.
    """
    if dt is None:
        return ""

    # Возвращаем ISO формат (timezone info уже есть в datetime)
    return dt.isoformat()


# Один общий шаблонизатор для всех шаблонов
templates = Jinja2Templates(directory="app/templates")

# Добавляем кастомный фильтр
templates.env.filters["to_iso_with_tz"] = to_iso_with_tz

# Для обратной совместимости создаём алиасы
todo_templates = templates
register_templates = templates
login_templates = templates
auth_templates = templates
