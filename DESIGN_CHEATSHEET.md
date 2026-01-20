# 🎨 Design Cheatsheet - TODO App

## 🎯 Быстрая справка по дизайну

---

## 🎨 Цвета

### Светлая тема
```
Фон:        bg-gradient-to-br from-gray-50 to-gray-100
Карточки:   bg-white border-gray-200
Текст:      text-gray-800 / text-gray-600
Акцент:     bg-gradient-to-r from-blue-600 to-purple-600
```

### Темная тема
```
Фон:        dark:from-gray-900 dark:to-gray-800
Карточки:   dark:bg-gray-800 dark:border-gray-700
Текст:      dark:text-white / dark:text-gray-400
Акцент:     dark:from-blue-400 dark:to-purple-400
```

### Статусы
```
✅ Успех:   bg-green-100 text-green-700 dark:bg-green-900/30 dark:text-green-400
⏳ Ожидание: bg-yellow-100 text-yellow-700 dark:bg-yellow-900/30 dark:text-yellow-400
❌ Ошибка:  bg-red-100 text-red-700 dark:bg-red-900/30 dark:text-red-400
```

---

## 🔘 Кнопки

### Primary (Основная)
```html
class="bg-gradient-to-r from-blue-600 to-purple-600 
       hover:from-blue-700 hover:to-purple-700 
       text-white px-8 py-3 rounded-lg 
       shadow-lg hover:shadow-xl hover:scale-105 
       transition-all duration-200 font-semibold"
```

### Secondary (Вторичная)
```html
class="bg-gray-200 dark:bg-gray-700 
       text-gray-800 dark:text-white 
       hover:bg-gray-300 dark:hover:bg-gray-600 
       px-6 py-3 rounded-lg 
       transition-all duration-200 font-semibold"
```

### Danger (Удаление)
```html
class="bg-gradient-to-r from-red-500 to-red-600 
       hover:from-red-600 hover:to-red-700 
       text-white px-6 py-3 rounded-lg 
       shadow-lg hover:shadow-xl hover:scale-105 
       transition-all duration-200 font-semibold"
```

### Icon Button (Иконочная)
```html
class="p-2 text-gray-500 hover:text-blue-600 
       dark:text-gray-400 dark:hover:text-blue-400 
       hover:bg-blue-50 dark:hover:bg-blue-900/30 
       rounded-lg transition-all duration-200 hover:scale-110"
```

---

## 📦 Карточки

### Основная карточка
```html
class="bg-white dark:bg-gray-800 
       border-2 border-gray-200 dark:border-gray-700 
       rounded-xl p-5 
       hover:shadow-lg hover:border-blue-300 dark:hover:border-blue-600 
       transition-all duration-300"
```

### Карточка формы
```html
class="bg-white dark:bg-gray-800 
       rounded-2xl shadow-xl p-6 
       border border-gray-200 dark:border-gray-700 
       hover:shadow-2xl transition-shadow duration-300"
```

---

## 📝 Формы

### Input (Текстовое поле)
```html
class="w-full bg-gray-50 dark:bg-gray-900 
       border border-gray-300 dark:border-gray-600 
       rounded-lg px-4 py-3 
       focus:outline-none focus:border-blue-500 dark:focus:border-blue-400 
       focus:ring-2 focus:ring-blue-500/20 dark:focus:ring-blue-400/20 
       text-gray-800 dark:text-white 
       placeholder-gray-400 dark:placeholder-gray-500"
```

### Textarea
```html
class="w-full bg-gray-50 dark:bg-gray-900 
       border border-gray-300 dark:border-gray-600 
       rounded-lg px-4 py-3 
       focus:outline-none focus:border-blue-500 
       focus:ring-2 focus:ring-blue-500/20 
       text-gray-800 dark:text-white 
       resize-none"
```

### Label
```html
class="block text-sm font-medium 
       text-gray-700 dark:text-gray-300 mb-2"
```

---

## 🏷️ Бейджи

### Статус (Завершено)
```html
class="text-xs px-3 py-1 rounded-full 
       bg-green-100 dark:bg-green-900/30 
       text-green-700 dark:text-green-400 
       font-medium 
       border border-green-200 dark:border-green-800"
```

### Статус (Ожидание)
```html
class="text-xs px-3 py-1 rounded-full 
       bg-yellow-100 dark:bg-yellow-900/30 
       text-yellow-700 dark:text-yellow-400 
       font-medium 
       border border-yellow-200 dark:border-yellow-800"
```

### Счетчик
```html
class="text-xs px-3 py-1 rounded-full 
       bg-blue-100 dark:bg-blue-900/50 
       text-blue-600 dark:text-blue-400"
```

---

## ✅ Чекбокс (Кастомный)

### Unchecked
```html
<div class="w-6 h-6 rounded-md 
            border-2 border-gray-300 dark:border-gray-600 
            hover:border-blue-400 dark:hover:border-blue-500 
            flex items-center justify-center 
            transition-all duration-300"></div>
```

### Checked
```html
<div class="w-6 h-6 rounded-md 
            bg-gradient-to-br from-green-400 to-green-600 
            border-2 border-green-500 
            flex items-center justify-center 
            transition-all duration-300">
    <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="3" d="M5 13l4 4L19 7"></path>
    </svg>
</div>
```

---

## 🎭 Модальное окно

### Overlay
```html
class="fixed inset-0 bg-black/60 backdrop-blur-sm 
       flex items-center justify-center z-50 p-4"
```

### Modal Content
```html
class="modal-enter bg-white dark:bg-gray-800 
       rounded-2xl shadow-2xl max-w-md w-full p-8 
       border border-gray-200 dark:border-gray-700"
```

### Modal Icon
```html
class="w-16 h-16 mx-auto mb-6 rounded-full 
       bg-gradient-to-br from-red-100 to-red-200 
       dark:from-red-900/50 dark:to-red-800/50 
       flex items-center justify-center"
```

---

## 📱 Header

### Sticky Header
```html
class="sticky top-0 z-40 w-full 
       bg-white/80 dark:bg-gray-800/80 backdrop-blur-lg 
       border-b border-gray-200 dark:border-gray-700 
       shadow-sm"
```

### Logo Container
```html
class="w-10 h-10 
       bg-gradient-to-br from-blue-500 to-purple-600 
       rounded-lg flex items-center justify-center 
       shadow-lg"
```

### User Avatar
```html
class="w-8 h-8 
       bg-gradient-to-br from-green-400 to-blue-500 
       rounded-full flex items-center justify-center 
       text-white font-semibold shadow"
```

---

## 🎪 Анимации

### Появление эл
