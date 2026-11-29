<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/banner-light.svg">
  <img src="assets/banner-dark.svg" alt="CargoGuard banner">
</picture>

# CargoGuard

[English](#en) · [Русский](#ru)

</div>

---
<a id="en"></a>
A C2C parcel integrity inspection, anti-fraud, and escrow workflow system designed for 5Post pickup points. Currently under active development: the modular browser frontend works standalone on `localStorage`, while the Python REST API backend directory is scaffolded to the documented contract.

<!-- TODO: добавить скриншот рабочего стола контролёра, бухгалтерии и журнала операций -->

### Features

- **Role-based workspace (`controller`, `accounting`, `admin`)**: dynamically switches accessible tabs, permissions, and active employee metadata.
- **Controller inspection desk**: supports both outbound dispatch (`warehouse_send`) and pickup-point return checks (`warehouse_return`) across three weight categories (`0–3 kg`, `3–20 kg`, `20+ kg`).
- **Simulated AI QR scan & mandatory checklist**: locks approval until QR scanning finishes and all three inspection steps are checked, while keeping defect/substitution rejection unlocked after scan.
- **Accounting & escrow module**: creates new orders with fund freeze, previews and deducts platform commission (default `3%`, `97%` seller payout), settles completed pickups (`deal_closed`), or routes refusals to return inspection.
- **Admin panel & audit log**: configures commission rate (`0–25%`) and weight tariffs, displays staff access table, deletes orders/logs (read-only audit log for non-admin roles), and resets demo data.
- **Light / dark UI theme**: persisted in `localStorage` (`cargoguard_5post_theme_v1`).

### Architecture & Tech Stack

- **Frontend**: `HTML5`, `CSS3` (custom properties, responsive layout, animations), `Vanilla JavaScript` loaded in dependency order so `frontend/index.html` runs directly over `file://` without a build step.
- **Persistence & API integration**: uses `StorageService` (`localStorage`) by default; on startup, `ApiService` probes `GET http://127.0.0.1:8000/api/state` and switches to live API calls when the backend is available.
- **Backend contract (`backend/README.md`)**: defines `GET /api/state`, `POST /api/orders`, `POST /api/orders/:id/inspect`, `POST /api/orders/:id/complete`, `POST /api/orders/:id/return`, `POST /api/admin/settings`, `DELETE /api/orders/:id`, and `DELETE /api/logs/:id` (implementation in `backend/database/`, `backend/models/`, `backend/routes/` is pending).

### Running Locally

1. Clone the repository:
   ```bash
   git clone https://github.com/mopspashka/CargoGuard.git
   cd CargoGuard
   ```
2. Open `frontend/index.html` directly in any modern browser, or serve `frontend/` over HTTP:
   ```bash
   python -m http.server 8080 --directory frontend
   ```
   Then open `http://localhost:8080`.

---
<a id="ru"></a>
Информационная система контроля целостности посылок, антифрода и эскроу-расчётов для C2C-доставок через сеть ПВЗ 5Post. Проект в активной разработке: модульный веб-фронтенд полностью работает автономно на `localStorage`, а серверная часть описана в контракте REST API и подготовлена в виде каркаса каталогов.

<!-- TODO: добавить скриншот рабочего стола контролёра, бухгалтерии и журнала операций -->

### Что умеет

- **Ролевой доступ (`controller`, `accounting`, `admin`)**: переключает доступные вкладки, права и карточку текущего сотрудника.
- **Рабочий стол контролёра**: два потока проверки — обычная отправка (`warehouse_send`) и возврат из ПВЗ (`warehouse_return`) с делением на весовые группы (`0–3 кг`, `3–20 кг`, `20+ кг`), подсчётом выработки и журналом смены.
- **Симуляция ИИ-сканирования QR и обязательный чек-лист**: кнопка подтверждения разблокируется только после сканирования QR-кода и отметки всех трёх пунктов проверки; отклонение по браку или подмене доступно сразу после скана.
- **Бухгалтерия и эскроу-счета**: создание заказа с заморозкой суммы, автоматический расчёт комиссии 5Post (по умолчанию `3%`, продавцу — `97%`), закрытие сделки после выдачи (`deal_closed`) или перевод отказа в очередь возврата.
- **Админ-панель и журнал операций**: настройка процента комиссии (`0–25%`) и тарифов по весу, таблица сотрудников, удаление заказов и записей журнала (для остальных ролей журнал работает в режиме `ReadOnly`), сброс демо-данных.
- **Светлая и тёмная тема**: сохраняется в `localStorage` (`cargoguard_5post_theme_v1`).

### Стек и архитектура

- **Фронтенд**: `HTML5`, `CSS3` (`variables.css`, `base.css`, `layout.css`, `components.css`, `animations.css`), `Vanilla JavaScript` — скрипты подключаются в порядке зависимостей, поэтому приложение работает даже при открытии через `file://` без сборки.
- **Хранение и API**: по умолчанию данные хранятся в `StorageService` (`localStorage`); при запуске `ApiService` проверяет `GET http://127.0.0.1:8000/api/state` и при доступном сервере синхронизируется с ним.
- **Контракт бэкенда (`backend/README.md`)**: `GET /api/state`, `POST /api/orders`, `POST /api/orders/:id/inspect`, `POST /api/orders/:id/complete`, `POST /api/orders/:id/return`, `POST /api/admin/settings`, `DELETE /api/orders/:id`, `DELETE /api/logs/:id` (серверная логика в `backend/database/`, `backend/models/`, `backend/routes/` находится на этапе разработки).

### Запуск

1. Склонируйте репозиторий:
   ```bash
   git clone https://github.com/mopspashka/CargoGuard.git
   cd CargoGuard
   ```
2. Откройте `frontend/index.html` напрямую в браузере или поднимите локальный сервер из каталога `frontend/`:
   ```bash
   python -m http.server 8080 --directory frontend
   ```
   После этого откройте `http://localhost:8080`.
