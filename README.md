# VK Community Bot

![CI](https://github.com/TonyGrey13/vk-community-bot/actions/workflows/ci.yml/badge.svg)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![License](https://img.shields.io/badge/license-MIT-green)
![vkbottle](https://img.shields.io/badge/vkbottle-4.x-informational)

> **Demo project.** This repository is a portfolio sample, not a production service for a real business. Copy, prices, contacts, and the fictional studio **Lumen Studio** exist only to show a complete community-bot flow.

**Author:** Anton Rogachev, Python developer, available for freelance, contact antoxa.rogachev@gmail.com

An asynchronous bot for a VK (VKontakte) community. It greets visitors, answers frequent questions, collects qualified leads through a step-by-step form, stores them in SQLite, and notifies admins. Built with [vkbottle](https://github.com/vkbottle/vkbottle) and the community Long Poll API.

## Business value

A community inbox is often the first sales channel for a local studio, clinic, or online school. This bot:

- answers repetitive questions without waiting for a manager;
- captures name, phone, service, and a short brief while intent is high;
- delivers each new lead to admins immediately;
- keeps a local history that can be exported to CSV for a CRM or spreadsheet;
- protects the community from message floods.

The same skeleton can be adapted to another niche by changing texts, FAQ topics, and the service list.

## Features

- Welcome message and a persistent main-menu keyboard
- FAQ auto-replies by keywords (`prices`, `timelines`, `portfolio`, `contacts`, `services`, `payment`)
- Step-by-step lead form with FSM states: name → phone (validated) → service → comment → confirmation
- New-lead notifications to VK user ids from config
- SQLite storage through `aiosqlite`
- Admin commands: `/stats`, `/export` (CSV)
- Sliding-window anti-flood
- Structured logging to stdout and an optional rotating file
- Configuration via `pydantic-settings` and `.env`
- Docker image and Compose file
- Pytest suite with no network calls, Ruff, and GitHub Actions CI

## Dialog flow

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

Typical lead path:

1. User taps **Оставить заявку**.
2. Bot asks for a name and rejects digits or very short values.
3. Bot asks for a Russian phone number and normalizes it to `+7 (XXX) XXX-XX-XX`.
4. User picks a service from the keyboard.
5. User adds a comment or taps **Пропустить**.
6. User confirms the summary.
7. The lead is stored, admins receive a message, and the user sees a confirmation.

## Create a community token and enable Long Poll

1. Create a VK community or open a test community you administer.
2. Enable community messages: **Manage → Messages → Community messages**.
3. Create an access token: **Manage → Work with API → Access tokens → Create token**. Grant the **messages** permission. Copy the token into `.env` as `VK_GROUP_TOKEN`. Do not commit the token.
4. Enable Long Poll: **Manage → Work with API → Long Poll API**. Turn it on and set the API version to **5.199**.
5. In Long Poll event types, enable at least:
   - incoming messages (`message_new`);
   - permission to message the community (`message_allow`);
   - community join (`group_join`).
6. Put your numeric user id into `ADMIN_IDS`. Each admin must send at least one message to the community, otherwise VK will refuse the notification.
7. Optional: set `VK_GROUP_ID` to the community id without the minus sign.

## Setup

Requirements: Python 3.11+ or Docker.

```bash
git clone https://github.com/TonyGrey13/vk-community-bot.git
cd vk-community-bot
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

Edit `.env`:

```dotenv
VK_GROUP_TOKEN=vk1.a.replace_with_community_token
VK_GROUP_ID=123456789
ADMIN_IDS=111111111,222222222
DATABASE_PATH=data/bot.db
LOG_LEVEL=INFO
LOG_FILE=logs/bot.log
FLOOD_MAX_MESSAGES=6
FLOOD_WINDOW_SECONDS=10
COMMUNITY_NAME=Lumen Studio
```

`.env.example` contains placeholders only. Real secrets stay in `.env`, which is gitignored.

## Run locally

```bash
python -m vk_community_bot
```

The process starts Long Poll, creates `data/bot.db` on first launch, and writes logs to stdout and `logs/bot.log`.

Useful checks:

```bash
ruff check .
ruff format --check .
pytest
```

## Run with Docker

```bash
cp .env.example .env
# fill in VK_GROUP_TOKEN and ADMIN_IDS
docker compose up --build
```

Compose mounts `./data` and `./logs` into the container so SQLite and logs survive restarts.

## Project structure

```text
.
├── .github/workflows/ci.yml   # Ruff + pytest on Python 3.11 and 3.12
├── src/vk_community_bot/
│   ├── app.py                 # Bot factory, middleware, lifecycle
│   ├── config.py              # pydantic-settings
│   ├── handlers/              # start, FAQ, lead FSM, admin, fallback
│   ├── keyboards/             # main menu and lead-form keyboards
│   ├── services/              # FAQ, anti-flood, CSV export, admin notify
│   ├── states/                # lead-form FSM states
│   ├── storage/               # aiosqlite database and repositories
│   ├── validators/            # name, phone, service, comment
│   ├── texts.py               # user-facing copy
│   └── __main__.py            # python -m vk_community_bot
├── tests/                     # validators, storage, CSV export, no network
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
└── LICENSE
```

## License

MIT © 2026 Anton Rogachev

---

# VK Community Bot — описание на русском

> **Демонстрационный проект.** Репозиторий сделан для портфолио и не является продакшен-сервисом реального бизнеса. Тексты, цены, контакты и вымышленная студия **Lumen Studio** нужны только чтобы показать полный сценарий бота сообщества.

**Автор:** Anton Rogachev, Python developer, available for freelance, contact antoxa.rogachev@gmail.com

Асинхронный бот для сообщества ВКонтакте. Он приветствует посетителей, отвечает на частые вопросы, собирает заявки пошаговой анкетой, сохраняет их в SQLite и уведомляет администраторов. Стек: [vkbottle](https://github.com/vkbottle/vkbottle) и Long Poll API сообщества.

## Польза для бизнеса

Входящие сообщения сообщества часто становятся первым каналом продаж для студии, клиники или онлайн-школы. Бот:

- закрывает типовые вопросы без ожидания менеджера;
- фиксирует имя, телефон, услугу и короткий бриф, пока у человека есть интерес;
- сразу передаёт новую заявку администраторам;
- хранит историю локально и выгружает её в CSV для таблицы или CRM;
- ограничивает поток однотипных сообщений.

Тот же каркас можно адаптировать под другую нишу: достаточно заменить тексты, темы FAQ и список услуг.

## Возможности

- Приветствие и постоянная клавиатура главного меню
- Автоответы FAQ по ключевым словам (цены, сроки, портфолио, контакты, услуги, оплата)
- Пошаговая заявка на FSM: имя → телефон с проверкой → услуга → комментарий → подтверждение
- Уведомление о новой заявке на VK id администраторов из конфига
- Хранение в SQLite через `aiosqlite`
- Команды администратора: `/stats`, `/export` (CSV)
- Антифлуд со скользящим окном
- Логирование в stdout и опциональный rotating-файл
- Конфигурация через `pydantic-settings` и `.env`
- Docker-образ и Compose
- Тесты pytest без сетевых вызовов, Ruff и CI на GitHub Actions

## Сценарий диалога

```mermaid
flowchart TD
    A[Пользователь пишет в сообщество] --> B{Антифлуд}
    B -->|лимит превышен| C[Просьба подождать]
    B -->|сообщение принято| D{Команда /stats или /export?}
    D -->|да, администратор| E[Статистика или CSV]
    D -->|да, не администратор| F[Отказ]
    D -->|нет| G{Старт, меню, помощь или отмена?}
    G -->|да| H[Приветствие, справка или сброс анкеты]
    G -->|нет| I{Анкета уже заполняется?}
    I -->|да| J[Проверка текущего шага]
    J -->|ошибка| K[Повторить тот же шаг]
    J -->|успех| L{Заявка подтверждена?}
    L -->|нет| M[Спросить следующее поле]
    L -->|да| N[Сохранить заявку в SQLite]
    N --> O[Уведомить администраторов]
    O --> P[Подтвердить пользователю]
    I -->|нет| Q{Ключевое слово FAQ или пункт меню?}
    Q -->|да| R[Отправить ответ FAQ]
    Q -->|нет| S[Подсказать меню]
```

Типичный путь заявки:

1. Пользователь нажимает **Оставить заявку**.
2. Бот спрашивает имя и отклоняет цифры или слишком короткие значения.
3. Бот спрашивает российский номер и приводит его к виду `+7 (XXX) XXX-XX-XX`.
4. Пользователь выбирает услугу кнопкой.
5. Пользователь пишет комментарий или нажимает **Пропустить**.
6. Пользователь подтверждает сводку.
7. Заявка сохраняется, администраторы получают сообщение, пользователь видит подтверждение.

## Как создать токен сообщества и включить Long Poll

1. Создайте сообщество VK или откройте тестовое сообщество, которым вы управляете.
2. Включите сообщения сообщества: **Управление → Сообщения → Сообщения сообщества**.
3. Создайте ключ доступа: **Управление → Работа с API → Ключи доступа → Создать ключ**. Выдайте право **messages**. Скопируйте токен в `.env` как `VK_GROUP_TOKEN`. Не коммитьте токен.
4. Включите Long Poll: **Управление → Работа с API → Long Poll API**. Включите сервер и выберите версию API **5.199**.
5. В типах событий Long Poll включите как минимум:
   - входящие сообщения (`message_new`);
   - разрешение писать сообществу (`message_allow`);
   - вступление в сообщество (`group_join`).
6. Укажите свой числовой user id в `ADMIN_IDS`. Каждый администратор должен хотя бы раз написать сообществу, иначе VK не доставит уведомление.
7. По желанию укажите `VK_GROUP_ID` — id сообщества без знака минус.

## Установка

Нужны Python 3.11+ или Docker.

```bash
git clone https://github.com/TonyGrey13/vk-community-bot.git
cd vk-community-bot
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

Заполните `.env`:

```dotenv
VK_GROUP_TOKEN=vk1.a.replace_with_community_token
VK_GROUP_ID=123456789
ADMIN_IDS=111111111,222222222
DATABASE_PATH=data/bot.db
LOG_LEVEL=INFO
LOG_FILE=logs/bot.log
FLOOD_MAX_MESSAGES=6
FLOOD_WINDOW_SECONDS=10
COMMUNITY_NAME=Lumen Studio
```

В `.env.example` только шаблоны. Настоящие секреты хранятся в `.env`, этот файл в `.gitignore`.

## Запуск локально

```bash
python -m vk_community_bot
```

Процесс запускает Long Poll, при первом старте создаёт `data/bot.db` и пишет логи в stdout и `logs/bot.log`.

Проверки:

```bash
ruff check .
ruff format --check .
pytest
```

## Запуск в Docker

```bash
cp .env.example .env
# укажите VK_GROUP_TOKEN и ADMIN_IDS
docker compose up --build
```

Compose монтирует `./data` и `./logs` в контейнер, поэтому SQLite и логи сохраняются после перезапуска.

## Структура проекта

```text
.
├── .github/workflows/ci.yml   # Ruff + pytest на Python 3.11 и 3.12
├── src/vk_community_bot/
│   ├── app.py                 # Сборка бота, middleware, жизненный цикл
│   ├── config.py              # pydantic-settings
│   ├── handlers/              # старт, FAQ, FSM заявки, админка, fallback
│   ├── keyboards/             # меню и клавиатуры анкеты
│   ├── services/              # FAQ, антифлуд, CSV, уведомления админам
│   ├── states/                # состояния FSM анкеты
│   ├── storage/               # база aiosqlite и репозитории
│   ├── validators/            # имя, телефон, услуга, комментарий
│   ├── texts.py               # тексты для пользователя
│   └── __main__.py            # python -m vk_community_bot
├── tests/                     # валидаторы, хранилище, CSV, без сети
├── .env.example
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
└── LICENSE
```

## Лицензия

MIT © 2026 Anton Rogachev
