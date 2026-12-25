# StoreFlow inventory desktop app

StoreFlow turns the original terminal-based inventory manager into a Windows
desktop application. It uses Python's built-in Tkinter widgets and keeps
inventory in `Admin/store_inventory.json`; no web connection, database, or
third-party Python package is needed at runtime.

## Run and test

1. Install Python 3.10 or later from [python.org](https://www.python.org/).
   On Windows, select the option to install Tcl/Tk if the installer offers it.
2. From the project folder, start the app:

   ```powershell
   py run_app.py
   ```

   The older entry point works too:

   ```powershell
   py Admin\Invertory_Management.py
   ```

3. Run the inventory-operation tests:

   ```powershell
   py -m unittest discover -s Admin -p "test_*.py"
   ```

The JSON file is created from the sample inventory on first launch. Keep a
backup before manually editing or moving it. The app displays an error rather
than replacing an unreadable or invalid inventory file.

## What changed

### Application entry points

- `run_app.py` is the project-root launcher. It imports `run_app()` from the
  desktop UI and starts the Tk event loop.
- `Admin/Invertory_Management.py` remains a compatible launcher for people
  who already start the project from the `Admin` folder. Importing the module
  does not unexpectedly open a window.
- `Admin/Desktop_App.py` contains the complete desktop interface and keeps
  screen behavior separate from JSON validation and persistence.
- The previous command-line CRUD modules remain in `Admin/` for reference;
  both launchers now start the desktop UI, which uses the validated operations
  in `Data.py`.

### Desktop interface and controls

`StoreManagerApp` owns the root window, pages, dialogs, state, and event
handlers. The interface contains a persistent navigation sidebar, a responsive
header, a light/dark theme switch, hover/active button states, a short
window fade-in, and a save-status message.

- `__init__` loads and validates the inventory before showing the window;
  `_build_shell` creates the shared navigation, header, and styles. The
  navigation actions switch pages, and the active page is highlighted.
- `_fade_in` applies the optional window entrance effect. `_surface` and
  `_label` keep the app's card and typography styles consistent.
  `_clear_content` and `_set_page_heading` update shared page layout.
- `show_dashboard` calculates the overview metrics and builds the low-stock
  panel and quick actions.
- `show_products` builds the inventory table, search/filter controls, and
  product details panel. `_populate_products` applies the search and stock or
  category filters; `_show_selected_details` enables actions for the selected
  row.
- `_load_product_image` chooses and caches a bundled thumbnail.
  `_as_text` displays either stored text or lists of colors/specifications.
- `open_product_form` builds the add/edit dialog and sends its form values to
  the data validation functions. `edit_selected` and `delete_selected` route
  the selected row to the corresponding operation; destructive actions ask
  for confirmation first.
- `open_categories` builds the category list and its rename/delete actions.
- `toggle_theme` rebuilds the current page with the alternate palette.
  `_refresh_current_page` restores the current screen after a change, and
  `_notify` displays short-lived save feedback.
- `run_app` creates the Tk root and enters the event loop.

- **Overview** shows product count, total units, stock value, and items with
  five or fewer units. Quick actions open the product form, product list, and
  category manager.
- **Products** shows an inventory table. Search checks category, product name,
  ID, type, and colors. The filter can show a category, low stock, or
  out-of-stock products. Selecting a row loads its details and available local
  photo. Double-clicking a row opens the edit form.
- **Add product** opens a form for product name, category, price, quantity,
  colors, and specifications. Entering a new category creates that category
  with the product.
- **Edit product** uses the same validated form to update the selected product.
- **Delete product** requires confirmation and leaves the category in place.
- **Categories** lets the user rename a category or remove it and all its
  products, with a confirmation before deletion.
- **Light/dark mode** restyles the application and refreshes the current page.

The modal forms support Enter to save and Escape to close. Invalid inputs and
file errors are displayed next to the action that failed; failed saves do not
silently report success.

### Inventory data and validation

`Admin/Data.py` retains the JSON schema and atomic UTF-8 save behavior. It now
also checks that prices are finite and greater than zero, quantities are
non-negative whole numbers, and product names, colors, and types are not blank.
Existing category-specific product IDs and the original sample inventory are
preserved.

`_validate_inventory` checks the complete JSON structure; `load_products`
validates data when opening the file, and `save_products` validates and writes
the replacement file atomically. `InventoryStorageError` is the explicit
failure type surfaced to the UI.

The UI uses these validated operations instead of changing the live inventory
first:

- `_validated_price` and `_validated_stock` parse and check numeric form values.
- `_text_list` converts comma-separated colors/specifications into trimmed
  lists.
- `_unique_product_name` prevents duplicate names within a category.
- `_category_name` and `_product` resolve category/product selections without
  case-sensitive category lookup.
- `_commit_inventory` writes a candidate inventory first, and only updates
  live state after the save succeeds.
- `create_product`, `update_product`, `delete_product`, `rename_category`, and
  `delete_category` implement the user-facing inventory operations.

`Admin/Positive_V_F.py` also tightens the original terminal input helpers:
prices reject infinity/NaN, and stock values must be whole numbers rather than
decimal floats.

### Product photos

The app loads bundled PNG photos from `Admin/assets/` so product details still
show imagery when offline. Category/product names containing “keyboard”,
“charger”, or “headphone” select a matching photo; other products use the
device-photo fallback when present. The image files are sourced from
[Unsplash](https://unsplash.com/license), which permits their use under the
Unsplash License:

- Keyboard: `photo-1595225476474-87563907a212`
- Charger: `photo-1609091839311-d5365f9ff1c5`
- Headphones: `photo-1505740420928-5e560c06d30e`
- General device fallback: `photo-1519389950473-47ba0277781c`

### Tests

`Admin/test_inventory.py` checks product creation and ID assignment, duplicate
names, stock validation (including zero stock), updates and category renames,
deletions, JSON round-trips, and that a failed disk save does not alter live
inventory. It also checks that the original terminal input helpers retry
invalid price and quantity entries.

## Scope note

The existing project contained an inventory manager, so this application
focuses on inventory and category management. It does not add point-of-sale,
orders, invoicing, staff accounts, or cloud synchronization.

## Project layout

```text
run_app.py                  Root desktop-app launcher
PROJECT_GUIDE.md            Setup, behavior, architecture, and change guide
Admin/
  Desktop_App.py            Tkinter screens, forms, and UI actions
  Data.py                   Inventory validation, persistence, CRUD operations
  Positive_V_F.py           Input validation shared with legacy terminal helpers
  Invertory_Management.py   Compatible desktop-app launcher
  store_inventory.json      Local inventory data (created on first run)
  assets/                   Offline product photos
  test_inventory.py         Standard-library inventory tests
```
