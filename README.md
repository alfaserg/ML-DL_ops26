# ML-ops project 
Учебный проект по дисциплине ML/DL. Датасет Inside Airbnb курса АБД-26.

## Источники данных
**Endpoint**: https://storage.yandexcloud.net
**Доступ**: через boto3
**Бакет**: mlops26-course-bucket
**Файл**: path/data/train.csv

## Пример подключения
```python
import boto3
s3 = boto3.client(
    "s3",
    endpoint_url="https://storage.yandexcloud.net",
    aws_access_key_id="KEY_ID",
    aws_secret_access_key="ACCESS_KEY",
    region_name="ru-central1",
)
```

## Описание данных
Данные представляют из себя объявления с сайта Airbnb
Количество строк - 5724
Количество столбцов - 13 (`listing_id`, `snapshot_date`, `latitude`, `longitude`, `accommodates`, `bathrooms`, `bedrooms`, `beds`, `minimum_nights`, `neighbourhood_cleansed`, `property_type`, `room_type`, `price`)

## Структура проекта
```
ML-DL_ops26/
├── 01_read_data.ipynb
├── .gitignore
└── README.md
```

## Переменные окружения
```bash
set AWS_ACCESS_KEY_ID=KEY_ID
set AWS_SECRET_ACCESS_KEY=ACCESS_KEY
set AWS_DEFAULT_REGION=ru-central1
```

## Команды запуска
```bash
# 1. Окружение
conda create -n mlops26 python=3.10 -y
conda activate mlops26
# 2. Зависимости
pip install boto3
# 3. Запуск
jupyter notebook 01_read_data.ipynb
```