def format_timedelta(td):
    total_seconds = int(td.total_seconds())

    if total_seconds <= 0:
        return "⛔ дедлайн уже прошёл"

    days, remainder = divmod(total_seconds, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, _ = divmod(remainder, 60)

    parts = []
    if days:
        parts.append(f"{days} дн")
    if hours:
        parts.append(f"{hours} ч")
    if minutes:
        parts.append(f"{minutes} мин")

    return " ".join(parts)
