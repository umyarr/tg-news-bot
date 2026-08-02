# tg-news-bot

🌐 [Русский](translations/ru/README.md) | [中文](translations/zh/README.md)

A Telegram bot that collects headlines from Russian RSS feeds, classifies them into six fixed themes using **Groq (Llama 3.3 70B)**, and publishes a daily theme count to a Telegram channel — every day at 10:11 Moscow time.

## How it works

1. Scrapes RSS feeds (TASS, RIA Novosti, Lenta.ru, RBC)
2. Takes only headlines from the previous calendar day in `Europe/Moscow`
3. Sends headlines to Llama 3.3 70B via Groq API in batches for classification into six fixed themes
4. Counts how many headlines fall into each theme, including zeros
5. Publishes a short daily summary with `🤖` and a one-line conclusion

## Stack

- Python 3.10+
- [Groq API](https://console.groq.com) — Llama 3.3 70B (free tier)
- feedparser — RSS parsing
- Telegram Bot API
- systemd timer — daily scheduling

## Themes

The bot always reports these six themes:

1. Боевые действия
2. Спорт
3. Кино
4. Видеоигры
5. Гуманитарные науки
6. Естественные науки

Headlines that do not fit these categories are skipped and do not appear in the final counts.

## Setup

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

### `.env` variables

| Variable | Description |
|---|---|
| `GROQ_API_KEY` | API key from [console.groq.com](https://console.groq.com) |
| `TELEGRAM_BOT_TOKEN` | Bot token from @BotFather |
| `TELEGRAM_CHAT_ID` | Channel username (`@channel`) or numeric ID |

## Deploy with systemd (VPS)

```bash
cp tg-news.service /etc/systemd/system/
cp tg-news.timer /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now tg-news.timer
systemctl list-timers | grep tg-news
```

The timer fires at **10:11 Europe/Moscow** regardless of VPS timezone.

## Customization

- **RSS sources** — edit `RSS_FEEDS` list in `main.py`
- **Posting time** — edit `OnCalendar` in `tg-news.timer`
- **Themes / classification rules** — edit `TOPICS` and `classify_headlines()` in `main.py`
- **Post format** — edit `format_post()` in `main.py`
- **Conclusion tone** — edit `build_conclusion()` in `main.py`
