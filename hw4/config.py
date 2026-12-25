

import os

CSV_PATH = os.getenv("DATA_FILE", "data/cereals_chart.csv")

X_COLUMN = "brands_normalized"
Y_COLUMN = "nutriments.sugars_100g"
FILTER_COLUMN = "fiber_group"

FILTER_OPTIONS = {
    "all": "Обе группы",
    "lt8": "Клетчатка менее 8 г",
    "ge8": "Клетчатка от 8 г"
}

DEFAULT_FILTER = "all"

CHART_TYPE = "bar"
AGGREGATION = "median"
X_IS_DATE = False

PAGE_TITLE = "Содержание сахара в сухих завтраках"

PAGE_SUBTITLE = "Франция · 5 брендов · 140 продуктов"

FILTER_LABEL = "Выберите группу по содержанию клетчатки"

X_LABEL = "Бренд"
Y_LABEL = "Медианное содержание сахара, г на 100 г"

SOURCE_NOTE = (
    "Источник: Open Food Facts · "
    "снимок от 14.12.2026"
)

