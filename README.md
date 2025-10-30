# Site Change Watcher

Простая CLI‑утилита на Python для мониторинга изменений на веб‑странице.
Поддерживает:
- отслеживание всей страницы или по CSS‑селектору;
- вывод диффа (что изменилось) в консоль;
- режим мониторинга с интервалом;
- **опциональные** уведомления в Telegram (через переменные окружения).

## ⚙️ Установка
```bash
git clone https://github.com/<your-username>/site-change-watcher.git
cd site-change-watcher
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## 🚀 Примеры
```bash
# Разовая проверка всей страницы
python -m src.main --url https://example.com

# Разовая проверка конкретного блока по CSS‑селектору
python -m src.main --url https://example.com --selector 'h1'

# Режим мониторинга раз в 60 секунд
python -m src.main --url https://example.com --watch --interval 60

# С уведомлениями в Telegram, когда что‑то изменилось
export TELEGRAM_BOT_TOKEN=xxx
export TELEGRAM_CHAT_ID=xxx
python -m src.main --url https://example.com --watch --interval 60
```

## 📄 Хранение состояния
Для каждого URL создаётся файл хэша в папке `.state/`, чтобы понять, поменялось ли содержимое.

## 🔧 Аргументы
```
--url         (обяз.) Страница для мониторинга
--selector    CSS‑селектор, чтобы следить только за частью страницы
--watch       Включить режим мониторинга
--interval    Интервал проверки в секундах (по умолчанию 60)
--show-html   Показать извлечённый HTML‑фрагмент перед сравнением
```

## 🧩 Зависимости
- requests
- beautifulsoup4
- python-dotenv (для Telegram оповещений)

## 📣 Telegram (опционально)
Задайте переменные окружения:
```
TELEGRAM_BOT_TOKEN=123:abc
TELEGRAM_CHAT_ID=123456789
```
Бот пришлёт уведомление «Изменения обнаружены» с URL и временем.

## 📝 Лицензия
MIT
