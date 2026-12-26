# """Import restaurant and dish JSON/CSV files from backend/dataset.

# This importer supports common flat JSON arrays and CSV files. Dataset-specific
# field aliases can be adjusted after reviewing the supplied README.
# """
# import csv, json, re, sys
# from pathlib import Path
# from sqlalchemy import select

# ROOT = Path(__file__).resolve().parents[1]
# sys.path.insert(0, str(ROOT))
# from app.database import Base, SessionLocal, engine
# from app.models import Restaurant, Dish

# DATA_DIR = ROOT / "dataset"

# def norm_key(value):
#     return re.sub(r"[^a-z0-9]", "", str(value).lower())

# def pick(row, *names, default=None):
#     normalized = {norm_key(k): v for k, v in row.items()}
#     for name in names:
#         value = normalized.get(norm_key(name))
#         if value not in (None, ""):
#             return value
#     return default

# def as_bool(value):
#     if value is None or value == "": return None
#     if isinstance(value, bool): return value
#     return str(value).strip().lower() in {"1", "true", "yes", "y", "veg", "vegetarian", "jain"}

# def as_float(value):
#     try: return float(value) if value not in (None, "") else None
#     except (TypeError, ValueError): return None

# def as_int(value):
#     try: return int(float(value)) if value not in (None, "") else None
#     except (TypeError, ValueError): return None

# def records_from_json(path):
#     data = json.loads(path.read_text(encoding="utf-8-sig"))
#     if isinstance(data, list): return data
#     if isinstance(data, dict):
#         for key, value in data.items():
#             if isinstance(value, list) and any(word in norm_key(key) for word in ("restaurant", "dish", "menu", "data", "items")):
#                 return value
#         # Some files wrap the list one level deeper.
#         for value in data.values():
#             if isinstance(value, dict):
#                 for nested in value.values():
#                     if isinstance(nested, list): return nested
#     raise ValueError(f"Could not find a record list in {path.name}")

# def load_records(path):
#     if path.suffix.lower() == ".csv":
#         with path.open("r", encoding="utf-8-sig", newline="") as f:
#             return list(csv.DictReader(f))
#     if path.suffix.lower() == ".json":
#         return records_from_json(path)
#     return []

# def find_files(kind):
#     return [p for p in DATA_DIR.rglob("*") if p.is_file() and p.suffix.lower() in {".csv", ".json"} and kind in p.stem.lower()]

# def import_restaurants(db):
#     files = find_files("restaurant")
#     if not files: raise FileNotFoundError("No restaurants*.json/csv file found in backend/dataset")
#     count = 0
#     for file in files:
#         for index, row in enumerate(load_records(file), start=1):
#             source_id = str(pick(row, "id", "restaurant_id", "restaurantId", default=f"{file.stem}-{index}"))
#             name = pick(row, "name", "restaurant_name", "restaurantName", "title")
#             if not name: continue
#             obj = db.get(Restaurant, source_id) or Restaurant(id=source_id, name=str(name))
#             obj.name = str(name)
#             obj.description = pick(row, "description", "about", "restaurant_description")
#             obj.cuisine = str(pick(row, "cuisine", "cuisines", "cuisine_type", default="")) or None
#             obj.city = pick(row, "city", "location_city")
#             obj.address = pick(row, "address", "full_address", "location")
#             obj.rating = as_float(pick(row, "rating", "restaurant_rating", "avg_rating"))
#             open_value = pick(row, "is_open", "open", "currently_open")
#             obj.is_open = True if open_value in (None, "") else bool(as_bool(open_value))
#             db.add(obj); count += 1
#     db.flush()
#     return count

# def import_dishes(db):
#     files = find_files("dish")
#     if not files: files = find_files("menu")
#     if not files: raise FileNotFoundError("No dishes*.json/csv or menu*.json/csv file found in backend/dataset")
#     count = 0
#     restaurant_ids = list(db.scalars(select(Restaurant.id)).all())
#     for file in files:
#         for index, row in enumerate(load_records(file), start=1):
#             name = pick(row, "name", "dish_name", "dishName", "item_name", "title")
#             if not name: continue
#             restaurant_id = pick(row, "restaurant_id", "restaurantId", "restaurant", "restaurantid")
#             if isinstance(restaurant_id, dict):
#                 restaurant_id = pick(restaurant_id, "id", "restaurant_id")
#             if restaurant_id is None and len(restaurant_ids) == 1:
#                 restaurant_id = restaurant_ids[0]
#             restaurant_id = str(restaurant_id) if restaurant_id is not None else None
#             if not restaurant_id or db.get(Restaurant, restaurant_id) is None:
#                 print(f"Skipping dish without matching restaurant: {name}")
#                 continue
#             source_id = str(pick(row, "id", "dish_id", "dishId", "item_id", default=f"{file.stem}-{index}"))
#             price = as_float(pick(row, "price", "cost", "selling_price", "amount"))
#             if price is None: continue
#             obj = db.get(Dish, source_id) or Dish(id=source_id, restaurant_id=restaurant_id, name=str(name), price=price)
#             obj.restaurant_id = restaurant_id
#             obj.name = str(name)
#             obj.description = pick(row, "description", "details")
#             obj.cuisine = pick(row, "cuisine", "cuisine_type")
#             obj.category = pick(row, "category", "dish_category")
#             obj.diet_type = str(pick(row, "diet", "diet_type", "food_type", default="")) or None
#             veg_value = pick(row, "is_vegetarian", "vegetarian", "veg", "is_veg")
#             obj.is_vegetarian = as_bool(veg_value)
#             obj.is_jain = as_bool(pick(row, "is_jain", "jain", "jain_friendly"))
#             obj.spice_level = str(pick(row, "spice_level", "spice", default="")) or None
#             allergens = pick(row, "allergens", "allergen")
#             obj.allergens = json.dumps(allergens, ensure_ascii=False) if isinstance(allergens, (list, dict)) else (str(allergens) if allergens is not None else None)
#             obj.price = price
#             obj.prep_time_minutes = as_int(pick(row, "prep_time", "prep_time_minutes", "preparation_time"))
#             obj.rating = as_float(pick(row, "rating", "dish_rating"))
#             db.add(obj); count += 1
#     return count

# def main():
#     Base.metadata.create_all(bind=engine)
#     if not DATA_DIR.exists(): raise FileNotFoundError(f"Create {DATA_DIR} and copy the dataset files there")
#     with SessionLocal() as db:
#         try:
#             restaurant_count = import_restaurants(db)
#             dish_count = import_dishes(db)
#             db.commit()
#             print(f"Import complete: processed {restaurant_count} restaurants and {dish_count} dishes.")
#         except Exception:
#             db.rollback()
#             raise

# if __name__ == "__main__": main()







"""
Seed Twiggy Genie from the official dataset.

Place this file at:
    backend/scripts/seed_data.py

The importer prefers JSON files (when present) and falls back to CSV.
It upserts by the official dataset IDs, so rerunning it will not create
duplicate restaurants or dishes.
"""

import csv
import json
import sys
from pathlib import Path

from sqlalchemy import select

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "dataset"

# Make `app` importable when this script is run from backend/scripts or elsewhere.
sys.path.insert(0, str(ROOT))

from app.database import Base, SessionLocal, engine  # noqa: E402
from app.models import Restaurant, Dish  # noqa: E402


def load_json_records(path: Path, expected_word: str) -> list[dict]:
    """Load a list of records from a JSON array or a common wrapped object."""
    data = json.loads(path.read_text(encoding="utf-8-sig"))

    if isinstance(data, list):
        records = data
    elif isinstance(data, dict):
        records = None

        # Prefer a top-level list whose key matches restaurants/dishes.
        for key, value in data.items():
            if isinstance(value, list) and expected_word in str(key).lower():
                records = value
                break

        # Otherwise accept a top-level list under data/items/results.
        if records is None:
            for key in ("data", "items", "results"):
                value = data.get(key)
                if isinstance(value, list):
                    records = value
                    break

        # Finally, search one level deeper for a list.
        if records is None:
            for value in data.values():
                if isinstance(value, dict):
                    for nested in value.values():
                        if isinstance(nested, list):
                            records = nested
                            break
                if records is not None:
                    break

        if records is None:
            raise ValueError(f"Could not find a record list in {path}")
    else:
        raise ValueError(f"Unexpected JSON structure in {path}")

    if not all(isinstance(row, dict) for row in records):
        raise ValueError(f"Expected every record in {path.name} to be an object")

    return records


def load_records(kind: str) -> tuple[list[dict], Path]:
    """Prefer the official JSON file; use CSV only if JSON is unavailable."""
    json_path = DATA_DIR / f"{kind}.json"
    csv_path = DATA_DIR / f"{kind}.csv"

    if json_path.exists():
        return load_json_records(json_path, kind[:-1] if kind.endswith("s") else kind), json_path

    if csv_path.exists():
        with csv_path.open("r", encoding="utf-8-sig", newline="") as file:
            return list(csv.DictReader(file)), csv_path

    raise FileNotFoundError(
        f"Could not find {kind}.json or {kind}.csv inside {DATA_DIR}"
    )


def to_float(value, field_name: str, record_id: str):
    try:
        if value is None or value == "":
            return None
        return float(value)
    except (TypeError, ValueError):
        raise ValueError(
            f"Invalid {field_name} value {value!r} in record {record_id}"
        )


def to_int(value, field_name: str, record_id: str):
    try:
        if value is None or value == "":
            return None
        return int(float(value))
    except (TypeError, ValueError):
        raise ValueError(
            f"Invalid {field_name} value {value!r} in record {record_id}"
        )


def to_bool(value, default=None):
    if value is None or value == "":
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)

    normalized = str(value).strip().lower()
    if normalized in {"true", "1", "yes", "y", "open"}:
        return True
    if normalized in {"false", "0", "no", "n", "closed"}:
        return False
    raise ValueError(f"Unrecognized boolean value: {value!r}")


def import_restaurants(db) -> int:
    rows, source = load_records("restaurants")
    imported_ids = set()

    for row in rows:
        restaurant_id = str(row.get("id", "")).strip()
        name = str(row.get("name", "")).strip()

        if not restaurant_id or not name:
            raise ValueError(
                f"Restaurant record in {source.name} is missing id or name: {row}"
            )

        if restaurant_id in imported_ids:
            raise ValueError(f"Duplicate restaurant ID in dataset: {restaurant_id}")
        imported_ids.add(restaurant_id)

        restaurant = db.get(Restaurant, restaurant_id)
        if restaurant is None:
            restaurant = Restaurant(id=restaurant_id, name=name)

        restaurant.name = name
        restaurant.description = row.get("description")
        restaurant.cuisine = row.get("cuisine")
        restaurant.city = row.get("city")
        restaurant.rating = to_float(row.get("rating"), "rating", restaurant_id)

        # The current Restaurant model has is_open, but no open_hours,
        # latitude, longitude, or price_band columns.
        restaurant.is_open = to_bool(row.get("is_open"), default=True)

        db.add(restaurant)

    db.flush()
    print(f"Loaded {len(imported_ids)} restaurants from {source.name}")
    return len(imported_ids)


def import_dishes(db) -> int:
    rows, source = load_records("dishes")
    imported_ids = set()

    for row in rows:
        dish_id = str(row.get("id", "")).strip()
        restaurant_id = str(row.get("restaurant_id", "")).strip()
        name = str(row.get("name", "")).strip()

        if not dish_id or not restaurant_id or not name:
            raise ValueError(
                f"Dish record in {source.name} is missing id, restaurant_id, or name: {row}"
            )

        if dish_id in imported_ids:
            raise ValueError(f"Duplicate dish ID in dataset: {dish_id}")
        imported_ids.add(dish_id)

        if db.get(Restaurant, restaurant_id) is None:
            raise ValueError(
                f"Dish {dish_id} refers to missing restaurant {restaurant_id}"
            )

        price = to_float(row.get("price"), "price", dish_id)
        if price is None:
            raise ValueError(f"Dish {dish_id} has no price")

        dish = db.get(Dish, dish_id)
        if dish is None:
            dish = Dish(
                id=dish_id,
                restaurant_id=restaurant_id,
                name=name,
                price=price,
            )

        veg_type = str(row.get("veg_type", "")).strip().lower() or None
        allergens = row.get("allergens", [])

        # CSV stores allergens as a semicolon-separated string.
        if isinstance(allergens, str):
            allergens = [item.strip() for item in allergens.split(";") if item.strip()]
        elif allergens is None:
            allergens = []

        dish.restaurant_id = restaurant_id
        dish.name = name
        dish.diet_type = veg_type
        dish.is_vegetarian = (veg_type == "veg") if veg_type else None
        dish.is_jain = to_bool(row.get("jain_friendly"), default=False)
        dish.spice_level = (
            str(row.get("spice_level")) if row.get("spice_level") is not None else None
        )
        dish.allergens = json.dumps(allergens, ensure_ascii=False)
        dish.price = price
        dish.prep_time_minutes = to_int(
            row.get("prep_minutes"), "prep_minutes", dish_id
        )
        dish.rating = to_float(row.get("rating"), "rating", dish_id)

        db.add(dish)

    db.flush()
    print(f"Loaded {len(imported_ids)} dishes from {source.name}")
    return len(imported_ids)


def main():
    if not DATA_DIR.exists():
        raise FileNotFoundError(f"Dataset folder does not exist: {DATA_DIR}")

    # Creates missing tables. This does not alter existing table columns.
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        try:
            restaurant_count = import_restaurants(db)
            dish_count = import_dishes(db)
            db.commit()
        except Exception:
            db.rollback()
            raise

    print("Import completed successfully.")
    print(f"Restaurants processed: {restaurant_count}")
    print(f"Dishes processed: {dish_count}")


if __name__ == "__main__":
    main()
