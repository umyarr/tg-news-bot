# tg-news-bot

🌐 [Русский](translations/ru/README.md) | [中文](translations/zh/README.md)

A Telegram bot that collects headlines from Russian RSS feeds, picks the most important story using **Groq (Llama 3.3 70B)**, and publishes a daily post to a Telegram channel — every day at 10:11 Moscow time.

## How it works

1. Scrapes RSS feeds (TASS, RIA Novosti, Lenta.ru, RBC) for the last 24 hours
2. Sends headlines to Llama 3.3 70B via Groq API
3. The model picks one story, writes a post with a wordplay intro, and explains why it matters
4. Publishes to Telegram channel via Bot API
5. Saves used intros to avoid repetition across days

## Stack

- Python 3.10+
- [Groq API](https://console.groq.com) — Llama 3.3 70B (free tier)
- feedparser — RSS parsing
- Telegram Bot API
- systemd timer — daily scheduling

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
- **Prompt / tone** — edit `ask_groq()` in `main.py`
- **Intro history** — stored in `used_intros.txt`, auto-managed
