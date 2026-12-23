# Проектирование ВКР: текущие решения и доказательства

Это продолжение НИР в существующем репозитории `ozcnii/nir`. Исходный НИР и старые материалы находятся в [../thesis/](../thesis/); исходный текст не переписан под новые проектные решения.

## Текущее состояние

Последние сообщения руководителя в группе зафиксированы 23 декабря 2026 года: [выжимка и полный список действий](meetings/2026-12-23.md).
Предыдущий показ руководителю — 7 декабря 2026 года: [согласованный итог встречи](meetings/2026-12-07.md).
При продолжении сначала прочитать [текущее состояние и ближайшие шаги](WORKING-STATE.md)
и [передачу актуального отчёта](../thesis/nir/restructure/HANDOFF.md).

Действующие решения собраны в [DECISIONS.md](DECISIONS.md). Статус реализации
и результаты проверок описаны в [WORKING-STATE.md](WORKING-STATE.md).
Сайт работает в Compose, запуск и остановка сбора выполняются из терминала.
Состав проектирования приведён в [PLAN.md](PLAN.md).

| Область | Актуальные документы |
|---|---|
|Структура|[INDEPENDENT-STRUCTURE.md](INDEPENDENT-STRUCTURE.md)|
|БД и контракт|[DB-POINT2-VERIFIED-DRAFT.md](DB-POINT2-VERIFIED-DRAFT.md)|
|Сопоставление|[MATCHING-PROPOSAL.md](MATCHING-PROPOSAL.md), [комнаты](ROOM-MATCHING-6.2-ACCEPTED.md), [дома](HOUSE-MATCHING-6.3-ACCEPTED.md)|
|Сбор|[нормализация](NORMALIZATION-4.2-PROPOSAL.md), [обход](COLLECTION-4.3-PROPOSAL.md)|
|Интерфейс|[сценарии](SCENARIOS-SCREENS-PROPOSAL.md), [JSON](JSON-5.5-CONTRACT-DETAILS.md)|
|Проверки источников|[POINT6-REMAINING-DESIGN.md](POINT6-REMAINING-DESIGN.md), [итог Домклик](evidence/field-audit/DOMCLICK64-REMAINING-CHECKS-COMPLETED.md)|
|Приемка/исследование|[7.1](ACCEPTANCE-7.1-PROPOSAL.md), [7.2](RESEARCH-DATASET-7.2-PROPOSAL.md), [7.3](RESEARCH-METRICS-7.3-PROPOSAL.md), [7.4](USER-TIME-STUDY-7.4-PROPOSAL.md)|
|Качество кода|[8.1 инструменты — принято](QUALITY-8.1-PROPOSAL.md), [8.2 профиль — принято](QUALITY-8.2-PROPOSAL.md), [8.3 кодинг/слои/тесты/агенты — принято](QUALITY-8.3-PROPOSAL.md), [8.4 проверки/hooks/CI — принято](QUALITY-8.4-PROPOSAL.md), [8.5 версии — принято](QUALITY-8.5-PROPOSAL.md)|
|Сводный проект|[9: актуальная сводка](CONSOLIDATED-DESIGN-9.md), [контейнерный профиль — принято](CONTAINER-PROFILE-PROPOSAL.md), [первый запуск/миграции/роли — принято](FIRST-LAUNCH-ROLES-PROPOSAL.md), [начальные данные — принято](INITIAL-DATA-PROPOSAL.md), [порты/пользователь/Chromium — принято](CONTAINER-RUNTIME-PROPOSAL.md), [остановка/ресурсы — принято](PROCESS-LIFECYCLE-PROPOSAL.md), [вывод сборщика](JOURNAL-STATE-RESTART-PROPOSAL.md), [итоговая сверка/комплект — принято](FINAL9-RECONCILIATION-PROPOSAL.md)|

В7.4 окончательно приняты4участника, без жесткого временного лимита и дополнительных людей. Фото приложения — толькоURL, без загрузки для анализа/хешей. Подробности определяются перечисленными спецификациями, а не устаревшими вариантами структуры/схемы.

## Публикация материалов

- ВGit сохраняются проектные документы, рецензии, нормативные источники и выбранные текстовые/JSON-доказательства.
- `requirements/disciplines-assessment-2023.pdf` хранится черезGitLFS из-за размера. Для полной локальной копии после клонирования нужны установленныйGitLFS и `git lfs pull`.
- Прежние аудио/расшифровки преподавателя, сырые журналы/сессии/HTML и диагностические снимки браузера сохраняются локально и исключены [правиламиGit](.gitignore). [LOCAL-ONLY.json](LOCAL-ONLY.json) содержит их перечень и SHA256, но не содержимое и не является резервной копией. По прямому разрешению владельца отдельно опубликованы [аудио, расшифровка и выжимка встречи 7 декабря 2026 года](meetings/2026-12-07.md); это исключение не распространяется на другие записи.
- Прежний локальный путь `/Users/qq/Documents/ssau/bachelor-thesis` сохранен как ссылка на эту папку; новые правки по нему попадают в этот же Git-репозиторий, второй рабочей копии нет.

## Работа агентов

[Доска и этапы](IMPLEMENTATION-TRACKER.md), [правила](../AGENTS.md),
[приёмка и ревью](../CONTRIBUTING.md).
