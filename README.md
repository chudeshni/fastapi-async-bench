\# fastapi-async-bench



Экспериментальный стенд для сравнения стратегий выполнения CPU-bound эндпоинтов в FastAPI.



\## Проблема

В FastAPI принято писать `async def` для всех эндпоинтов. Но если внутри эндпоинта тяжёлые вычисления (хеширование пароля, сериализация, валидация), `async def` блокирует event loop: сервер перестаёт отвечать на другие запросы, включая health-check. В туториалах этот случай почти не разбирают — везде примеры I/O-bound (запрос к БД, внешнему API).



\## Что сравнивается

Три реализации одного и того же CPU-bound эндпоинта:

1\. `async def` + прямой вызов `cpu\_work()` — блокирует event loop.

2\. `def` + прямой вызов — FastAPI сам уводит в threadpool.

3\. `async def` + `loop.run\_in\_executor(ProcessPoolExecutor, cpu\_work)` — процесс, event loop свободен.



\## Метрики

\- total — общее время обработки 50 запросов.

\- RPS — запросов в секунду.

\- p50 — медиана времени ответа.

\- max — максимальное время ответа.

\- health p50 / health max — время ответа лёгкого `/health` во время нагрузки (показатель блокировки event loop).



\## Как запустить



\### 1. Установка

```powershell

python -m venv .venv

.\\.venv\\Scripts\\Activate.ps1

python -m pip install fastapi uvicorn httpx



