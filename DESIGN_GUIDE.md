# 🎨 Design Guide - TODO App

## 🌟 Обзор дизайна

Современный, минималистичный интерфейс с полной поддержкой темной темы и плавными анимациями.

---

## 🎨 Цветовая схема

### Светлая тема
```
Фон:        #F9FAFB → #F3F4F6(градиент)
Карточки:   #FFFFFF (белый)
Акцент:     #2563EB → #9333EA (синий-фиолетовый)
Текст:      #1F2937 (темно-серый)
Границы:    #E5E7EB
```

### Темная тема
```
Фон:        #111827 → #1F2937 (градиент)
Карточки:   #1F2937 (серый-800)
Акцент:     #3B82F6 → #A855F7 (светло-синий-фиолетовый)
Текст:      #F3F4F6 (светло-серый)
Границы:    #374151
```

### Статусные цвета
```
Успех:      #10B981 (зеленый)
Ожидание:   #F59E0B (желтый/оранжевый)
Ошибка:     #EF4444 (красный)
Информация: #3B82F6 (синий)
```

---

## 🔤 Типографика

```
Заголовок H1: text-4xl font-bold (36px, жирный)
Заголовок H2: text-2xl font-semibold (24px, полужирный)
Заголовок H3: text-xl font-semibold (20px, полужирный)
Основной текст: text-base font-medium (16px, средний)
Описание: text-sm (14px)
Мета-инфо: text-xs (12px)
```

---

## 📐 Отступы и размеры

### Скругление углов
```
Кнопки: rounded-lg (8px)
Карточки: rounded-xl (12px) или rounded-2xl (16px)
Бейджи: rounded-full (полностью круглые)
Иконки: rounded-md (6px)
```

### Тени
```
Обычные карточки: shadow
Hover карточки: shadow-lg
Кнопки: shadow-lg
Модальные окна: shadow-2xl
```

### Отступы
```
Маленькие элементы: p-3, px-4 py-2
Средние элементы: p-4, px-6 py-3
Большие элементы: p-6, px-8 py-4
Расстояния между: gap-2, gap-3, gap-4
```

---

## ✨ Анимации и эффекты

### Переходы
```css
Все элементы: transition-all duration-200
Модальные окна: duration-300
Hover кнопок: hover:scale-105
Hover карточек: hover:shadow-lg
```

### Ключевые анимации
```css
Появление задач: slideIn (translateY + opacity)
Модальное окно: modalFadeIn (scale + opacity)
Спиннер: animate-spin
Индикаторы: animate-pulse
Иконки: rotate при hover
```

---

## 🎯 Компоненты

### Кнопки

#### Основная кнопка (Primary)
```html
bg-gradient-to-r from-blue-600 to-purple-600
hover:from-blue-700 hover:to-purple-700
text-white px-8 py-3 rounded-lg
shadow-lg hover:shadow-xl hover:scale-105
```

#### Кнопка отмены (Secondary)
```html
bg-gray-200 dark:bg-gray-700
text-gray-800 dark:text-white
hover:bg-gray-300 dark:hover:bg-gray-600
```

#### Кнопка удаления (Danger)
```html
bg-gradient-to-r from-red-500 to-red-600
hover:from-red-600 hover:to-red-700
text-white
```

### Карточки задач
```html
bg-white dark:bg-gray-800
border-2 border-gray-200 dark:border-gray-700
rounded-xl p-5
hover:shadow-lg hover:border-blue-300
transition-all duration-300
```

### Формы ввода
```html
bg-gray-50 dark:bg-gray-900
border border-gray-300 dark:border-gray-600
rounded-lg px-4 py-3
focus:border-blue-500 focus:ring-2 focus:ring-blue-500/20
```

### Бейджи статуса
```html
Завершено:
  bg-green-100 dark:bg-green-900/30
  text-green-700 dark:text-green-400
  border-green-200 dark:border-green-800

Ожидание:
  bg-yellow-100 dark:bg-yellow-900/30
  text-yellow-700 dark:text-yellow-400
  border-yellow-200 dark:border-yellow-800
```

---

## 🎭 Интерактивность

### Hover эффекты
- Карточки: увеличение тени, смена цвета границы
- Кнопки: увеличение масштаба (scale-105), усиление градиента
- Иконки: вращение, смена цвета
- Чекбоксы: увеличение масштаба (scale-110)

### Focus состояния
- Все интерактивные элементы имеют `focus:ring-2`
- Цвет кольца соответствует акцентному цвету
- Используется `focus:outline-none` для кастомных стилей

### Active состояния
- Завершенные задачи: opacity-70
- Редактируемые элементы: синяя граница и shadow
- Кнопки в процессе: disabled с текстом загрузки

---

## 📱 Адаптивность

### Брейкпоинты Tailwind
```
sm:  640px  - небольшие планшеты
md:  768px  - планшеты
lg:  1024px - ноутбуки
xl:  1280px - десктопы
```

### Адаптивные элементы
```html
<!-- Форма -->
flex-col md:flex-row - вертикально на мобильных

<!-- Кнопка -->
w-full md:w-auto - полная ширина на мобильных

<!-- Текст -->
hidden sm:inline - скрыто на мобильных

<!-- Иконки пользователя -->
text-sm - уменьшенный текст на мобильных
```

---

## 🎪 Состояния UI

### Загрузка
- Спиннер вместо иконки
- Текст кнопки меняется на "Loading..."
- Кнопка становится disabled
- Opacity элемента уменьшается

### Пустое состояние
- Большая иконка с градиентным фоном
- Заголовок и описание
- Подсказка в виде бейджа

### Ошибка
- Красная граница на невалидных полях
- Alert с описанием ошибки
- Иконка предупреждения

---

## 🔍 Детали дизайна

### Иконки
- Используются SVG из Heroicons
- Размеры: w-4 h-4 (маленькие), w-5 h-5 (средние), w-6 h-6 (большие)
- Stroke width: 2 для обычных, 3 для чекмарков
- Плавные скругления: stroke-linecap="round"

### Градиенты
- Направление: `bg-gradient-to-r` (слева направо)
- Комбинации: синий→фиолетовый, зеленый (одноцветный)
- Для текста: `bg-clip-text text-transparent`

### Backdrop эффекты
- Header: `backdrop-blur-lg` + полупрозрачный фон
- Модальное окно: `backdrop-blur-sm` на оверлее

---

## ♿ Accessibility

### Обязательные атрибуты
```html
<button aria-label="Toggle theme">
<input required>
<button title="Edit task">
```

### Контрастность
- Все цвета соответствуют WCAG AA
- Темная тема имеет достаточный контраст
- Focus ring видны на всех фонах

### Клавиатурная навигация
- Tab для перехода между элементами
- Enter для отправки форм
- Escape для закрытия модалок
- Focus ring для видимости

---

## 🚀 Performance

### Оптимизации
- CSS transitions вместо JS анимаций
- Event delegation для списков
- localStorage для темы (нет перезагрузки)
- Минимальные перерисовки DOM

### Lazy loading
- Скрипты с `defer`
- Инлайн критический CSS для темы
- SVG иконки встроены (нет запросов)

---

## 💡 Best Practices

1. **Темная тема первична** - все элементы имеют `dark:` варианты
2. **Градиенты для акцента** - привлекают внимание к важным элементам
3. **Плавные переходы** - все изменения анимированы
4. **Семантический HTML** - правильные теги для SEO и доступности
5. **Mobile-first** - начинаем с мобильных, расширяем для десктопа
6. **Консистентность** - единые отступы, цвета, размеры

---

## 🎯 Ключевые фичи

✅ Переключение темы с сохранением
✅ Градиентные акценты
✅ Плавные анимации
✅ Hover эффекты на всех интерактивных элементах
✅ Модальные окна с backdrop blur
✅ Inline редактирование
✅ Адаптивный дизайн
✅ Accessibility friendly
✅ Красивые формы с валидацией
✅ Статусные индикаторы с анимацией

---

## 📖 Примеры использования

### Добавить новую кнопку
```html
<button class="bg-gradient-to-r from-blue-600 to-purple-600 
               hover:from-blue-700 hover:to-purple-700 
               text-white px-6 py-3 rounded-lg 
               shadow-lg hover:shadow-xl hover:scale-105 
               transition-all duration-200 font-semibold">
    Кнопка
</button>
```

### Добавить карточку
```html
<div class="bg-white dark:bg-gray-800 
            border-2 border-gray-200 dark:border-gray-700 
            rounded-xl p-5 
            hover:shadow-lg hover:border-blue-300 
            transition-all duration-300">
    Контент
</div>
```

### Добавить бейдж
```html
<span class="text-xs px-3 py-1 rounded-full 
             bg-green-100 dark:bg-green-900/30 
             text-green-700 dark:text-green-400 
             border border-green-200 dark:border-green-800 
             font-medium">
    Статус
</span>
```

---

**Сделано с ❤️ и вниманием к деталям!**