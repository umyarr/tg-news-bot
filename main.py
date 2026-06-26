import os
import sys
import logging
from datetime import datetime, timedelta, timezone

import feedparser
import requests
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODEL = "llama-3.3-70b-versatile"

RSS_FEEDS = [
    "https://tass.ru/rss/v2.xml",
    "https://ria.ru/export/rss2/archive/index.xml",
    "https://lenta.ru/rss/news",
    "https://rssexport.rbc.ru/rbcnews/news/30/full.rss",
]

HOURS_LOOKBACK = 24
MAX_HEADLINES = 60
HISTORY_FILE = os.path.join(os.path.dirname(__file__), "used_intros.txt")
HISTORY_LIMIT = 30

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
log = logging.getLogger("tg-news-bot")


def collect_headlines() -> list[dict]:
    cutoff = datetime.now(timezone.utc) - timedelta(hours=HOURS_LOOKBACK)
    items = []
    for feed_url in RSS_FEEDS:
        try:
            feed = feedparser.parse(feed_url)
        except Exception as e:
            log.warning(f"Не удалось загрузить {feed_url}: {e}")
            continue
        if feed.bozo and not feed.entries:
            log.warning(f"Лента не распарсилась: {feed_url}")
            continue
        source_name = feed.feed.get("title", feed_url)
        for entry in feed.entries:
            published = _parse_date(entry)
            if published and published < cutoff:
                continue
            title = entry.get("title", "").strip()
            summary = entry.get("summary", "").strip()
            if not title:
                continue
            items.append({
                "source": source_name,
                "title": title,
                "summary": summary[:300],
            })
    log.info(f"Собрано {len(items)} заголовков из {len(RSS_FEEDS)} лент")
    return items[:MAX_HEADLINES]


def _parse_date(entry):
    for field in ("published_parsed", "updated_parsed"):
        value = entry.get(field)
        if value:
            return datetime(*value[:6], tzinfo=timezone.utc)
    return None


def load_used_intros() -> list[str]:
    if not os.path.exists(HISTORY_FILE):
        return []
    with open(HISTORY_FILE, encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def save_intro(intro: str) -> None:
    intros = load_used_intros()
    intros.append(intro)
    intros = intros[-HISTORY_LIMIT:]
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(intros) + "\n")


def ask_groq(headlines: list[dict]) -> str:
    headlines_text = "\n".join(
        f"- [{item['source']}] {item['title']}" + (f" — {item['summary']}" if item['summary'] else "")
        for item in headlines
    )
    used_intros = load_used_intros()
    intros_block = ""
    if used_intros:
        intros_block = (
            "\n\nУЖЕ ИСПОЛЬЗОВАННЫЕ заходы — их нельзя повторять ни дословно, ни близко по смыслу:\n"
            + "\n".join(f"- {i}" for i in used_intros)
        )

    system_prompt = (
        "Ты — автор познавательного Telegram-дайджеста. Пишешь живо и по-человечески, "
        "без канцелярита и без предупреждений."
    )
    user_prompt = (
        f"Вот заголовки новостей за последние {HOURS_LOOKBACK} часов:\n\n{headlines_text}\n\n"
        "Выбери одно самое интересное событие и напиши пост по структуре:\n\n"
        "1. Первая строка — короткая фраза-зацепка с игрой слов на «ИИ» внутри обычного слова "
        '(например "внИИмание" — это просто пример, придумай совершенно другое).\n'
        "2. Пустая строка, затем 3-5 предложений о событии.\n"
        '3. Пустая строка, затем одна строка "Почему это важно: ...".\n\n'
        f"Без Markdown, без звёздочек, обычным текстом.{intros_block}"
    )
    resp = requests.post(
        GROQ_URL,
        headers={"Authorization": f"Bearer {GROQ_API_KEY}"},
        json={
            "model": GROQ_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.9,
        },
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()["choices"][0]["message"]["content"].strip()


def publish_to_telegram(text: str) -> None:
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    resp = requests.post(url, json={"chat_id": TELEGRAM_CHAT_ID, "text": text}, timeout=30)
    resp.raise_for_status()
    log.info("Пост опубликован в Telegram")


def main():
    missing = [k for k, v in {
        "GROQ_API_KEY": GROQ_API_KEY,
        "TELEGRAM_BOT_TOKEN": TELEGRAM_BOT_TOKEN,
        "TELEGRAM_CHAT_ID": TELEGRAM_CHAT_ID,
    }.items() if not v]
    if missing:
        log.error(f"Не заданы переменные: {missing}")
        sys.exit(1)

    log.info("Собираем новости...")
    headlines = collect_headlines()
    if not headlines:
        log.error("Нет заголовков, выходим.")
        sys.exit(1)

    log.info("Спрашиваем Groq (Llama 3.3 70B)...")
    text = ask_groq(headlines)

    first_line = text.split("\n")[0].strip()
    save_intro(first_line)

    log.info("Публикуем в Telegram...")
    publish_to_telegram("🤖 " + text)
    log.info("Готово.")


if __name__ == "__main__":
    main()
