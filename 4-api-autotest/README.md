# API автотесты для приложения пиццы

Автотесты на pytest + requests + allure-pytest для REST API учебного приложения

[Приложение](https://github.com/NZRV-88/TestProject)

Эндпоинты `/orders`: создание, получение, список, смена статуса, отмена и удаление

Проверчются коды статусов, структура ответов, бизнес правила (расчёт цены, зона доставки по индексу, переходы статусов, идемпотентность отмены), граничные значения (qty, длины строк, длина причины отмены)

## Подготовка

1. Запустить приложение пиццы (есть docker compose). API будет на `http://localhost:8080`
2. Создать venv и поставить зависимости:

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Запуск тестов

Настройки берутся из `pytest.ini`

```
pytest                 # все тесты
pytest -m smoke        # только smoke
```

Если приложение поднято не на localhost:8080:

```
BASE_URL=http://host:port pytest
```

## Найденные дефекты

Тесты написаны на корректное поведение API, поэтому дефекты видны в отчёте как failed. Сейчас их 4:

1. Невалидный JSON в теле `POST /orders` возвращает 500 вместо 400
2. `PATCH /orders/{id}/status` с `status: null` возвращает 500 вместо 400
3. `items[].name` длиной больше 120 символов: 500 вместо 400. Приложение не чекает длину, запрос падает на уровне БД (`VARCHAR(120)`)
4. Аналогично для `address.city` длиной больше 100 (`VARCHAR(100)`).

## Allure

Результаты прогона складываются в `allure-results/`

Интерактивный отчёт (c [Allure CLI](https://allurereport.org/docs/install/)):

```
allure serve allure-results
```

Скриншот отчёта: [allure-report.png](allure-report.png)
