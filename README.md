# Parfume

Каталог парфюмерии для браузера и Telegram Mini App. Поддерживает поиск на русском и латинице, фильтры по нотам и брендам, сравнение ароматов, избранное, личную коллекцию и дневник.

## Запуск в Windows

Понадобятся Python 3.12 и Node.js 22 с npm. В PowerShell из корня проекта установите зависимости и соберите интерфейс.

```powershell
py -3.12 -m venv backend\.venv
.\backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
```

Поместите свою совместимую базу SQLite в `backend/data/perfumes.sqlite`. Затем выполните команду из корня проекта.

```powershell
.\start.cmd
```

Откройте [каталог](http://127.0.0.1:8000/) или [проверьте состояние API](http://127.0.0.1:8000/api/health). Остановить сервер можно сочетанием Ctrl+C.

### Запуск с пустой базой

Следующая команда создаст таблицы при первом старте. При наличии рабочей базы приложение откроет её.

```powershell
cd backend
.\.venv\Scripts\python.exe -B -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Схема SQLite находится в [db.py](backend/app/db.py). Каталог и данные пользователей хранятся в одной базе. Рабочая база, персональные записи и резервные копии исключены из Git.

## Разработка

Сервер использует FastAPI и SQLite. Интерфейс написан на React и TypeScript. Для разработки запустите сервер и в отдельном терминале из корня проекта выполните `npm.cmd --prefix frontend run dev`. Vite перенаправляет запросы `/api` на порт 8000. После изменения интерфейса заново выполните `npm.cmd --prefix frontend run build` для запуска через `start.cmd`.

## Telegram

Локальный режим рассчитан на одного пользователя на своём компьютере. Для Telegram задайте серверу `PERFUME_AUTH_MODE=telegram` и `TELEGRAM_BOT_TOKEN` через переменные окружения. В BotFather укажите публичный HTTPS-адрес приложения для кнопки меню. При запуске через Telegram сервер проверяет подпись данных Mini App.

## Данные и изображения

Изображения флаконов загружаются с сервера Fragrantica по ID аромата. Для рейтингов, описаний и изображений учитывайте условия их источников. См. [сведения о сторонних материалах](THIRD_PARTY_NOTICES.txt).
