# Движение Первых — школьное отделение (Django)

Одностраничный сайт с секциями «О нас» и «Новости» (из VK), плюс внешняя ссылка на «Вжухман».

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

Миграции и админ:

```bash
python manage.py migrate
python manage.py createsuperuser
```

Запуск:

```bash
python manage.py runserver
```

Админка: `http://127.0.0.1:8000/admin/`

Если вы создали обычного пользователя (не суперюзера), в админку он не войдёт. Для входа нужен пользователь с правами `is_staff=true` (обычно это суперпользователь).

Проверка/создание суперпользователя:

```bash
python manage.py createsuperuser
```

Если пользователь уже создан, выставьте права через админку (вкладка Users) или через shell:

```bash
python manage.py shell
```

```python
from django.contrib.auth import get_user_model
User = get_user_model()
u = User.objects.get(username="ВАШ_ЛОГИН")
u.is_staff = True
u.is_superuser = True
u.save()
```

## Импорт новостей из VK

1) Получите токен VK API и положите его в `.env` как `VK_ACCESS_TOKEN`.

Минимальный рабочий вариант для `wall.get` — сервисный токен (service token) от приложения VK.

Коротко по шагам:

- Создайте приложение VK в кабинете разработчика (тип можно выбрать любой, который выдаёт токен).
- Скопируйте сервисный ключ/токен приложения.
- Вставьте в `.env`:
  - `VK_ACCESS_TOKEN=...`
  - `VK_GROUP_DOMAIN=bpzbk`
  - `VK_IMPORT_START_DATE=2025-09-01`

2) Импортируйте посты начиная с `VK_IMPORT_START_DATE`:

```bash
python manage.py import_vk_news
```

Если новостей не видно на главной:
- Убедитесь, что импорт выполнился без ошибок.
- Проверьте, что в группе есть посты позже `2025-09-01` (иначе импорт вернёт пусто).
- Проверьте, что в админке записи VKNewsPost не скрыты (`is_published=true`).

Опции:

```bash
python manage.py import_vk_news --domain bpzbk --start-date 2025-09-01 --max-posts 200
```

## Webhook (VK Callback API) для новых постов

Если хочется, чтобы новости подтягивались “сразу после публикации”, вместо cron можно подключить Callback API у VK: VK будет присылать запрос на ваш сервер при событии `wall_post_new`, а Django будет сохранять пост в БД.

Что уже сделано в проекте:
- URL для вебхука: `POST /vk/callback/` (код: [vk_callback](file:///c:/Users/BeastMark/Desktop/shool_dviz_perv/main/views.py))
- Поддержка `confirmation` (первичная проверка сервера) и `wall_post_new`
- Проверка `secret` и (опционально) `group_id`

Настройка переменных окружения (в `.env`):
- `VK_CALLBACK_GROUP_ID=...` (число, id сообщества)
- `VK_CALLBACK_SECRET=...` (секретный ключ сервера в настройках Callback API)
- `VK_CALLBACK_CONFIRMATION=...` (строка подтверждения, выдаёт VK при добавлении сервера)

Настройка в VK (в админке сообщества):
- Откройте раздел API / Callback API
- Добавьте сервер и укажите URL: `https://ВАШ_ДОМЕН/vk/callback/`
- Включите событие `wall_post_new`
- Укажите “Секретный ключ” (должен совпадать с `VK_CALLBACK_SECRET`)
- При запросе подтверждения VK пришлёт `type=confirmation` — Django вернёт `VK_CALLBACK_CONFIRMATION`

Локальная проверка:
- Для локального `runserver` нужен публичный URL (например, через ngrok/cloudflared), чтобы VK мог достучаться.
- После того как VK подтвердит сервер, опубликуйте тестовый пост — он появится в админке в модели VKNewsPost.

## Продакшен-заметки

Статика:

```bash
python manage.py collectstatic
```

WSGI (пример):

```bash
gunicorn dviz_site.wsgi:application
```

Рекомендуемые переменные окружения для продакшена:

- `DJANGO_DEBUG=0`
- `DJANGO_SECRET_KEY=...`
- `DJANGO_ALLOWED_HOSTS=your.domain`
- `DATABASE_URL=postgres://...` (опционально)

## Cron (автообновление новостей)

Пример (Linux) — раз в 30 минут:

```cron
*/30 * * * * cd /path/to/shool_dviz_perv && /path/to/venv/bin/python manage.py import_vk_news >> /var/log/dviz_vk_import.log 2>&1
```

Если вы используете `.env`, добавьте экспорт переменных окружения в окружение cron (или используйте systemd timer / supervisor), либо храните переменные в окружении сервиса.
