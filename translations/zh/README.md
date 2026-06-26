# tg-news-bot

🌐 [English](../../README.md) | [Русский](../ru/README.md)

一个 Telegram 机器人，每天**莫斯科时间 10:11** 自动抓取俄罗斯 RSS 新闻源，通过 **Groq（Llama 3.3 70B）** 选出最重要的新闻，并发布到 Telegram 频道。

## 工作原理

1. 抓取过去 24 小时内的 RSS 源（塔斯社、俄新社、Lenta.ru、RBC）
2. 通过 Groq API 将标题发送给 Llama 3.3 70B
3. 模型选取一条新闻，写一篇带趣味开场白的帖子，并说明其重要性
4. 通过 Bot API 发布到 Telegram 频道
5. 保存已用过的开场白，避免重复

## 技术栈

- Python 3.10+
- [Groq API](https://console.groq.com) — Llama 3.3 70B（免费套餐）
- feedparser — RSS 解析
- Telegram Bot API
- systemd timer — 定时调度

## 安装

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

### `.env` 变量

| 变量 | 说明 |
|---|---|
| `GROQ_API_KEY` | 来自 [console.groq.com](https://console.groq.com) 的 API 密钥 |
| `TELEGRAM_BOT_TOKEN` | 从 @BotFather 获取的机器人令牌 |
| `TELEGRAM_CHAT_ID` | 频道用户名（`@channel`）或数字 ID |

## VPS 部署（systemd）

```bash
cp tg-news.service /etc/systemd/system/
cp tg-news.timer /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now tg-news.timer
systemctl list-timers | grep tg-news
```

定时器在 **Europe/Moscow 10:11** 触发，与 VPS 时区无关。

## 自定义

- **RSS 源** — 修改 `main.py` 中的 `RSS_FEEDS` 列表
- **发布时间** — 修改 `tg-news.timer` 中的 `OnCalendar`
- **提示词 / 风格** — 修改 `main.py` 中的 `ask_groq()` 函数
- **开场白历史** — 自动维护于 `used_intros.txt`
