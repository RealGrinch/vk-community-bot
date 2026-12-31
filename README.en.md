# VK community bot: FAQ replies and lead capture

[Русский](README.md) · **English**

[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/) [![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE) [![CI](https://github.com/RealGrinch/vk-community-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/RealGrinch/vk-community-bot/actions/workflows/ci.yml)

Demo project with sample data. I can adapt it to your workflow.

An asynchronous bot for a VK (VKontakte) community, built with [vkbottle](https://github.com/vkbottle/vkbottle) and the community Long Poll API. It is aimed at a studio, clinic, or online school: it answers frequent questions without waiting for a manager, collects a name, phone, service, and comment, stores the lead in SQLite, and notifies admins immediately. The copy in this repository is written around the fictional studio Lumen Studio; texts, FAQ topics, and the service list can be replaced for another niche.

```mermaid
flowchart TD
    A[User writes to the community] --> B{Anti-flood}
    B -->|limit exceeded| C[Ask to wait]
    B -->|allowed| D{Admin /stats or /export?}
    D -->|yes, admin| E[Stats or CSV export]
    D -->|yes, not admin| F[Reject command]
    D -->|no| G{Start, menu, help, or cancel?}
    G -->|yes| H[Welcome, help, or reset form]
    G -->|no| I{Lead form in progress?}
    I -->|yes| J[Validate current step]
    J -->|invalid| K[Repeat the same step]
    J -->|valid| L{Last step confirmed?}
    L -->|no| M[Ask the next field]
    L -->|yes| N[Save lead in SQLite]
    N --> O[Notify admins]
    O --> P[Confirm to the user]
    I -->|no| Q{FAQ keyword or menu topic?}
    Q -->|yes| R[Send FAQ answer]
    Q -->|no| S[Show menu hint]
```

## Features

- Welcome message and a persistent menu on start, community join, and permission to message the community
- FAQ replies by keywords and buttons: prices, timelines, portfolio, contacts, services, payment
- Step-by-step lead form: name → phone → service → comment → confirmation
- Name and Russian phone checks, with the number normalized to `+7 (XXX) XXX-XX-XX`
- New-lead notifications to VK user ids from config
- SQLite through `aiosqlite`: users, message counts, leads
- Admin commands `/stats` and `/export` (CSV; a text preview if the file upload fails)
- Sliding-window anti-flood
- Logs to stdout and an optional rotating file
- Configuration through `pydantic-settings` and `.env`
- Docker image and Compose file
- Pytest suite with no network calls, Ruff, and CI on Python 3.11 and 3.12

## Quick start

Requires Python 3.11+ or Docker.

```bash
git clone https://github.com/RealGrinch/vk-community-bot.git
cd vk-community-bot
python -m venv .venv
```

Activate the environment:

```bash
# Linux / macOS
source .venv/bin/activate
```

```bat
REM Windows
.venv\Scripts\activate
```

Install runtime dependencies and start the bot:

```bash
pip install .
cp .env.example .env
```

On Windows: `copy .env.example .env`. Set `VK_GROUP_TOKEN` and `ADMIN_IDS` in `.env`, then:

```bash
python -m vk_community_bot
```

The first launch creates `data/bot.db`. Logs go to stdout and `logs/bot.log`.

### Docker

```bash
cp .env.example .env
docker compose up --build
```

Compose mounts `./data` and `./logs`, so SQLite and logs survive restarts.

### Development and tests

```bash
pip install -e ".[dev]"
ruff check .
ruff format --check .
pytest
```

## Usage example

1. The user writes to the community or taps **Оставить заявку**.
2. The bot asks for a name and rejects digits or very short values.
3. The bot asks for a Russian phone number.
4. The user picks a service: **Сайт**, **Дизайн**, **Реклама**, or **Консультация**.
5. The user adds a comment or taps **Пропустить**.
6. The user confirms the summary with **Отправить**.
7. The lead is stored, admins receive a message, and the user sees a confirmation.

An admin can request `/stats` or export leads with `/export`. Questions such as “цены” or “контакты” get a FAQ answer.

## Configuration

Copy `.env.example` to `.env`. The template contains placeholders only; `.env` is gitignored.

| Variable | Purpose |
| --- | --- |
| `VK_GROUP_TOKEN` | Community token with the `messages` permission |
| `VK_GROUP_ID` | Numeric community id without the minus sign; used in logs |
| `ADMIN_IDS` | Comma-separated VK user ids of admins |
| `DATABASE_PATH` | SQLite path, default `data/bot.db` |
| `LOG_LEVEL` | `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL` |
| `LOG_FILE` | Log file path; an empty value disables file logging |
| `FLOOD_MAX_MESSAGES` | Per-user message limit inside the window |
| `FLOOD_WINDOW_SECONDS` | Anti-flood window length in seconds |
| `COMMUNITY_NAME` | Community name in the welcome message and FAQ |

To receive community events:

1. Enable community messages: **Manage → Messages → Community messages**.
2. Create an access token with the **messages** permission and put it in `VK_GROUP_TOKEN`.
3. Enable Long Poll API and set the API version to **5.199**.
4. Enable the `message_new`, `message_allow`, and `group_join` events.
5. Each admin in `ADMIN_IDS` must send at least one message to the community, otherwise VK will refuse the notification.

## Contacts

**Anton Rogachev (Grinch)** · Hire me: [Telegram @The_RealGrinch](https://t.me/The_RealGrinch) · [Email](mailto:antoxa.rogachev@gmail.com)
