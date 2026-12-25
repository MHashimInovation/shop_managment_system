import copy
import json
import math
import os
import tempfile
from pathlib import Path
from typing import Any


DEFAULT_PRODUCTS = {
    "Keyboard": [
        {
            "TID": 1,
            "Product_Name": "Mechanical keyboard",
            "Price": 100,
            "Type": "Mechanical",
            "Color": ["Black"],
            "Stock_Quantity": 40,
        },
        {
            "TID": 2,
            "Product_Name": "Normal keyboard",
            "Price": 100,
            "Type": "Dell",
            "Color": ["Black", "White"],
            "Stock_Quantity": 40,
        },
    ],
    "Charger": [
        {
            "TID": 1,
            "Product_Name": "Type c charger",
            "Price": 50,
            "Color": ["Black", "Green", "Blue", "White"],
            "Type": ["AC", "DC"],
            "Stock_Quantity": 500,
        },
        {
            "TID": 2,
            "Product_Name": "Normal charger",
            "Price": 50,
            "Color": ["Black", "Blue", "White"],
            "Type": ["DC"],
            "Stock_Quantity": 500,
        },
    ],
}

INVENTORY_FILE = Path(__file__).with_name("store_inventory.json")


class InventoryStorageError(Exception):
    """Raised when inventory data cannot safely be read or written."""


def _validate_inventory(inventory: Any) -> None:
    if not isinstance(inventory, dict):
        raise InventoryStorageError("Inventory data must be a JSON object.")

    required_fields = {
        "TID",
        "Product_Name",
        "Price",
        "Color",
        "Type",
        "Stock_Quantity",
    }
    product_ids = {}
    category_names = set()
    for category, products in inventory.items():
        if not isinstance(category, str) or not category.strip():
            raise InventoryStorageError("Every category must have a non-empty name.")
        if category.casefold() in category_names:
            raise InventoryStorageError("Category names must be unique, ignoring case.")
        category_names.add(category.casefold())
        if not isinstance(products, list):
            raise InventoryStorageError(
                f"Products for category {category!r} must be a JSON array."
            )
        product_ids[category] = set()
        for product in products:
            if not isinstance(product, dict) or not required_fields.issubset(product):
                raise InventoryStorageError(
                    f"Each product in category {category!r} must contain "
                    "TID, Product_Name, Price, Color, Type, and Stock_Quantity."
                )
            product_id = product["TID"]
            if (
                not isinstance(product_id, int)
                or isinstance(product_id, bool)
                or product_id < 1
                or product_id in product_ids[category]
            ):
                raise InventoryStorageError(
                    f"Product IDs in category {category!r} must be unique positive integers."
                )
            product_ids[category].add(product_id)
            if not isinstance(product["Product_Name"], str) or not product["Product_Name"].strip():
                raise InventoryStorageError(
                    f"Products in category {category!r} must have a non-empty name."
                )
            for field in ("Price", "Stock_Quantity"):
                value = product[field]
                if (
                    not isinstance(value, (int, float))
                    or isinstance(value, bool)
                    or (isinstance(value, float) and not math.isfinite(value))
                ):
                    raise InventoryStorageError(
                        f"{field} for products in category {category!r} must be a finite number."
                    )
                if field == "Price" and value <= 0:
                    raise InventoryStorageError(
                        f"Price for products in category {category!r} must be greater than zero."
                    )
                if field == "Stock_Quantity" and (
                    value < 0 or not isinstance(value, int)
                ):
                    raise InventoryStorageError(
                        f"Stock quantity for products in category {category!r} "
                        "must be a non-negative whole number."
                    )
            for field in ("Color", "Type"):
                value = product[field]
                if not (
                    isinstance(value, str)
                    or (
                        isinstance(value, list)
                        and all(isinstance(item, str) for item in value)
                    )
                ):
                    raise InventoryStorageError(
                        f"{field} for products in category {category!r} must be text or a list of text."
                    )
                if (
                    not value
                    or isinstance(value, str)
                    and not value.strip()
                    or isinstance(value, list)
                    and not all(item.strip() for item in value)
                ):
                    raise InventoryStorageError(
                        f"{field} for products in category {category!r} cannot be empty."
                    )


def save_products(
    inventory: dict[str, list[dict[str, Any]]],
    path: Path = INVENTORY_FILE,
) -> None:
    """Validate and atomically save the inventory as UTF-8 JSON."""
    try:
        _validate_inventory(inventory)
    except InventoryStorageError as error:
        raise InventoryStorageError(
            f"Invalid inventory data for {path}: {error}"
        ) from error
    temporary_path = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            dir=path.parent,
            prefix=f".{path.name}.",
            suffix=".tmp",
            delete=False,
        ) as inventory_file:
            temporary_path = Path(inventory_file.name)
            json.dump(inventory, inventory_file, ensure_ascii=False, indent=4)
            inventory_file.write("\n")
        os.replace(temporary_path, path)
    except (OSError, TypeError, ValueError) as error:
        raise InventoryStorageError(
            f"Could not save inventory to {path}: {error}"
        ) from error
    finally:
        if temporary_path is not None and temporary_path.exists():
            try:
                temporary_path.unlink()
            except OSError:
                pass


def load_products(path: Path = INVENTORY_FILE) -> dict[str, list[dict[str, Any]]]:
    """Load persisted products, creating the initial JSON file on first run."""
    try:
        with path.open("r", encoding="utf-8") as inventory_file:
            inventory = json.load(inventory_file)
    except FileNotFoundError:
        inventory = copy.deepcopy(DEFAULT_PRODUCTS)
        save_products(inventory, path)
        return inventory
    except (OSError, json.JSONDecodeError) as error:
        raise InventoryStorageError(
            f"Could not read inventory from {path}: {error}"
        ) from error

    try:
        _validate_inventory(inventory)
    except InventoryStorageError as error:
        raise InventoryStorageError(
            f"Invalid inventory file {path}: {error}"
        ) from error
    return inventory


try:
    all_products = load_products()
    storage_error = None
except InventoryStorageError as error:
    all_products = {}
    storage_error = error


def _commit_inventory(
    inventory: dict[str, list[dict[str, Any]]],
    candidate: dict[str, list[dict[str, Any]]],
    path: Path,
) -> None:
    save_products(candidate, path)
    inventory.clear()
    inventory.update(candidate)


def _category_name(
    inventory: dict[str, list[dict[str, Any]]], category: str
) -> str | None:
    return next(
        (name for name in inventory if name.casefold() == category.casefold()),
        None,
    )


def _product(
    inventory: dict[str, list[dict[str, Any]]],
    category: str,
    product_id: int,
) -> tuple[str, dict[str, Any]]:
    matched_category = _category_name(inventory, category)
    if matched_category is None:
        raise InventoryStorageError(f"Category {category!r} does not exist.")
    matched_product = next(
        (
            item
            for item in inventory[matched_category]
            if item["TID"] == product_id
        ),
        None,
    )
    if matched_product is None:
        raise InventoryStorageError(
            f"Product {product_id} does not exist in {matched_category!r}."
        )
    return matched_category, matched_product


def _text_list(value: Any, label: str) -> list[str]:
    if isinstance(value, str):
        values = value.split(",")
    elif isinstance(value, list) and all(isinstance(item, str) for item in value):
        values = value
    else:
        raise InventoryStorageError(f"{label} must be text or a list of text.")
    cleaned = [item.strip() for item in values if item.strip()]
    if not cleaned:
        raise InventoryStorageError(f"{label} cannot be empty.")
    return cleaned


def _validated_price(value: Any) -> float:
    if isinstance(value, bool):
        raise InventoryStorageError("Price must be a valid number.")
    try:
        price = float(value)
    except (TypeError, ValueError) as error:
        raise InventoryStorageError("Price must be a valid number.") from error
    if not math.isfinite(price) or price <= 0:
        raise InventoryStorageError("Price must be a finite number greater than zero.")
    return price


def _validated_stock(value: Any) -> int:
    if isinstance(value, bool):
        raise InventoryStorageError("Stock must be a non-negative whole number.")
    try:
        stock = int(value)
    except (TypeError, ValueError) as error:
        raise InventoryStorageError(
            "Stock must be a non-negative whole number."
        ) from error
    if stock < 0 or str(value).strip() != str(stock):
        raise InventoryStorageError("Stock must be a non-negative whole number.")
    return stock


def _unique_product_name(
    products: list[dict[str, Any]],
    name: str,
    exclude_id: int | None = None,
) -> None:
    if not name.strip():
        raise InventoryStorageError("Product name cannot be empty.")
    if any(
        item["TID"] != exclude_id
        and item["Product_Name"].casefold() == name.casefold()
        for item in products
    ):
        raise InventoryStorageError(
            f"A product named {name!r} already exists in this category."
        )


def create_product(
    inventory: dict[str, list[dict[str, Any]]],
    category: str,
    product_name: str,
    price: Any,
    stock_quantity: Any,
    colors: Any,
    product_type: Any,
    path: Path = INVENTORY_FILE,
) -> dict[str, Any]:
    """Create a validated product and persist it before updating live inventory."""
    category = category.strip()
    name = product_name.strip()
    if not category:
        raise InventoryStorageError("Category name cannot be empty.")
    matched_category = _category_name(inventory, category)
    actual_category = matched_category or category
    candidate = copy.deepcopy(inventory)
    products = candidate.setdefault(actual_category, [])
    _unique_product_name(products, name)
    new_product = {
        "TID": max((item["TID"] for item in products), default=0) + 1,
        "Product_Name": name,
        "Price": _validated_price(price),
        "Type": _text_list(product_type, "Type"),
        "Color": _text_list(colors, "Color"),
        "Stock_Quantity": _validated_stock(stock_quantity),
    }
    products.append(new_product)
    _commit_inventory(inventory, candidate, path)
    return copy.deepcopy(new_product)


def update_product(
    inventory: dict[str, list[dict[str, Any]]],
    category: str,
    product_id: int,
    changes: dict[str, Any],
    path: Path = INVENTORY_FILE,
) -> dict[str, Any]:
    """Validate, persist, and apply edits to one product."""
    allowed_fields = {"Product_Name", "Price", "Type", "Color", "Stock_Quantity"}
    if not changes or not set(changes).issubset(allowed_fields):
        raise InventoryStorageError("The product changes are invalid.")
    matched_category, _ = _product(inventory, category, product_id)
    candidate = copy.deepcopy(inventory)
    updated = next(
        item for item in candidate[matched_category] if item["TID"] == product_id
    )
    for field, value in changes.items():
        if field == "Product_Name":
            if not isinstance(value, str) or not value.strip():
                raise InventoryStorageError("Product name cannot be empty.")
            updated[field] = value.strip()
        elif field == "Price":
            updated[field] = _validated_price(value)
        elif field == "Stock_Quantity":
            updated[field] = _validated_stock(value)
        else:
            updated[field] = _text_list(value, field)
    _unique_product_name(
        candidate[matched_category], updated["Product_Name"], exclude_id=product_id
    )
    _commit_inventory(inventory, candidate, path)
    return copy.deepcopy(updated)


def delete_product(
    inventory: dict[str, list[dict[str, Any]]],
    category: str,
    product_id: int,
    path: Path = INVENTORY_FILE,
) -> dict[str, Any]:
    """Delete one product after the updated inventory is safely persisted."""
    matched_category, current = _product(inventory, category, product_id)
    candidate = copy.deepcopy(inventory)
    candidate[matched_category] = [
        item for item in candidate[matched_category] if item["TID"] != product_id
    ]
    _commit_inventory(inventory, candidate, path)
    return copy.deepcopy(current)


def rename_category(
    inventory: dict[str, list[dict[str, Any]]],
    category: str,
    new_name: str,
    path: Path = INVENTORY_FILE,
) -> str:
    """Rename a category, rejecting blank or case-insensitive duplicate names."""
    matched_category = _category_name(inventory, category)
    if matched_category is None:
        raise InventoryStorageError(f"Category {category!r} does not exist.")
    clean_name = new_name.strip()
    if not clean_name:
        raise InventoryStorageError("Category name cannot be empty.")
    if any(
        existing.casefold() == clean_name.casefold() and existing != matched_category
        for existing in inventory
    ):
        raise InventoryStorageError("A category with that name already exists.")
    candidate = copy.deepcopy(inventory)
    renamed_products = candidate.pop(matched_category)
    candidate[clean_name] = renamed_products
    _commit_inventory(inventory, candidate, path)
    return clean_name


def delete_category(
    inventory: dict[str, list[dict[str, Any]]],
    category: str,
    path: Path = INVENTORY_FILE,
) -> None:
    """Delete a category and all of its products after persistence succeeds."""
    matched_category = _category_name(inventory, category)
    if matched_category is None:
        raise InventoryStorageError(f"Category {category!r} does not exist.")
    candidate = copy.deepcopy(inventory)
    del candidate[matched_category]
    _commit_inventory(inventory, candidate, path)
