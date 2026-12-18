# GUAPBot — Дедлайн-бот

Telegram-бот для студентов: сохранение работ, напоминания, управление дедлайнами, статистика загрузки и ежедневный дайджест.

## Быстрый запуск для демонстрации (Mac, без облака)

1. Создай новый Telegram-токен у @BotFather: /revoke для существующего бота или /newbot для отдельного тестового бота. Старый токен был опубликован в репозитории и считается скомпрометированным.
2. Распакуй архив и открой терминал в папке guapbot.
3. Выполни:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

В файле .env задай BOT_TOKEN. Оставь DATABASE_URL пустым, REQUIRE_POSTGRES=0, чтобы использовать локальную SQLite (данные сохранятся в data/bot.db).

```bash
python -m bot.check_db
python -m bot
```

Проверь бота в Telegram командами /start, /add, /list, /stats. Не запускай одновременно два экземпляра с одним токеном.

## Основной вариант — Railway + PostgreSQL

Создай новый PostgreSQL в том же Railway-проекте, где работает бот. В настройках сервиса **бота**, Variables, задай:

| Переменная | Значение |
|---|---|
| BOT_TOKEN | новый токен BotFather |
| DATABASE_URL | ссылка на DATABASE_URL сервиса PostgreSQL (Reference Variable; при имени сервиса Postgres — `${{Postgres.DATABASE_URL}}`) |
| REQUIRE_POSTGRES | 1 |
| DEFAULT_TZ | Europe/Moscow |

Если используешь внешнюю базу Neon, вставь прямую (не pooled) ссылку PostgreSQL с sslmode=require вместо ссылки Railway. Не публикуй пароль в Git.

Загрузи исправленные файлы в GitHub, затем запусти redeploy на Railway. Dockerfile сам устанавливает зависимости и запускает бот. Таблицы создаются при запуске. В логах ожидаются строки «БД: postgresql+asyncpg://...» и «Бот запущен».

REQUIRE_POSTGRES=1 не даст боту незаметно запуститься на эфемерной SQLite, если переменная DATABASE_URL отсутствует.

**Внимание:** новая база пустая. Если старые данные нужны, сначала сделай резервную копию и перенеси данные. Старую БД не удаляй до проверки новой.

## Локальный PostgreSQL через Docker Compose

Если установлен Docker Desktop, в .env заполни BOT_TOKEN и POSTGRES_PASSWORD (длинный случайный пароль из букв и цифр; можно сгенерировать командой `openssl rand -hex 24`).

```bash
docker compose up --build -d
docker compose logs -f bot
docker compose exec bot python -m bot.check_db
```

PostgreSQL не выставлен наружу, данные хранятся в томе pgdata. Команда `docker compose down` остановит сервисы и сохранит этот том. Не добавляй флаг -v, если нужно сохранить БД.

## Демонстрация

- /start — старт и главное меню.
- /add Лаба 5 по БД завтра в 18:00 — добавить.
- Курсовая по статистике через 3 дня — добавление обычной фразой.
- /list — показать работы.
- /stats — оценить загрузку.
- /done 1 — отметить выполненной.
- /undo — вернуть последнюю выполненную.
- /remind 24,6,1,0 — интервалы напоминаний.
- /digest 9 — час ежедневной сводки; /digest off — отключить.
- /tz Asia/Yekaterinburg — часовой пояс.
- /next — ближайшие дедлайны.
- /help — справка; /cancel — отмена текущего ввода.

## Тестирование

```bash
python -m pytest -q
```

Для прогона того же набора на PostgreSQL создай отдельную локальную БД guapbot_test и укажи GUAPBOT_TEST_DATABASE_URL (например, postgresql://user:password@127.0.0.1:5432/guapbot_test?sslmode=disable). Тесты очищают данные этой БД между сценариями, поэтому не используй производственную базу.

Отдельная проверка текущего подключения без отправки Telegram-сообщений:
```bash
python -m bot.check_db
```

## Архитектура

Aiogram 3, SQLAlchemy + asyncpg/aiosqlite, APScheduler; таблицы users и assignments. Время дедлайнов хранится в UTC, отображается в часовом поясе пользователя. Подключение задаётся через DATABASE_URL. Для облака предпочтительна прямая строка подключения PostgreSQL; для pooled URL отключаются оба уровня кеширования prepared statements.

Токены и пароли не включены в проект. Не коммить .env.
