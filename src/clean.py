from pathlib import Path
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]

RAW_PATH = PROJECT_ROOT / "data/raw/cereals_2026-12-14_14-31-05-041048.csv"
PROCESSED_DIR = PROJECT_ROOT / "data/processed"

COLUMNS = [
    "code",
    "brands",
    "product_name",
    "nutriments.sugars_100g",
    "nutriments.fiber_100g"
]

NUMERIC_COLS = [
    "nutriments.sugars_100g",
    "nutriments.fiber_100g"
]

# Структура журнала основана на материалах практики,

def log_step(journal, step, field, rule, reason,
             before, after, possible_loss):

    journal.append({
        "step": step,
        "field": field,
        "rule": rule,
        "reason": reason,
        "rows_before": before,
        "rows_after": after,
        "rows_removed": before - after,
        "possible_loss": possible_loss
    })
def check_duplicates(df, journal):
    before = len(df)
    out = df.drop_duplicates().copy()

    if out["code"].duplicated().any():
        raise ValueError("Обнаружены конфликтующие бизнес-ключи")

    log_step(
        journal,
        "01_check_duplicates",
        "code, all columns",
        "Удаление только полных дубликатов",
        "Один штрихкод должен соответствовать одному продукту",
        before,
        len(out),
        "Повторные идентичные записи"
    )

    return out
def select_columns(df, journal):
    before = len(df)
    out = df[COLUMNS].copy()

    log_step(
        journal,
        "02_select_columns",
        "all columns",
        "Отбор пяти исходных полей",
        "Поля выбраны согласно исследовательскому вопросу",
        before,
        len(out),
        "Дополнительные характеристики пищевой ценности"
    )

    return out
# Функции очистки и проверки разработаны
# с использованием ChatGPT и материалов практики.

def convert_types(df, journal):
    before = len(df)
    out = df.copy()

    for col in ["code", "brands", "product_name"]:
        out[col] = out[col].astype("string")

    for col in NUMERIC_COLS:
        out[col] = pd.to_numeric(
            out[col], errors="raise"
        ).astype("Float64")

    log_step(
        journal,
        "03_convert_types",
        "code, brands, product_name, sugar, fiber",
        "Преобразование типов",
        "Идентификаторы и названия являются строками, пищевые показатели - числами",
        before,
        len(out),
        "Нет"
    )

    return out
def check_numeric_values(df, journal):
    before = len(df)
    out = df.copy()

    for col in NUMERIC_COLS:
        values = out[col].dropna()

        if not values.between(0, 100).all():
            raise ValueError(f"Недопустимые значения в {col}")

    log_step(
        journal,
        "04_check_numeric_values",
        "sugar, fiber",
        "Проверка диапазона от 0 до 100",
        "Содержание измеряется в граммах на 100 г продукта. Физически допустимые выбросы сохраняются",
        before,
        len(out),
        "Нет"
    )

    return out
def normalize_brands(value):
    if pd.isna(value):
        return pd.NA

    brands = [
        brand.strip().lower()
        for brand in value.split(",")
        if brand.strip()
    ]

    return ", ".join(sorted(set(brands))) if brands else pd.NA


def normalize_brand_column(df, journal):
    before = len(df)
    out = df.copy()

    out["brands_normalized"] = (
        out["brands"].apply(normalize_brands).astype("string")
    )

    log_step(
        journal,
        "05_normalize_brands",
        "brands",
        "Нормализация регистра, пробелов и порядка названий",
        "Устранение различий в написании брендов",
        before,
        len(out),
        "Исходное написание сохранено в brands"
    )

    return out
def handle_missing(df, journal):
    before = len(df)

    out = df.dropna(subset=[
        "brands_normalized",
        "nutriments.sugars_100g"
    ]).copy()

    log_step(
        journal,
        "06_handle_missing",
        "brands_normalized, nutriments.sugars_100g",
        "Удаление строк с пропусками критических полей",
        "Без бренда или содержания сахара невозможно провести сравнение",
        before,
        len(out),
        "Продукты с неполной информацией"
    )

    return out
def validate(df, journal, raw_count):
    before = len(df)

    assert not df.empty, "Итоговая таблица пуста"

    assert df["code"].notna().all(), "Есть пропуски ключа"

    assert df["code"].str.strip().ne("").all(), "Есть пустые ключи"

    assert df["code"].is_unique, "Ключ не уникален"

    assert df["brands_normalized"].notna().all(), "Есть пропуски брендов"

    assert df["nutriments.sugars_100g"].notna().all(), "Есть пропуски сахара"

    for col in NUMERIC_COLS:
        assert df[col].dropna().between(0, 100).all(), (
            f"Недопустимые значения в {col}"
        )

    assert len(df) / raw_count >= 0.95, "Удалено слишком много строк"

    log_step(
        journal,
        "07_validate",
        "all",
        "Проверка инвариантов",
        "Контроль качества итогового набора",
        before,
        len(df),
        "Нет"
    )

    return df
def main():
    raw = pd.read_csv(RAW_PATH, dtype=str)
    journal = []

    clean = (
        raw.copy()
        .pipe(check_duplicates, journal)
        .pipe(select_columns, journal)
        .pipe(convert_types, journal)
        .pipe(check_numeric_values, journal)
        .pipe(normalize_brand_column, journal)
        .pipe(handle_missing, journal)
        .pipe(validate, journal, len(raw))
    )

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    clean.to_csv(
        PROCESSED_DIR / "clean.csv",
        index=False
    )

    pd.DataFrame(journal).to_csv(
        PROCESSED_DIR / "cleaning_journal.csv",
        index=False
    )

    print("Строк до очистки:", len(raw))
    print("Строк после очистки:", len(clean))
    print("Удалено строк:", len(raw) - len(clean))
    print("Все проверки пройдены.")

    print(pd.DataFrame(journal).to_string(index=False))


if __name__ == "__main__":
    main()
