# tg-news-bot

🌐 [English](../../README.md) | [中文](../zh/README.md)

Telegram-бот, который каждый день в **10:11 по московскому времени** собирает заголовки из российских RSS-лент, выбирает главную новость с помощью **Groq (Llama 3.3 70B)** и публикует пост в Telegram-канал.

## Как работает

1. Парсит RSS-ленты (ТАСС, РИА Новости, Lenta.ru, РБК) за последние 24 часа
2. Отправляет заголовки в Llama 3.3 70B через Groq API
3. Модель выбирает одну новость, пишет пост с игрой слов на «ИИ» и объясняет почему это важно
4. Публикует в Telegram-канал через Bot API
5. Сохраняет использованные заходы, чтобы не повторяться

## Стек

- Python 3.10+
- [Groq API](https://console.groq.com) — Llama 3.3 70B (бесплатный тариф)
- feedparser — парсинг RSS
- Telegram Bot API
- systemd timer — расписание запуска

## Установка

```bash
git clone https://github.com/umyarr/tg-news-bot
cd tg-news-bot
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
nano .env
python3 main.py
```

### Переменные `.env`

| Переменная | Описание |
|---|---|
| `GROQ_API_KEY` | API ключ с [console.groq.com](https://console.groq.com) |
| `TELEGRAM_BOT_TOKEN` | Токен бота от @BotFather |
| `TELEGRAM_CHAT_ID` | Username канала (`@channel`) или числовой ID |

## Деплой на VPS (systemd)

```bash
cp tg-news.service /etc/systemd/system/
cp tg-news.timer /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now tg-news.timer
systemctl list-timers | grep tg-news
```

Таймер срабатывает в **10:11 по Europe/Moscow** независимо от часового пояса VPS.

## Кастомизация

- **Источники RSS** — список `RSS_FEEDS` в `main.py`
- **Время публикации** — `OnCalendar` в `tg-news.timer`
- **Промпт / тон** — функция `ask_groq()` в `main.py`
- **История заходов** — файл `used_intros.txt`, ведётся автоматически
