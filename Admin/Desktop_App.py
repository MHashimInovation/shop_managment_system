"""Desktop inventory application built with Python's standard-library Tkinter."""

from pathlib import Path
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
from typing import Any

if __package__:
    from .Data import (
        InventoryStorageError,
        create_product,
        delete_category,
        delete_product,
        load_products,
        rename_category,
        update_product,
    )
else:
    from Data import (
        InventoryStorageError,
        create_product,
        delete_category,
        delete_product,
        load_products,
        rename_category,
        update_product,
    )


THEMES = {
    "light": {
        "page": "#f4f6fb",
        "surface": "#ffffff",
        "sidebar": "#182230",
        "sidebar_text": "#aeb9ca",
        "text": "#172033",
        "muted": "#778197",
        "accent": "#536dfe",
        "accent_hover": "#4158e8",
        "border": "#e6eaf1",
        "success": "#16866a",
        "warning": "#b86b16",
        "danger": "#c54d59",
        "soft": "#eef1ff",
        "soft_danger": "#fff0f1",
    },
    "dark": {
        "page": "#111827",
        "surface": "#1b2637",
        "sidebar": "#0b1220",
        "sidebar_text": "#aeb9ca",
        "text": "#ecf1fa",
        "muted": "#a1adc0",
        "accent": "#8493ff",
        "accent_hover": "#6d7ef5",
        "border": "#303c4f",
        "success": "#55c7a2",
        "warning": "#f0ac5f",
        "danger": "#f0838d",
        "soft": "#293450",
        "soft_danger": "#402b38",
    },
}

ASSET_DIRECTORY = Path(__file__).with_name("assets")


class StoreManagerApp:
    """Owns the desktop UI and routes user actions through validated data APIs."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("StoreFlow | Inventory")
        self.root.geometry("1240x800")
        self.root.minsize(1000, 680)
        self.dark_mode = False
        self.current_page = "dashboard"
        self.search_text = tk.StringVar()
        self.category_filter = tk.StringVar(value="All categories")
        self.image_cache: dict[str, tk.PhotoImage] = {}
        self.selected_product: tuple[str, int] | None = None
        try:
            self.inventory = load_products()
        except InventoryStorageError as error:
            messagebox.showerror("Inventory could not be opened", str(error), parent=root)
            root.after(0, root.destroy)
            return
        try:
            self.root.attributes("-alpha", 0.0)
        except tk.TclError:
            pass
        self._build_shell()
        self.show_dashboard()
        self.root.after(20, self._fade_in)

    @property
    def colors(self) -> dict[str, str]:
        return THEMES["dark" if self.dark_mode else "light"]

    def _fade_in(self, opacity: float = 0.0) -> None:
        """Fade the new window in; gracefully skip the effect on unsupported window managers."""
        try:
            self.root.attributes("-alpha", min(opacity, 1.0))
            if opacity < 1:
                self.root.after(18, self._fade_in, opacity + 0.1)
        except tk.TclError:
            return

    def _build_shell(self) -> None:
        palette = self.colors
        self.root.configure(bg=palette["page"])
        self.style = ttk.Style(self.root)
        self.style.theme_use("clam")
        self.style.configure(
            "Treeview",
            background=palette["surface"],
            fieldbackground=palette["surface"],
            foreground=palette["text"],
            rowheight=38,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        self.style.configure(
            "Treeview.Heading",
            background=palette["page"],
            foreground=palette["muted"],
            font=("Segoe UI Semibold", 9),
            relief="flat",
            padding=(10, 11),
        )
        self.style.map(
            "Treeview",
            background=[("selected", palette["soft"])],
            foreground=[("selected", palette["accent"])],
        )
        self.style.configure(
            "TCombobox",
            fieldbackground=palette["surface"],
            background=palette["surface"],
            foreground=palette["text"],
            arrowcolor=palette["muted"],
            padding=8,
        )
        self.style.configure(
            "TEntry",
            fieldbackground=palette["surface"],
            foreground=palette["text"],
            padding=9,
        )
        self.style.configure(
            "Accent.TButton",
            background=palette["accent"],
            foreground="#ffffff",
            font=("Segoe UI Semibold", 10),
            padding=(15, 10),
            borderwidth=0,
        )
        self.style.map(
            "Accent.TButton",
            background=[("active", palette["accent_hover"])],
        )
        self.style.configure(
            "Outline.TButton",
            background=palette["surface"],
            foreground=palette["text"],
            font=("Segoe UI Semibold", 10),
            padding=(13, 9),
            borderwidth=1,
            relief="solid",
        )
        self.style.map(
            "Outline.TButton",
            background=[("active", palette["soft"])],
        )
        self.style.configure(
            "Danger.TButton",
            background=palette["soft_danger"],
            foreground=palette["danger"],
            font=("Segoe UI Semibold", 10),
            padding=(13, 9),
            borderwidth=0,
        )
        self.style.map(
            "Danger.TButton",
            background=[("active", palette["danger"])],
            foreground=[("active", "#ffffff")],
        )
        self.style.configure(
            "Nav.TButton",
            background=palette["sidebar"],
            foreground=palette["sidebar_text"],
            font=("Segoe UI Semibold", 10),
            padding=(14, 12),
            anchor="w",
            borderwidth=0,
        )
        self.style.map(
            "Nav.TButton",
            background=[("active", "#28364a")],
            foreground=[("active", "#ffffff")],
        )
        self.style.configure(
            "NavActive.TButton",
            background=palette["accent"],
            foreground="#ffffff",
            font=("Segoe UI Semibold", 10),
            padding=(14, 12),
            anchor="w",
            borderwidth=0,
        )
        self.style.map(
            "NavActive.TButton",
            background=[("active", palette["accent_hover"])],
        )

        self.shell = tk.Frame(self.root, bg=palette["page"])
        self.shell.pack(fill="both", expand=True)
        self.sidebar = tk.Frame(self.shell, bg=palette["sidebar"], width=230)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self.main_area = tk.Frame(self.shell, bg=palette["page"])
        self.main_area.pack(side="left", fill="both", expand=True)

        brand = tk.Frame(self.sidebar, bg=palette["sidebar"])
        brand.pack(fill="x", padx=23, pady=(27, 38))
        tk.Label(
            brand,
            text="S",
            bg=palette["accent"],
            fg="#ffffff",
            font=("Segoe UI Semibold", 15),
            width=2,
            height=1,
        ).pack(side="left", padx=(0, 11))
        tk.Label(
            brand,
            text="StoreFlow",
            bg=palette["sidebar"],
            fg="#ffffff",
            font=("Segoe UI Semibold", 17),
        ).pack(side="left")
        tk.Label(
            self.sidebar,
            text="WORKSPACE",
            bg=palette["sidebar"],
            fg=palette["sidebar_text"],
            font=("Segoe UI Semibold", 8),
        ).pack(anchor="w", padx=25, pady=(0, 10))
        self.nav_dashboard = ttk.Button(
            self.sidebar,
            text="⌂   Overview",
            style="Nav.TButton",
            command=self.show_dashboard,
        )
        self.nav_dashboard.pack(fill="x", padx=12, pady=3)
        self.nav_products = ttk.Button(
            self.sidebar,
            text="▤   Products",
            style="Nav.TButton",
            command=self.show_products,
        )
        self.nav_products.pack(fill="x", padx=12, pady=3)
        tk.Frame(self.sidebar, bg=palette["sidebar"]).pack(fill="both", expand=True)
        tk.Label(
            self.sidebar,
            text="INVENTORY\nYour store, in control.",
            bg=palette["sidebar"],
            fg=palette["sidebar_text"],
            font=("Segoe UI", 9),
            justify="left",
        ).pack(anchor="w", padx=25, pady=(0, 24))

        self.header = tk.Frame(
            self.main_area,
            bg=palette["surface"],
            highlightbackground=palette["border"],
            highlightthickness=1,
        )
        self.header.pack(fill="x")
        self.page_heading = tk.Label(
            self.header,
            text="",
            bg=palette["surface"],
            fg=palette["text"],
            font=("Segoe UI Semibold", 14),
        )
        self.page_heading.pack(side="left", padx=30, pady=21)
        self.theme_button = ttk.Button(
            self.header,
            text="☀  Light mode" if self.dark_mode else "◐  Dark mode",
            style="Outline.TButton",
            command=self.toggle_theme,
        )
        self.theme_button.pack(side="right", padx=(0, 14), pady=12)
        self.header_add_button = ttk.Button(
            self.header,
            text="+  Add product",
            style="Accent.TButton",
            command=self.open_product_form,
        )
        self.header_add_button.pack(side="right", padx=(0, 27), pady=12)

        self.content = tk.Frame(self.main_area, bg=palette["page"])
        self.content.pack(fill="both", expand=True, padx=30, pady=25)
        self.status = tk.Label(
            self.main_area,
            text="All changes are saved automatically",
            anchor="w",
            bg=palette["page"],
            fg=palette["muted"],
            font=("Segoe UI", 9),
        )
        self.status.pack(fill="x", padx=30, pady=(0, 12))

    def _clear_content(self) -> None:
        for child in self.content.winfo_children():
            child.destroy()

    def _set_page_heading(self, title: str) -> None:
        self.page_heading.configure(text=title)
        active_style = "NavActive.TButton"
        default_style = "Nav.TButton"
        self.nav_dashboard.configure(
            style=active_style if self.current_page == "dashboard" else default_style
        )
        self.nav_products.configure(
            style=active_style if self.current_page == "products" else default_style
        )
        self.header_add_button.pack_forget()
        if self.current_page == "products":
            self.header_add_button.pack(side="right", padx=(0, 27), pady=12)

    def _surface(self, parent: tk.Widget, **kwargs: Any) -> tk.Frame:
        return tk.Frame(
            parent,
            bg=self.colors["surface"],
            highlightbackground=self.colors["border"],
            highlightthickness=1,
            **kwargs,
        )

    def _label(
        self,
        parent: tk.Widget,
        text: str,
        *,
        size: int = 10,
        color: str | None = None,
        weight: str = "normal",
        **kwargs: Any,
    ) -> tk.Label:
        return tk.Label(
            parent,
            text=text,
            bg=self.colors["surface"],
            fg=color or self.colors["text"],
            font=("Segoe UI" + (" Semibold" if weight == "semibold" else ""), size),
            **kwargs,
        )

    def show_dashboard(self) -> None:
        self.current_page = "dashboard"
        self._clear_content()
        self._set_page_heading("Overview")
        palette = self.colors
        self._label(
            self.content,
            "Good to see you",
            size=24,
            weight="semibold",
        ).pack(anchor="w")
        self._label(
            self.content,
            "Here’s what’s happening with your store today.",
            color=palette["muted"],
        ).pack(anchor="w", pady=(5, 23))

        products = [
            (category, product)
            for category, items in self.inventory.items()
            for product in items
        ]
        total_stock = sum(product["Stock_Quantity"] for _, product in products)
        inventory_value = sum(
            product["Price"] * product["Stock_Quantity"] for _, product in products
        )
        low_stock = sum(1 for _, product in products if product["Stock_Quantity"] <= 5)
        stats = [
            ("TOTAL PRODUCTS", str(len(products)), "Across all categories", "▤"),
            ("UNITS IN STOCK", f"{total_stock:,}", "Available units", "▦"),
            ("STOCK VALUE", f"${inventory_value:,.2f}", "At listed prices", "$"),
            ("NEEDS ATTENTION", str(low_stock), "5 units or fewer", "!"),
        ]
        cards = tk.Frame(self.content, bg=palette["page"])
        cards.pack(fill="x")
        for index, (title, value, caption, icon) in enumerate(stats):
            card = self._surface(cards)
            card.grid(row=0, column=index, sticky="nsew", padx=(0 if index == 0 else 10, 0))
            cards.grid_columnconfigure(index, weight=1, uniform="stats")
            tk.Label(
                card,
                text=icon,
                bg=palette["soft"],
                fg=palette["accent"],
                font=("Segoe UI Semibold", 13),
                width=3,
                height=1,
            ).pack(anchor="w", padx=17, pady=(17, 12))
            self._label(card, title, size=8, color=palette["muted"], weight="semibold").pack(
                anchor="w", padx=17
            )
            self._label(card, value, size=22, weight="semibold").pack(
                anchor="w", padx=17, pady=(5, 0)
            )
            self._label(card, caption, size=9, color=palette["muted"]).pack(
                anchor="w", padx=17, pady=(3, 17)
            )

        lower = tk.Frame(self.content, bg=palette["page"])
        lower.pack(fill="both", expand=True, pady=(23, 0))
        inventory_card = self._surface(lower)
        inventory_card.pack(side="left", fill="both", expand=True, padx=(0, 12))
        title_row = tk.Frame(inventory_card, bg=palette["surface"])
        title_row.pack(fill="x", padx=20, pady=(17, 13))
        self._label(title_row, "Low stock watch", size=13, weight="semibold").pack(side="left")
        self._label(
            title_row, "STOCK ≤ 5", size=8, color=palette["warning"], weight="semibold"
        ).pack(side="right")
        low_items = [
            (category, product)
            for category, product in products
            if product["Stock_Quantity"] <= 5
        ]
        if not low_items:
            self._label(
                inventory_card,
                "Everything is in good shape. No products need a restock.",
                color=palette["muted"],
                wraplength=440,
                justify="left",
            ).pack(anchor="w", padx=20, pady=20)
        else:
            for category, product in low_items[:5]:
                row = tk.Frame(inventory_card, bg=palette["surface"])
                row.pack(fill="x", padx=20, pady=8)
                self._label(row, product["Product_Name"], weight="semibold").pack(anchor="w")
                self._label(
                    row,
                    category,
                    size=9,
                    color=palette["muted"],
                ).pack(side="left")
                self._label(
                    row,
                    f"{product['Stock_Quantity']} left",
                    size=9,
                    color=palette["danger"] if not product["Stock_Quantity"] else palette["warning"],
                    weight="semibold",
                ).pack(side="right")

        actions = self._surface(lower, width=240)
        actions.pack(side="right", fill="y")
        actions.pack_propagate(False)
        self._label(actions, "Quick actions", size=13, weight="semibold").pack(
            anchor="w", padx=19, pady=(20, 7)
        )
        self._label(
            actions,
            "Keep your catalog accurate and up to date.",
            color=palette["muted"],
            wraplength=195,
            justify="left",
        ).pack(anchor="w", padx=19, pady=(0, 17))
        ttk.Button(
            actions,
            text="+   Add a product",
            style="Accent.TButton",
            command=self.open_product_form,
        ).pack(fill="x", padx=17, pady=5)
        ttk.Button(
            actions,
            text="▤   Browse products",
            style="Outline.TButton",
            command=self.show_products,
        ).pack(fill="x", padx=17, pady=5)
        ttk.Button(
            actions,
            text="⚙   Manage categories",
            style="Outline.TButton",
            command=self.open_categories,
        ).pack(fill="x", padx=17, pady=5)

    def show_products(self) -> None:
        self.current_page = "products"
        self.selected_product = None
        self._clear_content()
        self._set_page_heading("Products")
        palette = self.colors
        heading = tk.Frame(self.content, bg=palette["page"])
        heading.pack(fill="x", pady=(0, 18))
        self._label(heading, "Your products", size=23, weight="semibold").pack(anchor="w")
        self._label(
            heading,
            f"{sum(len(items) for items in self.inventory.values())} items  ·  "
            f"{len(self.inventory)} categories",
            color=palette["muted"],
        ).pack(anchor="w", pady=(4, 0))

        controls = tk.Frame(self.content, bg=palette["page"])
        controls.pack(fill="x", pady=(0, 14))
        self._label(controls, "Search", color=palette["muted"], size=9).pack(
            side="left", padx=(0, 8)
        )
        search = ttk.Entry(controls, textvariable=self.search_text, width=32)
        search.pack(side="left", ipady=2)
        allowed_filters = {"All categories", "Low stock", "Out of stock", *self.inventory}
        if self.category_filter.get() not in allowed_filters:
            self.category_filter.set("All categories")
        self.filter_box = ttk.Combobox(
            controls,
            textvariable=self.category_filter,
            values=["All categories", "Low stock", "Out of stock"]
            + sorted(self.inventory, key=str.casefold),
            state="readonly",
            width=22,
        )
        self.filter_box.pack(side="left", padx=9)
        self.filter_box.bind("<<ComboboxSelected>>", lambda _: self._populate_products())
        search.bind("<KeyRelease>", lambda _: self._populate_products())
        ttk.Button(
            controls,
            text="Categories",
            style="Outline.TButton",
            command=self.open_categories,
        ).pack(side="right")
        ttk.Button(
            controls,
            text="+  Add product",
            style="Accent.TButton",
            command=self.open_product_form,
        ).pack(side="right", padx=(0, 9))

        layout = tk.Frame(self.content, bg=palette["page"])
        layout.pack(fill="both", expand=True)
        table_card = self._surface(layout)
        table_card.pack(side="left", fill="both", expand=True, padx=(0, 13))
        detail_card = self._surface(layout, width=250)
        detail_card.pack(side="right", fill="y")
        detail_card.pack_propagate(False)

        columns = ("name", "category", "price", "stock")
        self.product_table = ttk.Treeview(
            table_card,
            columns=columns,
            show="headings",
            selectmode="browse",
        )
        for column, title, width in (
            ("name", "PRODUCT", 260),
            ("category", "CATEGORY", 120),
            ("price", "PRICE", 100),
            ("stock", "IN STOCK", 95),
        ):
            self.product_table.heading(column, text=title)
            self.product_table.column(column, width=width, anchor="w")
        self.product_table.column("price", anchor="e")
        self.product_table.column("stock", anchor="center")
        self.product_table.tag_configure("low", foreground=palette["warning"])
        self.product_table.tag_configure("out", foreground=palette["danger"])
        scrollbar = ttk.Scrollbar(
            table_card, orient="vertical", command=self.product_table.yview
        )
        self.product_table.configure(yscrollcommand=scrollbar.set)
        self.product_table.pack(side="left", fill="both", expand=True, padx=(11, 0), pady=12)
        scrollbar.pack(side="right", fill="y", padx=(0, 8), pady=12)
        self.empty_table_label = tk.Label(
            table_card,
            text="",
            bg=palette["surface"],
            fg=palette["muted"],
            font=("Segoe UI", 10),
            justify="center",
        )
        self.empty_table_label.place(relx=0.5, rely=0.5, anchor="center")
        self.product_table.bind("<<TreeviewSelect>>", self._show_selected_details)
        self.product_table.bind("<Double-1>", lambda _: self.edit_selected())

        self._label(detail_card, "Product details", size=13, weight="semibold").pack(
            anchor="w", padx=17, pady=(18, 12)
        )
        self.detail_image = tk.Label(
            detail_card,
            text="Select a product",
            bg=palette["page"],
            fg=palette["muted"],
            font=("Segoe UI", 10),
            width=24,
            height=9,
        )
        self.detail_image.pack(fill="x", padx=15, pady=(0, 13))
        self.detail_name = self._label(
            detail_card, "Choose an item from the list", size=12, weight="semibold",
            wraplength=205, justify="left"
        )
        self.detail_name.pack(anchor="w", padx=17)
        self.detail_meta = self._label(
            detail_card, "Product information will appear here.",
            size=9, color=palette["muted"], wraplength=205, justify="left"
        )
        self.detail_meta.pack(anchor="w", padx=17, pady=(6, 14))
        self.edit_button = ttk.Button(
            detail_card,
            text="Edit product",
            style="Outline.TButton",
            command=self.edit_selected,
            state="disabled",
        )
        self.edit_button.pack(fill="x", padx=15, pady=4)
        self.delete_button = ttk.Button(
            detail_card,
            text="Delete product",
            style="Danger.TButton",
            command=self.delete_selected,
            state="disabled",
        )
        self.delete_button.pack(fill="x", padx=15, pady=4)
        self._populate_products()

    def _populate_products(self) -> None:
        if not hasattr(self, "product_table") or not self.product_table.winfo_exists():
            return
        for row in self.product_table.get_children():
            self.product_table.delete(row)
        query = self.search_text.get().strip().casefold()
        chosen_filter = self.category_filter.get()
        for category, products in self.inventory.items():
            for product in products:
                stock = product["Stock_Quantity"]
                if chosen_filter == "Low stock" and not 0 < stock <= 5:
                    continue
                if chosen_filter == "Out of stock" and stock != 0:
                    continue
                if chosen_filter not in ("All categories", "Low stock", "Out of stock"):
                    if category != chosen_filter:
                        continue
                searchable = " ".join(
                    (
                        category,
                        product["Product_Name"],
                        str(product["TID"]),
                        str(product["Type"]),
                        str(product["Color"]),
                    )
                ).casefold()
                if query and query not in searchable:
                    continue
                tag = "out" if stock == 0 else "low" if stock <= 5 else ""
                self.product_table.insert(
                    "",
                    "end",
                    iid=f"{category}\u001f{product['TID']}",
                    values=(
                        product["Product_Name"],
                        category,
                        f"${product['Price']:,.2f}",
                        stock,
                    ),
                    tags=(tag,) if tag else (),
                )
        if self.product_table.get_children():
            self.empty_table_label.place_forget()
        else:
            has_inventory = any(self.inventory.values())
            self.empty_table_label.configure(
                text=(
                    "No products match these filters."
                    if has_inventory
                    else "Your inventory is empty. Add a product to get started."
                )
            )
            self.empty_table_label.place(relx=0.5, rely=0.5, anchor="center")
        self._clear_product_details()

    def _clear_product_details(self) -> None:
        self.selected_product = None
        self.detail_image.configure(image="", text="Select a product")
        self.detail_image.image = None
        self.detail_name.configure(text="Choose an item from the list")
        self.detail_meta.configure(text="Product information will appear here.")
        self.edit_button.configure(state="disabled")
        self.delete_button.configure(state="disabled")

    def _show_selected_details(self, _: tk.Event[Any] | None = None) -> None:
        selected = self.product_table.selection()
        if not selected:
            self._clear_product_details()
            return
        category, raw_id = selected[0].rsplit("\u001f", 1)
        product_id = int(raw_id)
        product = next(
            item for item in self.inventory[category] if item["TID"] == product_id
        )
        self.selected_product = (category, product_id)
        image = self._load_product_image(category, product)
        if image is None:
            self.detail_image.configure(image="", text="Product photo")
            self.detail_image.image = None
        else:
            self.detail_image.configure(image=image, text="")
            self.detail_image.image = image
        stock = product["Stock_Quantity"]
        details = (
            f"{category}  ·  ID {product_id}\n"
            f"Price: ${product['Price']:,.2f}\n"
            f"Stock: {stock} units\n"
            f"Type: {self._as_text(product['Type'])}\n"
            f"Colors: {self._as_text(product['Color'])}"
        )
        self.detail_name.configure(text=product["Product_Name"])
        self.detail_meta.configure(text=details)
        self.edit_button.configure(state="normal")
        self.delete_button.configure(state="normal")

    def _load_product_image(
        self, category: str, product: dict[str, Any]
    ) -> tk.PhotoImage | None:
        text = f"{category} {product['Product_Name']} {product['Type']}".casefold()
        image_key = next(
            (key for key in ("keyboard", "charger", "headphone") if key in text),
            "device",
        )
        if image_key in self.image_cache:
            return self.image_cache[image_key]
        image_path = ASSET_DIRECTORY / f"{image_key}.png"
        if not image_path.is_file():
            image_path = ASSET_DIRECTORY / "device.png"
            image_key = "device"
            if not image_path.is_file():
                return None
        try:
            image = tk.PhotoImage(file=str(image_path))
        except tk.TclError as error:
            self._notify(f"Could not load {image_path.name}: {error}")
            return None
        factor = max(1, (max(image.width(), image.height()) + 219) // 220)
        image = image.subsample(factor, factor)
        self.image_cache[image_key] = image
        return image

    @staticmethod
    def _as_text(value: Any) -> str:
        return ", ".join(value) if isinstance(value, list) else str(value)

    def open_product_form(
        self,
        product: dict[str, Any] | None = None,
        category: str | None = None,
    ) -> None:
        is_edit = product is not None
        if product is not None and category is None:
            category = next(
                name
                for name, items in self.inventory.items()
                if product in items
            )
        palette = self.colors
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit product" if is_edit else "Add product")
        dialog.configure(bg=palette["page"])
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        form = self._surface(dialog)
        form.pack(fill="both", expand=True, padx=18, pady=18)
        self._label(
            form,
            "Update product details" if is_edit else "Add to your catalog",
            size=18,
            weight="semibold",
        ).grid(row=0, column=0, columnspan=2, sticky="w", padx=22, pady=(20, 4))
        self._label(
            form,
            "Changes are checked and saved to your inventory file.",
            color=palette["muted"],
            size=9,
        ).grid(row=1, column=0, columnspan=2, sticky="w", padx=22, pady=(0, 15))

        values = {
            "Product name": product["Product_Name"] if product else "",
            "Category": category or "",
            "Price": str(product["Price"]) if product else "",
            "Stock quantity": str(product["Stock_Quantity"]) if product else "",
            "Colors (comma separated)": self._as_text(product["Color"]) if product else "",
            "Type / specifications": self._as_text(product["Type"]) if product else "",
        }
        inputs: dict[str, tk.Widget] = {}
        for row, (label, value) in enumerate(values.items(), start=2):
            self._label(form, label, size=9, color=palette["muted"], weight="semibold").grid(
                row=row, column=0, sticky="w", padx=(22, 12), pady=6
            )
            if label == "Category":
                field: tk.Widget = ttk.Combobox(
                    form,
                    values=sorted(self.inventory, key=str.casefold),
                    width=31,
                )
            else:
                field = ttk.Entry(form, width=34)
            field.grid(row=row, column=1, sticky="ew", padx=(0, 22), pady=6)
            if value:
                field.insert(0, value)
            inputs[label] = field

        buttons = tk.Frame(form, bg=palette["surface"])
        buttons.grid(row=8, column=0, columnspan=2, sticky="e", padx=22, pady=(15, 20))
        ttk.Button(
            buttons,
            text="Cancel",
            style="Outline.TButton",
            command=dialog.destroy,
        ).pack(side="left", padx=(0, 9))

        def save_form() -> None:
            try:
                category_value = inputs["Category"].get().strip()
                changes = {
                    "Product_Name": inputs["Product name"].get(),
                    "Price": inputs["Price"].get(),
                    "Stock_Quantity": inputs["Stock quantity"].get(),
                    "Color": inputs["Colors (comma separated)"].get(),
                    "Type": inputs["Type / specifications"].get(),
                }
                if is_edit and product is not None and category is not None:
                    update_product(
                        self.inventory,
                        category,
                        product["TID"],
                        changes,
                    )
                    notice = "Product updated and saved."
                else:
                    create_product(
                        self.inventory,
                        category_value,
                        changes["Product_Name"],
                        changes["Price"],
                        changes["Stock_Quantity"],
                        changes["Color"],
                        changes["Type"],
                    )
                    notice = "Product added and saved."
            except InventoryStorageError as error:
                messagebox.showerror("Check product details", str(error), parent=dialog)
                return
            dialog.destroy()
            self._refresh_current_page()
            self._notify(notice)

        ttk.Button(
            buttons,
            text="Save changes" if is_edit else "Add product",
            style="Accent.TButton",
            command=save_form,
        ).pack(side="left")
        dialog.bind("<Return>", lambda _: save_form())
        dialog.bind("<Escape>", lambda _: dialog.destroy())
        dialog.update_idletasks()
        width, height = dialog.winfo_reqwidth(), dialog.winfo_reqheight()
        x = self.root.winfo_rootx() + (self.root.winfo_width() - width) // 2
        y = self.root.winfo_rooty() + (self.root.winfo_height() - height) // 2
        dialog.geometry(f"+{x}+{y}")
        first_input = inputs["Product name"]
        first_input.focus_set()

    def edit_selected(self) -> None:
        if self.selected_product is None:
            return
        category, product_id = self.selected_product
        product = next(
            item for item in self.inventory[category] if item["TID"] == product_id
        )
        self.open_product_form(product, category)

    def delete_selected(self) -> None:
        if self.selected_product is None:
            return
        category, product_id = self.selected_product
        product = next(
            item for item in self.inventory[category] if item["TID"] == product_id
        )
        confirmed = messagebox.askyesno(
            "Delete product?",
            f"Delete {product['Product_Name']} from {category}?\nThis cannot be undone.",
            parent=self.root,
        )
        if not confirmed:
            return
        try:
            deleted = delete_product(self.inventory, category, product_id)
        except InventoryStorageError as error:
            messagebox.showerror("Could not delete product", str(error), parent=self.root)
            return
        self._refresh_current_page()
        self._notify(f"{deleted['Product_Name']} was deleted.")

    def open_categories(self) -> None:
        palette = self.colors
        dialog = tk.Toplevel(self.root)
        dialog.title("Manage categories")
        dialog.configure(bg=palette["page"])
        dialog.geometry("440x470")
        dialog.minsize(390, 390)
        dialog.transient(self.root)
        dialog.grab_set()
        card = self._surface(dialog)
        card.pack(fill="both", expand=True, padx=18, pady=18)
        self._label(card, "Manage categories", size=18, weight="semibold").pack(
            anchor="w", padx=20, pady=(19, 3)
        )
        self._label(
            card,
            "Rename a category or remove it and all its products.",
            color=palette["muted"],
            size=9,
        ).pack(anchor="w", padx=20, pady=(0, 13))
        category_list = tk.Listbox(
            card,
            bg=palette["page"],
            fg=palette["text"],
            selectbackground=palette["soft"],
            selectforeground=palette["accent"],
            relief="flat",
            highlightthickness=0,
            font=("Segoe UI", 10),
            activestyle="none",
        )
        category_list.pack(fill="both", expand=True, padx=20, pady=(0, 13))

        def refresh_categories(select: str | None = None) -> None:
            category_list.delete(0, tk.END)
            for name in sorted(self.inventory, key=str.casefold):
                category_list.insert(tk.END, name)
            if select is not None:
                values = category_list.get(0, tk.END)
                if select in values:
                    index = values.index(select)
                    category_list.selection_set(index)
                    category_list.activate(index)

        def selected_category() -> str | None:
            selected = category_list.curselection()
            return category_list.get(selected[0]) if selected else None

        def rename_selected() -> None:
            old_name = selected_category()
            if old_name is None:
                messagebox.showinfo("Select a category", "Choose a category first.", parent=dialog)
                return
            new_name = simpledialog.askstring(
                "Rename category",
                "New category name:",
                initialvalue=old_name,
                parent=dialog,
            )
            if new_name is None:
                return
            try:
                saved_name = rename_category(self.inventory, old_name, new_name)
            except InventoryStorageError as error:
                messagebox.showerror("Could not rename category", str(error), parent=dialog)
                return
            refresh_categories(saved_name)
            self._refresh_current_page()
            self._notify(f"Category renamed to {saved_name}.")

        def remove_selected() -> None:
            name = selected_category()
            if name is None:
                messagebox.showinfo("Select a category", "Choose a category first.", parent=dialog)
                return
            count = len(self.inventory[name])
            confirmed = messagebox.askyesno(
                "Delete category?",
                f"Delete {name!r} and its {count} product(s)?\nThis cannot be undone.",
                parent=dialog,
            )
            if not confirmed:
                return
            try:
                delete_category(self.inventory, name)
            except InventoryStorageError as error:
                messagebox.showerror("Could not delete category", str(error), parent=dialog)
                return
            refresh_categories()
            self._refresh_current_page()
            self._notify(f"Category {name} was deleted.")

        refresh_categories()
        actions = tk.Frame(card, bg=palette["surface"])
        actions.pack(fill="x", padx=20, pady=(0, 18))
        ttk.Button(
            actions, text="Rename", style="Outline.TButton", command=rename_selected
        ).pack(side="left")
        ttk.Button(
            actions, text="Delete", style="Danger.TButton", command=remove_selected
        ).pack(side="left", padx=8)
        ttk.Button(
            actions, text="Done", style="Accent.TButton", command=dialog.destroy
        ).pack(side="right")
        dialog.bind("<Escape>", lambda _: dialog.destroy())

    def toggle_theme(self) -> None:
        self.dark_mode = not self.dark_mode
        self.theme_button.configure(
            text="☀  Light mode" if self.dark_mode else "◐  Dark mode"
        )
        for widget in self.shell.winfo_children():
            widget.destroy()
        self._build_shell()
        self._refresh_current_page()

    def _refresh_current_page(self) -> None:
        if self.current_page == "products":
            self.show_products()
        else:
            self.show_dashboard()

    def _notify(self, message: str) -> None:
        self.status.configure(text=message, fg=self.colors["success"])
        self.root.after(
            4000,
            lambda: self.status.configure(
                text="All changes are saved automatically",
                fg=self.colors["muted"],
            )
            if self.status.winfo_exists()
            else None,
        )


def run_app() -> None:
    """Launch the StoreFlow desktop application."""
    root = tk.Tk()
    StoreManagerApp(root)
    root.mainloop()
