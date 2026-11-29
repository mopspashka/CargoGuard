<div align="center">

<img src="frontend/assets/logo-5post.svg" alt="5Post × CargoGuard" width="144" />

<br />

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg">
  <img src="assets/banner-dark.svg" alt="CargoGuard banner">
</picture>

# CargoGuard (5Post)

[English](#en) · [Русский](#ru)

</div>

---
<a id="en"></a>
A collaborative C2C parcel integrity inspection, anti-fraud, and escrow workflow system for 5Post pickup points. Built as a two-part team project: **Frontend** by [mopspashka](https://github.com/mopspashka) and **Backend** by [Clawdovik](https://github.com/Clawdovik).

<!-- TODO: добавить скриншоты интерфейса контролёра, бухгалтерии, админ-панели и журнала операций -->

### Contributors & Branches

| Role | Author | Branch | Scope |
| :--- | :--- | :--- | :--- |
| **Frontend** | [mopspashka](https://github.com/mopspashka) | `frontend/ui` | Modular browser UI (`frontend/`), role switching, QR scan flow, escrow calculations, light/dark themes, `localStorage` standalone mode |
| **Backend** | [Clawdovik](https://github.com/Clawdovik) | `backend/mongo` | `FastAPI` + `MongoDB` (`pymongo`) REST API (`backend/`), server-side weight/commission rules, parcel photo upload validation (`0–3 kg`), `security` role integration, `pytest` rules suite |
| **Overview** | Shared | `main` | Repository entry point, documentation, and standalone frontend baseline |

### Key Features

- **Role-based workspace**:
  - **Controller (`controller`)**: inbound dispatch (`warehouse_send`) and pickup-point return checks (`warehouse_return`), weight groups (`0–3 kg`, `3–20 kg`, `20+ kg`), simulated AI QR scanning, mandatory 3-step checklist before approval, and shift output tracking.
  - **Accounting (`accounting`)**: order creation with fund freezing, automatic platform commission calculation (default `3%`, seller payout `97%`), deal completion (`deal_closed`), and customer refusal routing.
  - **Admin (`admin`)**: commission (`0–25%`) and weight tariff configuration, employee directory, order/log deletion, and demo reset.
  - **Audit & Security Log**: action history with `ReadOnly` access for operational roles (and dedicated `security` role view on `backend/mongo`).
- **Dual execution mode**:
  - **Standalone (`main` / `frontend/ui`)**: opens directly via `frontend/index.html` (`file://` compatible) and persists state in `localStorage`.
  - **Full-stack (`backend/mongo`)**: connects to the `FastAPI` + `MongoDB` server on `http://127.0.0.1:8000` with enforced `0–3 kg` inspection photo checks (`HTTP 409` without photo) and persisted collections (`cargoguard`).

### Tech Stack

- **Frontend (`frontend/ui`)**: `HTML5`, `CSS3` (light/dark CSS variables, responsive grids, animations), `Vanilla JavaScript` (`StorageService`, `ApiService`)
- **Backend (`backend/mongo`)**: `Python 3`, `FastAPI`, `Uvicorn`, `PyMongo` (`MongoDB`), `Pillow`, `pytest`, `httpx`

### Running Locally

#### 1. Frontend only (`frontend/ui` or `main`)

```bash
git clone https://github.com/mopspashka/CargoGuard.git
cd CargoGuard
git checkout frontend/ui
```

Open `frontend/index.html` directly in your browser, or run a local static server:

```bash
python -m http.server 8080 --directory frontend
```

#### 2. Full-stack stand with MongoDB (`backend/mongo`)

Requires **Python 3** and a running **MongoDB** service on `127.0.0.1:27017`.

```powershell
git checkout backend/mongo
cd backend
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Then open `http://127.0.0.1:8000/` (or double-click `запуск.bat` in the repository root on `backend/mongo`).

Run backend rule tests:

```powershell
cd backend
$env:MONGO_DB='cargoguard_test'
.\.venv\Scripts\python -m pytest -q
```

---
<a id="ru"></a>
Совместная информационная система контроля целостности посылок, антифрода и C2C-эскроу для сети пунктов выдачи 5Post. Проект разделён на две части: **фронтенд** сделал [mopspashka](https://github.com/mopspashka), **бэкенд** — [Clawdovik](https://github.com/Clawdovik).

<!-- TODO: добавить скриншоты интерфейса контролёра, бухгалтерии, админ-панели и журнала операций -->

### Контрибьюторы и ветки

| Часть | Автор | Ветка | Что входит |
| :--- | :--- | :--- | :--- |
| **Frontend** | [mopspashka](https://github.com/mopspashka) | `frontend/ui` | Модульный веб-интерфейс (`frontend/`), ролевая модель, поток сканирования QR, расчёт эскроу и 3% комиссии, светлая/тёмная тема, автономный режим на `localStorage` |
| **Backend** | [Clawdovik](https://github.com/Clawdovik) | `backend/mongo` | Сервер на `FastAPI` + `MongoDB` (`pymongo`) в `backend/`, серверный расчёт весовых групп и комиссии, обязательная фотофиксация для `0–3 кг`, роль службы безопасности (`security`), автотесты на `pytest` |
| **Обзор** | Общая | `main` | Точка входа в репозиторий, документация и базовая версия фронтенда |

### Основные возможности

- **Ролевой интерфейс**:
  - **Контролёр (`controller`)**: проверка обычной отправки (`warehouse_send`) и возвратов из ПВЗ (`warehouse_return`), весовые категории (`0–3`, `3–20`, `20+` кг), симуляция ИИ-скана QR, обязательный чек-лист из 3 пунктов и учёт выработки за смену.
  - **Бухгалтерия (`accounting`)**: создание заказа с заморозкой суммы, автоматический расчёт комиссии (по умолчанию `3%`, выплата продавцу `97%`), закрытие выдачи (`deal_closed`) или оформление отказа.
  - **Администратор (`admin`)**: настройка процента комиссии (`0–25%`) и тарифов по весу, список сотрудников, удаление записей и сброс демо-данных.
  - **Журнал операций**: история всех действий в режиме `ReadOnly` для рабочих ролей (на ветке `backend/mongo` добавлена отдельная роль `security`).
- **Два режима работы**:
  - **Автономный фронтенд (`main` / `frontend/ui`)**: открывается напрямую через `frontend/index.html` (работает по `file://`) и хранит состояние в `localStorage`.
  - **Полный стенд (`backend/mongo`)**: подключается к `FastAPI` + `MongoDB` на `http://127.0.0.1:8000`, проверяет наличие кадра для посылок `0–3 кг` (`HTTP 409` при отсутствии фото) и сохраняет заказы/логи в базу `cargoguard`.

### Стек

- **Фронтенд (`frontend/ui`)**: `HTML5`, `CSS3` (переменные тем, адаптивные сетки, анимации), `Vanilla JavaScript` (`StorageService`, `ApiService`)
- **Бэкенд (`backend/mongo`)**: `Python 3`, `FastAPI`, `Uvicorn`, `PyMongo` (`MongoDB`), `Pillow`, `pytest`, `httpx`

### Запуск

#### 1. Только фронтенд (`frontend/ui` или `main`)

```bash
git clone https://github.com/mopspashka/CargoGuard.git
cd CargoGuard
git checkout frontend/ui
```

Откройте `frontend/index.html` напрямую в браузере или запустите статический сервер:

```bash
python -m http.server 8080 --directory frontend
```

#### 2. Полный стенд с MongoDB (`backend/mongo`)

Требуются **Python 3** и запущенная служба **MongoDB** на `127.0.0.1:27017`.

```powershell
git checkout backend/mongo
cd backend
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

После запуска откройте `http://127.0.0.1:8000/` (на ветке `backend/mongo` также есть быстрый запуск через `запуск.bat` в корне репозитория).

Прогон тестов правил приёмки:

```powershell
cd backend
$env:MONGO_DB='cargoguard_test'
.\.venv\Scripts\python -m pytest -q
```
