from datetime import datetime, timezone

from fastapi.templating import Jinja2Templates


def to_iso_with_tz(dt):
    """
    Конвертирует datetime в ISO формат с timezone информацией.
    Если datetime naive (без timezone), предполагаем что это UTC.
    """
    if dt is None:
        return ""

    # Если datetime naive (без timezone info), добавляем UTC
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)

    # Возвращаем ISO формат с timezone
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
