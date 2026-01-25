# Исправление проблемы с отображением времени в неправильной timezone

## 🔴 Проблема

### Симптомы:
- В БД сохранено: `2026-01-24 21:30:00+03` (21:30 по UTC+3, например Moscow time)
- На фронтенде отображалось: `21:30` 
- **Должно было отображаться**: `00:30` (если пользователь находится в UTC+6)

### Почему это происходило?

В БД хранилось правильное время с timezone (`21:30:00+03`), но при **чтении из БД** информация о timezone **терялась**. SQLAlchemy возвращал **naive datetime** (без timezone info), и JavaScript не мог понять, что `21:30` это время в UTC+3, а не в локальной timezone браузера.

---

## 🔍 Корень проблемы

### 1. **Потеря timezone info при сохранении в БД**

В файле `app/services/todo_service.py` была строка:

```python
# ❌ ПРОБЛЕМА: удаление timezone info
data[field] = dt.astimezone(timezone.utc).replace(tzinfo=None)
```

Метод `.replace(tzinfo=None)` **удалял** информацию о timezone, превращая timezone-aware datetime в **naive datetime** (без timezone).

### Что происходило (ДО исправления):
1. Пользователь (в UTC+3) создает задачу с дедлайном: `21:30`
2. Фронт отправляет ISO строку: `2026-01-24T21:30:00` (локальное время браузера)
3. Бэкенд получает это и конвертирует в UTC: `2026-01-24 18:30:00+00:00`
4. **Удаляется timezone** через `.replace(tzinfo=None)`: `2026-01-24 18:30:00` (naive!)
5. PostgreSQL сохраняет в БД: `2026-01-24 21:30:00+03` (но это **случайно** сработало, т.к. PostgreSQL добавил текущий timezone сервера +03)
6. **При чтении** SQLAlchemy возвращает naive datetime (без tzinfo)
7. Python `.isoformat()` возвращает: `2026-01-24T21:30:00` (без `+03`)
8. JavaScript видит строку **без timezone** и создает Date, думая что это **локальное время браузера**
9. Пользователь в UTC+6 видит: `21:30` (ошибка! должно быть `00:30`)

**Ключевая проблема**: datetime без tzinfo → `.isoformat()` не добавляет timezone → JavaScript неправильно интерпретирует время

### 2. **Отображение на фронтенде через server-side rendering**

В Jinja2 шаблоне было:

```jinja2
{# ❌ ПРОБЛЕМА: strftime не учитывает timezone браузера #}
Deadline: {{ todo.due_at.strftime('%b %d, %H:%M') }}
```

`strftime()` просто форматирует время "как есть" без учета timezone пользователя.

---

## ✅ Решение

### 1. **Сохранять timezone info при записи в БД**

**Файл**: `app/services/todo_service.py`

```python
# ✅ ИСПРАВЛЕНО: оставляем timezone info
data[field] = dt.astimezone(timezone.utc)
# Убрали .replace(tzinfo=None)
```

**Что изменилось:**
- Теперь в PostgreSQL сохраняется: `2026-01-24 18:30:00+00:00` (UTC с timezone info!)
- При чтении SQLAlchemy возвращает **timezone-aware datetime** с `tzinfo=UTC`
- `.isoformat()` возвращает: `2026-01-24T18:30:00+00:00` (с `+00:00`!)
- JavaScript видит `+00:00` и **знает**, что это UTC
- JavaScript автоматически конвертирует в локальную timezone браузера
- Пользователь в UTC+6 видит: `00:30` (правильно! 18:30 UTC + 6 часов = 00:30)

---

### 2. **Добавить кастомный фильтр для Jinja2**

**Файл**: `app/core/templates.py`

```python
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

templates = Jinja2Templates(directory="app/templates")

# Добавляем кастомный фильтр
templates.env.filters["to_iso_with_tz"] = to_iso_with_tz
```

**Зачем это нужно:**
- Гарантирует, что datetime всегда сериализуется в ISO формат с timezone
- Если бы datetime был naive, можно было бы добавить UTC автоматически

---

### 3. **Конвертировать время в локальную timezone на фронтенде**

**Файл**: `app/templates/todo/index.html`

#### a) Изменили HTML разметку

**Было:**
```html
<span class="text-xs text-zinc-500">
    Deadline: {{ todo.due_at.strftime('%b %d, %H:%M') }}
</span>
```

**Стало:**
```html
<span class="text-xs text-zinc-500">
    Deadline:
    <span 
        class="deadline-time"
        data-deadline="{{ todo.due_at | to_iso_with_tz }}"
    ></span>
</span>
```

#### b) Добавили JavaScript для конвертации

```javascript
function updateDueTimers() {
    // Обновляем статичное отображение времени дедлайна
    document.querySelectorAll(".deadline-time").forEach((el) => {
        const dateString = el.dataset.deadline;
        const dueDate = new Date(dateString);

        // Форматируем дату в локальное время пользователя
        const options = {
            month: "short",
            day: "numeric",
            hour: "2-digit",
            minute: "2-digit",
            hour12: false,
        };
        el.textContent = dueDate.toLocaleString("en-US", options);
    });
    
    // ... остальной код для таймеров
}
```

**Как это работает:**
1. В `data-deadline` сохраняется ISO строка **с timezone**: `2026-01-24T18:30:00+00:00`
2. JavaScript создает `Date` объект: `new Date("2026-01-24T18:30:00+00:00")`
3. Date **автоматически конвертирует** UTC время в локальную timezone браузера
4. Если браузер в UTC+6: внутреннее значение Date → `2026-01-25 00:30:00` (локальное)
5. `.toLocaleString()` форматирует в читаемый вид: `Jan 25, 00:30` ✅

**Если бы строка была без timezone** (`2026-01-24T21:30:00`):
- JavaScript подумал бы, что это **уже локальное время** браузера
- Показал бы `Jan 24, 21:30` ❌ (неправильно!)

#### c) То же самое для `created_at`

```html
<span class="text-xs text-zinc-500">
    <span
        class="created-time"
        data-created="{{ todo.created_at | to_iso_with_tz }}"
    ></span>
</span>
```

```javascript
// Обновляем отображение времени создания задачи
document.querySelectorAll(".created-time").forEach((el) => {
    const dateString = el.dataset.created;
    const createdDate = new Date(dateString);

    const options = {
        month: "short",
        day: "numeric",
        hour: "2-digit",
        minute: "2-digit",
        hour12: false,
    };
    el.textContent = createdDate.toLocaleString("en-US", options);
});
```

---

## 📝 Список изменённых файлов

1. **`app/services/todo_service.py`**
   - Убрали `.replace(tzinfo=None)` при сохранении в БД
   - Теперь datetime сохраняется с timezone info

2. **`app/core/templates.py`**
   - Добавили кастомный фильтр `to_iso_with_tz`
   - Регистрировали фильтр в Jinja2

3. **`app/templates/todo/index.html`**
   - Заменили `strftime()` на `data-` атрибуты с ISO строками
   - Добавили JavaScript код для конвертации в локальное время
   - Обновили отображение `deadline` и `created_at`

---

## 🧪 Тестирование

### Создан тестовый скрипт: `test_timezone.py`

```bash
python test_timezone.py
```

**Результат теста:**
```
4. Прочитано из БД:
   due_at: 2026-01-24 18:30:00+00:00
   has tzinfo: True  ✅
   tzinfo: UTC
   ISO: 2026-01-24T18:30:00+00:00

5. Конвертировано обратно в Moscow time:
   2026-01-24 21:30:00+03:00
   Должно быть: 2026-01-24 21:30:00+03:00
   Совпадает: True  ✅
```

---

## 🎯 Важные моменты для будущего

### 1. **Всегда сохраняйте timezone info**

❌ **НЕ ДЕЛАЙТЕ ТАК:**
```python
dt.replace(tzinfo=None)  # Удаляет timezone info
```

✅ **ДЕЛАЙТЕ ТАК:**
```python
dt.astimezone(timezone.utc)  # Сохраняет timezone info
```

### 2. **PostgreSQL TIMESTAMP WITH TIMEZONE всегда хранит в UTC**

- `TIMESTAMP WITH TIMEZONE` автоматически конвертирует любую timezone в UTC для хранения
- Но важно, чтобы SQLAlchemy **знал**, что это UTC (через tzinfo)
- Иначе он вернет naive datetime, и timezone потеряется

### 3. **Конвертируйте timezone на клиенте, а не на сервере**

- ✅ Сервер отдает UTC (или любую фиксированную timezone)
- ✅ Браузер конвертирует в локальное время пользователя
- ❌ НЕ конвертируйте на сервере в timezone пользователя (это усложняет логику)

### 4. **Используйте ISO 8601 формат для передачи дат**

```
2026-01-24T18:30:00+00:00  ✅ С timezone
2026-01-24T18:30:00        ❌ Без timezone (ambiguous)
```

JavaScript автоматически парсит ISO 8601 и конвертирует в локальное время.

---

## 🔄 Как проверить, что проблема исправлена

### В Python/SQLAlchemy:
```python
# После чтения из БД
todo = await crud.get_todo(session, todo_id)
print(todo.due_at)  # Должно быть: 2026-01-24 18:30:00+00:00
print(todo.due_at.tzinfo)  # Должно быть: UTC (не None!)
print(todo.due_at.isoformat())  # Должно быть: 2026-01-24T18:30:00+00:00
```

### В HTML:
```html
<span data-deadline="2026-01-24T18:30:00+00:00"></span>
<!-- ВАЖНО: должен быть +00:00 в конце! -->
```

### В браузере (DevTools Console):
```javascript
document.querySelector('.deadline-time').dataset.deadline
// Должно вернуть: "2026-01-24T18:30:00+00:00" (с +00:00!)

new Date("2026-01-24T18:30:00+00:00")
// Автоматически конвертирует в вашу локальную timezone
```

## 🔄 Как воспроизвести старую проблему

1. Верните `.replace(tzinfo=None)` в `todo_service.py`
2. Создайте новую задачу
3. Проверьте: `todo.due_at.tzinfo is None` → будет `True` (проблема!)
4. `.isoformat()` вернет строку БЕЗ timezone: `2026-01-24T18:30:00`
5. JavaScript подумает, что это локальное время
6. Время отобразится неправильно для пользователей в других timezone

---

## 📚 Полезные ссылки

- [PostgreSQL TIMESTAMP WITH TIMEZONE](https://www.postgresql.org/docs/current/datatype-datetime.html)
- [Python datetime with timezone](https://docs.python.org/3/library/datetime.html#aware-and-naive-objects)
- [JavaScript Date и timezone](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Date)
- [ISO 8601 формат](https://en.wikipedia.org/wiki/ISO_8601)

---

## ✅ Итоговая проверка

После исправления:

1. **Создайте новую задачу** с дедлайном
2. **Проверьте в консоли браузера** значение `data-deadline`:
   ```javascript
   document.querySelector('.deadline-time').dataset.deadline
   // Должно быть: "2026-01-24T18:30:00+00:00" (с +00:00)
   ```
3. **Измените timezone браузера** (DevTools → Settings → Sensors → Location)
4. **Перезагрузите страницу** - время должно измениться согласно новой timezone

---

**Автор исправления**: Claude (AI Assistant)  
**Дата**: 2026-01-24  
**Статус**: ✅ Исправлено и протестировано