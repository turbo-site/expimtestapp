# AGENTS.md — руководство по разработке EXPIM ФинАналитика

Рабочая инструкция для разработчиков и ИИ-ассистентов по репозиторию **EXPIM** — прототипу модуля управленческой аналитики и товарного учёта для продаж на Ozon и Wildberries.

Перед внесением правок рекомендуется просмотреть документы в порядке: `AGENTS.md` → `SPEC.md` → `PLAN.md` → `docs/ARCHITECTURE.md`.

---

## 1. Назначение проекта

Репозиторий реализует первый этап внутренней информационной системы товарного бизнеса:
- архитектуру единого слоя данных и интеграций (`docs/ARCHITECTURE.md`, `docs/schema.sql`);
- интерактивный веб-прототип с разделением на SPA-клиент (Vue 3) и API-сервис (FastAPI + SQLite);
- инженерные ответы по масштабированию, интеграциям с Ozon/WB, качеству и дальнейшему развитию (`docs/ANSWERS.md`).

---

## 2. Технологический стек и принятые решения

| Слой | Инструменты | Обоснование |
|---|---|---|
| Frontend SPA | Vue 3 (Composition API), Pinia, Tailwind CSS v4, Vite 8 | Реактивный интерфейс со строгой декомпозицией на компоненты и единым store |
| Визуализации | Инлайновый SVG (P&L каскад, дневная динамика, кольцевая диаграмма, юнит-экономика SKU) | Нулевой вес внешних chart-пакетов, полный контроль стилей и интерактивности |
| Backend API | Python 3.14, FastAPI, Pydantic v2, Uvicorn (`127.0.0.1:8001`) | Чёткая валидация контракта, тонкие роутеры, простой локальный запуск |
| База данных | SQLite (`backend/data/expim.sqlite`), stdlib `sqlite3`, схема в `docs/schema.sql` | Локальная персистентность без внешних сервисов, прозрачный DDL |
| Тестирование | Vitest 5 (JS-сервисы) + pytest / TestClient (Python-сервисы и HTTP API) | Двойная страховка расчётов FIFO и отчётных метрик |
| Деньги и даты | Целые копейки (`*_kop`), даты `YYYY-MM-DD`, периоды `[from, to]` включительно | Исключение погрешностей `float` и однозначная сортировка по датам |

| Контейнеризация | Docker + Docker Compose (`docker/api.Dockerfile`, `docker/web.Dockerfile`, Nginx) | Запуск одной командой `docker compose up --build`, прокси `/api` и том под SQLite |

В рамках прототипа осознанно не добавляются ORM, авторизация и прямые вызовы API маркетплейсов.

---

## 3. Карта репозитория

```
AGENTS.md                            правила разработки и инварианты
SPEC.md                              спецификация данных, API, UI и эталонных цифр
PLAN.md                              этапы реализации и статусы задач
README.md                            быстрый старт и обзор возможностей
docker-compose.yml                   оркестрация сервисов api (FastAPI) и web (Nginx)
docker/                              api.Dockerfile, web.Dockerfile, nginx.conf
docs/
  ARCHITECTURE.md                    архитектура модуля, ER/Flowchart, интеграции
  ANSWERS.md                         эксплуатация, производительность, развитие
  schema.sql                         DDL базы данных SQLite
src/
  App.vue                            компоновка рабочей области (sidebar + витрины)
  stores/analyticsStore.js           Pinia-хранилище: домен, фильтры, UI-состояние
  constants/                         texts.js, expenses.js, marketplaces.js
  services/                          apiService, fifoService, reportService, moneyService,
                                     operationService, validationService
  data/seed.js                       эталонный набор демо-данных для фронтенд-тестов
  components/
    SidebarPanel.vue                 складывающаяся боковая панель навигации и фильтров
    WorkspaceBar.vue                 верхняя полоса контекста, чипсы фильтров, CTA
    KpiCards.vue                     bento-сводка ключевых и операционных показателей
    ProfitWaterfallChart.vue         P&L каскад с переключением на дневную динамику
    ExpenseDonutChart.vue            кольцевая диаграмма структуры расходов
    UnitEconomicsChart.vue           100% разложение цены SKU (FIFO / расходы / прибыль)
    MarketplaceCards.vue             карточки сравнения Ozon и Wildberries с фильтрацией
    StockPanel.vue                   складские остатки и прогресс списания партий FIFO
    ProductTable.vue                 сортируемая матрица SKU и внешние артикулы МП
    OperationsPanel.vue              журнал продаж/поступлений и формы ввода с превью
    SaleDrawer.vue                   инспектор конкретной продажи и слоёв FIFO
backend/
  app.py                             инициализация FastAPI, CORS, обработчик ошибок
  db.py                              соединение SQLite, PRAGMA foreign_keys, initDb
  seedData.py                        серверные эталонные демо-данные (ноябрь 2026)
  routes/includes/                   stateRoutes.py, operationRoutes.py
  services/                          fifoService, reportService, operationService,
                                     stateService, validationService, moneyService
  tests/                             test_fifo.py, test_reports.py, test_api.py
tests/
  fifo.test.js                       unit-тесты FIFO на фронтенде
  reports.test.js                    unit-тесты отчётов, фильтров и эталона
```

---

## 4. Команды разработки (macOS / Linux)

```bash
# Запуск в Docker (UI на :8080, API на :8001)
docker compose up --build

# Подготовка и запуск Python API локально (порт 8001)
python3 -m venv backend/.venv
backend/.venv/bin/pip install -r backend/requirements.txt
npm run api

# Запуск SPA-клиента (порт 5173 с proxy /api -> 127.0.0.1:8001)
npm install
npm run dev

# Автотесты и production-сборка
npm test
npm run test:api
npm run build
```

---

## 5. Конвенции кода и слои

- **Именование:** функции и методы в `camelCase` (`buildReports`, `recalculateFifo`, `addSale`), переменные и поля данных в `snake_case` (`unit_cost_kop`, `period_from`, `selected_marketplace`).
- **Разделение слоёв:**
  - роутеры в `backend/routes/includes/` остаются тонкими и делегируют работу в `backend/services/`;
  - компоненты Vue не содержат бизнес-формул: все агрегаты, доли и FIFO считаются в `src/services/` и отдаются через `analyticsStore`;
  - текстовые метки интерфейса вынесены в `src/constants/texts.js`.
- **Документирование функций:** краткое описание назначения, `@param` и `@returns` для сервисных функций и методов store.
- **Безопасность запросов:** в SQL используются только параметризованные подстановки `?`; доменные ошибки возвращаются как `{"detail": "..."}` с кодом `400` (валидация) или `409` (нехватка остатка).
- **Синхронность JS/Python сервисов:** изменения формул или фильтров в `reportService` / `fifoService` вносятся симметрично на обеих сторонах и закрепляются тестами.

---

## 6. Неизменные инварианты домена

1. **FIFO по товару:** партии списываются строго в порядке `(purchase_date, id)`. Остаток общий по внутреннему `product_id`, маркетплейс не делит партии.
2. **Атомарность пересчёта:** любая запись поступления или продажи пересобирает `fifo_consumptions` в рамках одной транзакции SQLite.
3. **Запрет отрицательного остатка:** при нехватке товара на дату продажи выбрасывается `InsufficientStockError` → HTTP `409`, транзакция откатывается.
4. **Целочисленная арифметика:** суммы хранятся и передаются в целых копейках (`*_kop`), округление до рублей и `%` выполняется только при форматировании.
5. **Семантика фильтров:** период `[period_from, period_to]` и фильтр `marketplace` ограничивают выборку продаж и связанных расходов; себестоимость этих продаж всегда рассчитывается по полной истории поступлений до даты продажи, а складской остаток фиксируется на `period_to`.
6. **Эталон демо-данных:** стартовые числа из `SPEC.md` §5 проверяются в `tests/reports.test.js` и `backend/tests/test_reports.py`.

---

## 7. Чек-лист проверки перед завершением задачи

- [ ] `npm test` (Vitest) проходит без ошибок.
- [ ] `npm run test:api` (pytest) проходит без ошибок.
- [ ] `npm run build` собирает production-бандл без предупреждений.
- [ ] Дашборд открывается в браузере без ошибок консоли, работают боковая панель фильтров, графики, карточки площадок, детализация продажи и добавление операций.
- [ ] Изменения отражены в `SPEC.md`, `PLAN.md` и `README.md` (если затронуты контракты или UI).
