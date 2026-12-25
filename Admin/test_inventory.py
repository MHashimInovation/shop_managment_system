import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from Data import (
    InventoryStorageError,
    create_product,
    delete_category,
    delete_product,
    load_products,
    rename_category,
    update_product,
)
from Positive_V_F import positive_price_value, positive_stock_value


class InventoryOperationsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.path = Path(self.temporary_directory.name) / "inventory.json"
        self.inventory = {
            "Accessories": [
                {
                    "TID": 1,
                    "Product_Name": "USB cable",
                    "Price": 8.5,
                    "Type": ["USB-C"],
                    "Color": ["Black"],
                    "Stock_Quantity": 4,
                }
            ]
        }

    def tearDown(self) -> None:
        self.temporary_directory.cleanup()

    def test_create_product_persists_and_assigns_next_id(self) -> None:
        product = create_product(
            self.inventory,
            " accessories ",
            "  Fast cable ",
            "12.50",
            "0",
            "Black, Blue",
            "USB-C, Braided",
            self.path,
        )

        self.assertEqual(product["TID"], 2)
        self.assertEqual(product["Stock_Quantity"], 0)
        self.assertEqual(product["Color"], ["Black", "Blue"])
        self.assertEqual(load_products(self.path), self.inventory)

    def test_create_product_rejects_duplicate_name_without_mutating(self) -> None:
        before = json.loads(json.dumps(self.inventory))

        with self.assertRaisesRegex(InventoryStorageError, "already exists"):
            create_product(
                self.inventory,
                "Accessories",
                "usb CABLE",
                10,
                2,
                "Black",
                "USB-C",
                self.path,
            )

        self.assertEqual(self.inventory, before)
        self.assertFalse(self.path.exists())

    def test_stock_requires_nonnegative_whole_number(self) -> None:
        for invalid_stock in ("-1", "1.5", "not a number"):
            with self.subTest(stock=invalid_stock):
                with self.assertRaisesRegex(InventoryStorageError, "whole number"):
                    create_product(
                        self.inventory,
                        "Accessories",
                        "New product",
                        10,
                        invalid_stock,
                        "Black",
                        "USB-C",
                        self.path,
                    )

    def test_terminal_validators_reprompt_until_values_are_valid(self) -> None:
        with patch("builtins.input", side_effect=("nan", "-2", "12.5")):
            self.assertEqual(positive_price_value("Price: "), 12.5)

        with patch("builtins.input", side_effect=("1.5", "-1", "0")):
            self.assertEqual(positive_stock_value("Stock: "), 0)

    def test_price_and_required_text_fields_are_validated(self) -> None:
        invalid_values = (
            ("New product", "inf", "Black", "USB-C"),
            ("New product", "0", "Black", "USB-C"),
            ("   ", "10", "Black", "USB-C"),
            ("New product", "10", "  ", "USB-C"),
            ("New product", "10", "Black", ""),
        )
        for name, price, colors, product_type in invalid_values:
            with self.subTest(name=name, price=price, colors=colors, product_type=product_type):
                with self.assertRaises(InventoryStorageError):
                    create_product(
                        self.inventory,
                        "Accessories",
                        name,
                        price,
                        "2",
                        colors,
                        product_type,
                        self.path,
                    )

        self.assertEqual(len(self.inventory["Accessories"]), 1)
        self.assertFalse(self.path.exists())

    def test_new_category_and_case_insensitive_category_conflict(self) -> None:
        create_product(
            self.inventory,
            "Cables",
            "USB cable",
            10,
            2,
            "Black",
            "USB-C",
            self.path,
        )

        with self.assertRaisesRegex(InventoryStorageError, "already exists"):
            rename_category(self.inventory, "Cables", "accessories", self.path)

        self.assertIn("Cables", self.inventory)
        self.assertEqual(len(self.inventory["Cables"]), 1)

    def test_product_and_category_edits_persist(self) -> None:
        updated = update_product(
            self.inventory,
            "accessories",
            1,
            {
                "Product_Name": "Braided cable",
                "Price": "10",
                "Stock_Quantity": "9",
                "Color": "Black, White",
                "Type": "USB-C",
            },
            self.path,
        )
        self.assertEqual(updated["Stock_Quantity"], 9)

        self.assertEqual(rename_category(self.inventory, "ACCESSORIES", "Cables", self.path), "Cables")
        self.assertEqual(load_products(self.path)["Cables"][0]["Product_Name"], "Braided cable")

    def test_delete_product_and_category_persist(self) -> None:
        deleted = delete_product(self.inventory, "Accessories", 1, self.path)
        self.assertEqual(deleted["Product_Name"], "USB cable")
        self.assertEqual(self.inventory["Accessories"], [])

        delete_category(self.inventory, "Accessories", self.path)
        self.assertEqual(load_products(self.path), {})

    def test_failed_save_does_not_change_live_inventory(self) -> None:
        before = json.loads(json.dumps(self.inventory))

        with self.assertRaises(InventoryStorageError):
            create_product(
                self.inventory,
                "Accessories",
                "New cable",
                10,
                2,
                "Black",
                "USB-C",
                Path(self.temporary_directory.name),
            )

        self.assertEqual(self.inventory, before)


if __name__ == "__main__":
    unittest.main()
