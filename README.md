# Движение Первых — школьное отделение (Django)

Django-сайт школьного отделения «Движение Первых»: главный баннер/блок «О нас», карточки, метрики и лента новостей из VK (с опциональным вебхуком VK Callback API).

![Homepage preview](static/readme-preview.svg)
![Project icon](static/favicon.svg)

## Что есть в проекте

- Главная страница с секциями:
  - Баннер (заголовок/подзаголовок + опциональная картинка)
  - Текстовый блок «О нас»
  - Сетка карточек и метрики (опционально)
  - Последние новости из VK (автоимпорт)
- Админка для управления контентом (SiteSettings, FeatureCard, StatMetric, VKNewsPost)
- Команда импорта новостей из VK (`import_vk_news`)
- Опциональный эндпоинт VK Callback API (`POST /vk/callback/`) для обновлений “почти сразу”
- По умолчанию SQLite; поддерживается `DATABASE_URL` для Postgres и других БД

## Требования

- Python 3.11+

## Быстрый старт (локально)

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Установка зависимостей:

```bash
pip install -r requirements.txt
```

Создайте `.env` на основе `.env.example`:

```bash
copy .env.example .env
```

Примените миграции и создайте администратора:

```bash
python manage.py migrate
python manage.py createsuperuser
```

Запуск сервера разработки:

```bash
python manage.py runserver
```

Админка: `http://127.0.0.1:8000/admin/`

## Админка (управление контентом)

Откройте `http://127.0.0.1:8000/admin/` и используйте эти модели:

- SiteSettings (“Настройки сайта / О нас”)
  - `title`: главный заголовок в баннере
  - `subtitle`: подзаголовок в баннере
  - `content`: текст «О нас» (поддерживает переносы строк)
  - `hero_image`: опциональная картинка баннера (загружается в `media/hero/`)
  - Разрешена только одна запись (`key="default"`). Создаётся автоматически миграциями.
- FeatureCard (“Карточки”)
  - Управляет сеткой информационных карточек
  - Сортировка через `order`, видимость через `is_active`
- StatMetric (“Метрики”)
  - Небольшой блок метрик (справа)
  - Сортировка через `order`, видимость через `is_active`
- VKNewsPost (“Новости VK”)
  - Импортированные посты из VK
  - Видимость на сайте через `is_published`

## Импорт новостей из VK

Укажите параметры VK в `.env`:

- `VK_ACCESS_TOKEN` (обычно достаточно service token для `wall.get`)
- `VK_GROUP_DOMAIN` (например, `bpzbk`)
- `VK_IMPORT_START_DATE` (например, `2025-09-01`)

Далее выполните:

```bash
python manage.py import_vk_news
```

Если новости не отображаются на главной:
- Убедитесь, что команда выполнилась без ошибок
- Убедитесь, что в группе есть посты позже `VK_IMPORT_START_DATE`
- Проверьте, что в админке у записей `VKNewsPost.is_published=true`

Дополнительные параметры:

```bash
python manage.py import_vk_news --domain bpzbk --start-date 2025-09-01 --max-posts 200
```

## VK Callback API (вебхук) для новых постов

Если нужно, чтобы новости подтягивались почти сразу после публикации (вместо cron) — можно подключить VK Callback API.

Уже реализовано:
- URL вебхука: `POST /vk/callback/` (см. [vk_callback](main/views.py))
- Поддержка `confirmation` и `wall_post_new`
- Проверка `secret` и (опционально) `group_id`

Переменные окружения в `.env`:
- `VK_CALLBACK_GROUP_ID` (числовой id сообщества)
- `VK_CALLBACK_SECRET` (секретный ключ сервера в настройках VK)
- `VK_CALLBACK_CONFIRMATION` (строка подтверждения сервера от VK)

Настройка в VK:
- Добавьте сервер: `https://YOUR_DOMAIN/vk/callback/`
- Включите событие `wall_post_new`
- Укажите “Секретный ключ”, совпадающий с `VK_CALLBACK_SECRET`

Локальная проверка:
- VK нужен публичный URL, чтобы достучаться до вашего компьютера (ngrok/cloudflared и т.п.)

## Продакшен-заметки

Статика:

```bash
python manage.py collectstatic
```

WSGI (пример):

```bash
gunicorn dviz_site.wsgi:application
```

Рекомендуемые переменные окружения:

- `DJANGO_DEBUG=0`
- `DJANGO_SECRET_KEY=...`
- `DJANGO_ALLOWED_HOSTS=your.domain`
- `DATABASE_URL=postgres://...` (опционально)

## Cron (автообновление новостей из VK)

Пример (Linux) — раз в 30 минут:

```cron
*/30 * * * * cd /path/to/shool_dviz_perv && /path/to/venv/bin/python manage.py import_vk_news >> /var/log/dviz_vk_import.log 2>&1
```

Если вы используете `.env`, убедитесь, что в окружении cron доступны нужные переменные (или используйте systemd/supervisor).
