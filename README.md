# Telegram-бот для парсинга Wildberries.by

Этот бот позволяет искать товары на [Wildberries.by](https://www.wildberries.by) и получать результаты в виде удобного Excel-файла прямо в Telegram.  
Бот автоматически парсит название, цену, рейтинг и ссылку на товар, сортирует товары по возрастанию цены и отправляет файл пользователю.

---

## 🚀 Возможности

- 🔍 Поиск товаров по названию
- 💬 Общение через Telegram
- 📥 Автоматическая выгрузка в `.xlsx`
- 📊 Сортировка по возрастанию цены
- ⭐ Фильтрация по минимальному рейтингу (настраивается)
- 🌐 Работа с сайтом [Wildberries.by](https://www.wildberries.by)

---

## 🖼 Пример работы

**Пользователь:**  
```
чайник
```

**Бот:**  
```
🔍 Ищу товары по запросу: чайник  
🚀 Запускаю парсер... Это может занять 30–60 секунд.  
✅ Готово! Отправляю файл...
```

📎 *Прикреплённый файл:* `wb_чайник_25.04.2025.xlsx`

---

## 🛠 Используемые технологии

- **Python 3.8+**
- [`python-telegram-bot`](https://github.com/python-telegram-bot/python-telegram-bot) — взаимодействие с Telegram API
- [`Selenium`](https://www.selenium.dev/) — парсинг сайта
- [`pandas`](https://pandas.pydata.org/) + [`openpyxl`](https://openpyxl.readthedocs.io/) — обработка и сохранение данных
- [`webdriver-manager`](https://pypi.org/project/webdriver-manager/) — автоматическая установка ChromeDriver

---

## 📦 Установка и запуск

### 1️⃣ Клонируйте репозиторий

```bash
git clone https://github.com/ваш-ник/wildberries-parser-bot.git
cd wildberries-parser-bot
```

### 2️⃣ Установите зависимости

```bash
pip install -r requirements.txt
```

### 3️⃣ Установите Chrome

Бот использует Chrome в headless-режиме.  
Убедитесь, что Chrome установлен в системе.

### 4️⃣ Укажите токен бота

Откройте `wb_selenium_parser.py` и замените строку:

```python
TOKEN = 'ВАШ ТОКЕН'
```

на токен, полученный у [@BotFather](https://t.me/BotFather).

### 5️⃣ Запустите бота

```bash
python main.py
```

Бот запустится и будет ждать сообщений.

---

## 📄 Пример `requirements.txt`

```
python-telegram-bot==20.9
selenium
pandas
openpyxl
webdriver-manager
```

---

## ⚠️ Важно

- Wildberries может блокировать частые запросы — используйте бота разумно.
- Парсинг через Selenium медленнее, чем через API, но актуален при отсутствии публичного API.
- Файлы удаляются после отправки, чтобы не занимать место на диске.

💡 Разработано с любовью к автоматизации и удобному шоппингу.

---

## 📬 Связь

Хочешь такого Telegram-бота для парсинга?  
📧 Пиши: **py.smart.task@gmail.com**
