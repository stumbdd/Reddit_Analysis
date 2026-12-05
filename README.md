# Reddit Analysis

Учебный проект: чтение комментариев Reddit из Parquet, проверка данных,
преобразование, загрузка в PostgreSQL, SQL-анализ и графики

## Структура

```text
Reddit_Analysis/
├── main.py
├── download_data.py
├── requirements.txt
├── .env.example
├── .gitignore
├── data/
│   ├── raw/
│   └── rejected/
└── src/
    ├── __init__.py
    ├── config.py
    ├── extract.py
    ├── validate.py
    ├── transform.py
    ├── load.py
    ├── analytics.py
    ├── visualize.py
    └── visualizations/
```

## Запуск

Открой терминал в папке `Reddit_Analysis`. Нужны Python 3.12+
и запущенный PostgreSQL. База должна существовать; таблицы создаст программа

Как включить проект:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe download_data.py
.\.venv\Scripts\python.exe main.py
```

Загрузчик берёт первый файл каждого сабреддита и пропускает готовые файлы
Прерванный файл скачивается заново при следующем запуске

`.env.example` нужно скопировать в `.env` и заполнить `DB_USER`, `DB_PASSWORD`, `DB_NAME`. 
`DB_HOST` и `DB_PORT` по умолчанию - `localhost` и `5432`

Отдельный запуск анализа/графиков по уже загруженной БД:

```powershell
.\.venv\Scripts\python.exe -m src.analytics
.\.venv\Scripts\python.exe -m src.visualize
```