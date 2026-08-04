"""
Inventory Management System (Dictionary-Based)
-----------------------------------------------
A comprehensive Python Inventory Management System using dictionary data structures,
complete with persistence (JSON saving/loading), full CRUD operations, sales processing,
low-stock warnings, input validation, and inventory analytics.
"""

import json
import os

# Set absolute path for data persistence relative to this script
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "inventory_data.json")


def get_default_inventory() -> dict:
    """Returns initial sample inventory dataset."""
    return {
        "101": {
            "name": "Laptop",
            "category": "Electronics",
            "price": 65000.0,
            "quantity": 12,
            "reorder_level": 3
        },
        "102": {
            "name": "Smartphone",
            "category": "Electronics",
            "price": 25000.0,
            "quantity": 5,
            "reorder_level": 5
        },
        "103": {
            "name": "Wireless Mouse",
            "category": "Accessories",
            "price": 850.0,
            "quantity": 25,
            "reorder_level": 8
        },
        "104": {
            "name": "Office Chair",
            "category": "Furniture",
            "price": 7500.0,
            "quantity": 2,
            "reorder_level": 4
        },
        "105": {
            "name": "USB-C Cable",
            "category": "Accessories",
            "price": 350.0,
            "quantity": 0,
            "reorder_level": 10
        }
    }


def load_inventory(filename: str = DATA_FILE) -> dict:
    """Loads inventory dictionary from a JSON file. If file does not exist, returns sample data."""
    if os.path.exists(filename):
        try:
            with open(filename, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
        except (json.JSONDecodeError, IOError) as e:
            print(f"\n[!] Warning: Could not read '{filename}' ({e}). Loading default sample data.")
    
    # Save initial default data to file
    default_data = get_default_inventory()
    save_inventory(default_data, filename)
    return default_data


def save_inventory(inventory: dict, filename: str = DATA_FILE) -> bool:
    """Saves the inventory dictionary to a JSON file."""
    try:
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(inventory, f, indent=4)
        return True
    except IOError as e:
        print(f"\n[!] Error saving inventory: {e}")
        return False


def get_stock_status(quantity: int, reorder_level: int) -> str:
    """Determines the status tag for an item."""
    if quantity <= 0:
        return "OUT OF STOCK"
    elif quantity <= reorder_level:
        return "LOW STOCK"
    else:
        return "IN STOCK"


def truncate(text: str, max_len: int) -> str:
    """Truncates text nicely if it exceeds max length."""
    text_str = str(text)
    if len(text_str) > max_len:
        return text_str[:max_len - 2] + ".."
    return text_str


def view_all_items(inventory: dict):
    """Displays all inventory items in a perfectly formatted table."""
    if not inventory:
        print("\n[!] Inventory is completely empty.")
        return

    print("\n" + "=" * 95)
    print(f"{'ID':<6} {'Name':<22} {'Category':<16} {'Price (Rs)':<12} {'Qty':<6} {'Total Value (Rs)':<16} {'Status':<12}")
    print("=" * 95)

    total_value = 0.0
    for item_id, details in inventory.items():
        name = truncate(details.get("name", "N/A"), 20)
        category = truncate(details.get("category", "General"), 14)
        price = float(details.get("price", 0.0))
        qty = int(details.get("quantity", 0))
        reorder = int(details.get("reorder_level", 0))
        item_total = price * qty
        total_value += item_total
        status = get_stock_status(qty, reorder)

        print(f"{truncate(item_id, 5):<6} {name:<22} {category:<16} {price:<12.2f} {qty:<6} {item_total:<16.2f} {status:<12}")

    print("=" * 95)
    print(f" Total Unique Items: {len(inventory)} | Total Inventory Valuation: Rs {total_value:,.2f}")
    print("=" * 95)


def add_item(inventory: dict, item_id: str, name: str, category: str, price: float, quantity: int, reorder_level: int) -> bool:
    """Adds a new item to the inventory dictionary."""
    if item_id in inventory:
        print(f"\n[!] Error: Item ID '{item_id}' already exists! Use update option to change details.")
        return False

    inventory[item_id] = {
        "name": name,
        "category": category,
        "price": float(price),
        "quantity": int(quantity),
        "reorder_level": int(reorder_level)
    }
    print(f"\n[OK] Item '{name}' (ID: {item_id}) added successfully!")
    return True


def search_item(inventory: dict, query: str):
    """Searches for items by ID, Name, or Category (case-insensitive)."""
    query_lower = query.strip().lower()
    matches = {}

    for item_id, details in inventory.items():
        name = str(details.get("name", "")).lower()
        category = str(details.get("category", "")).lower()
        
        if query_lower in item_id.lower() or query_lower in name or query_lower in category:
            matches[item_id] = details

    if matches:
        print(f"\n--- Search Results for '{query}' ---")
        view_all_items(matches)
    else:
        print(f"\n[!] No items found matching '{query}'.")


def update_item(inventory: dict, item_id: str):
    """Updates an existing item's properties."""
    if item_id not in inventory:
        print(f"\n[!] Item ID '{item_id}' not found in inventory.")
        return

    item = inventory[item_id]
    print(f"\n--- Updating Item ID: {item_id} ({item['name']}) ---")
    print("Press Enter without typing to keep existing value.")

    new_name = input(f"New Name [{item['name']}]: ").strip()
    if new_name:
        item["name"] = new_name

    new_cat = input(f"New Category [{item['category']}]: ").strip()
    if new_cat:
        item["category"] = new_cat

    # Price validation
    while True:
        price_input = input(f"New Price [{item['price']}]: ").strip()
        if not price_input:
            break
        try:
            val = float(price_input)
            if val < 0:
                print("[!] Price cannot be negative. Try again.")
                continue
            item["price"] = val
            break
        except ValueError:
            print("[!] Invalid price number. Try again.")

    # Quantity validation
    while True:
        qty_input = input(f"New Quantity [{item['quantity']}]: ").strip()
        if not qty_input:
            break
        try:
            val = int(qty_input)
            if val < 0:
                print("[!] Quantity cannot be negative. Try again.")
                continue
            item["quantity"] = val
            break
        except ValueError:
            print("[!] Invalid quantity integer. Try again.")

    # Reorder level validation
    while True:
        reorder_input = input(f"New Reorder Level [{item['reorder_level']}]: ").strip()
        if not reorder_input:
            break
        try:
            val = int(reorder_input)
            if val < 0:
                print("[!] Reorder level cannot be negative. Try again.")
                continue
            item["reorder_level"] = val
            break
        except ValueError:
            print("[!] Invalid reorder level integer. Try again.")

    print(f"\n[OK] Item ID '{item_id}' updated successfully!")


def process_sale(inventory: dict, item_id: str, sell_qty: int):
    """Processes a sale by reducing item stock quantity."""
    if item_id not in inventory:
        print(f"\n[!] Item ID '{item_id}' not found.")
        return

    item = inventory[item_id]
    current_stock = item["quantity"]

    if sell_qty <= 0:
        print("\n[!] Quantity sold must be greater than zero.")
        return

    if sell_qty > current_stock:
        print(f"\n[!] Insufficient stock! Available: {current_stock}, Requested: {sell_qty}")
        return

    item["quantity"] -= sell_qty
    total_bill = sell_qty * item["price"]

    print("\n" + "=" * 45)
    print("           RECEIPT / SALE SUMMARY")
    print("=" * 45)
    print(f" Item Name:     {item['name']}")
    print(f" Unit Price:    Rs {item['price']:.2f}")
    print(f" Quantity Sold: {sell_qty}")
    print(f" Total Amount:  Rs {total_bill:.2f}")
    print(f" Remaining Qty: {item['quantity']}")
    print("=" * 45)

    if item["quantity"] <= item["reorder_level"]:
        print(f"[!] Warning: Item '{item['name']}' is now at or below reorder level ({item['quantity']} remaining)!")


def delete_item(inventory: dict, item_id: str) -> bool:
    """Removes an item from the inventory."""
    if item_id not in inventory:
        print(f"\n[!] Item ID '{item_id}' not found.")
        return False

    item_name = inventory[item_id]["name"]
    confirm = input(f"Are you sure you want to delete '{item_name}' (ID: {item_id})? (y/n): ").strip().lower()
    if confirm == 'y':
        del inventory[item_id]
        print(f"\n[OK] Item '{item_name}' deleted successfully!")
        return True
    else:
        print("\n[i] Deletion cancelled.")
        return False


def low_stock_warning(inventory: dict):
    """Displays all items that are at or below their reorder level."""
    low_stock_items = {
        item_id: details
        for item_id, details in inventory.items()
        if details.get("quantity", 0) <= details.get("reorder_level", 0)
    }

    if low_stock_items:
        print("\n[!] WARNING: The following items need reordering!")
        view_all_items(low_stock_items)
    else:
        print("\n[OK] All items are sufficiently stocked!")


def inventory_summary(inventory: dict):
    """Displays executive summary and statistical insights of the inventory."""
    if not inventory:
        print("\n[!] Inventory is empty.")
        return

    total_items = len(inventory)
    total_qty = sum(int(item.get("quantity", 0)) for item in inventory.values())
    total_val = sum(float(item.get("price", 0)) * int(item.get("quantity", 0)) for item in inventory.values())

    out_of_stock = sum(1 for item in inventory.values() if int(item.get("quantity", 0)) == 0)
    low_stock = sum(1 for item in inventory.values() if 0 < int(item.get("quantity", 0)) <= int(item.get("reorder_level", 0)))

    most_expensive = max(inventory.values(), key=lambda x: float(x.get("price", 0)))
    highest_stock_item = max(inventory.values(), key=lambda x: int(x.get("quantity", 0)))

    print("\n" + "=" * 50)
    print("         INVENTORY EXECUTIVE SUMMARY")
    print("=" * 50)
    print(f" Total Unique Products:  {total_items}")
    print(f" Total Units in Stock:   {total_qty}")
    print(f" Total Inventory Value:  Rs {total_val:,.2f}")
    print(f" Low Stock Items:        {low_stock}")
    print(f" Out of Stock Items:     {out_of_stock}")
    print("-" * 50)
    print(f" Highest Priced Item:    {most_expensive['name']} (Rs {float(most_expensive['price']):,.2f})")
    print(f" Highest Quantity Item:  {highest_stock_item['name']} ({highest_stock_item['quantity']} units)")
    print("=" * 50)


def prompt_positive_float(prompt_text: str) -> float:
    """Helper to prompt for positive float input."""
    while True:
        try:
            val = float(input(prompt_text))
            if val < 0:
                print("[!] Value cannot be negative. Please try again.")
                continue
            return val
        except ValueError:
            print("[!] Invalid number format. Please try again.")


def prompt_positive_int(prompt_text: str) -> int:
    """Helper to prompt for positive integer input."""
    while True:
        try:
            val = int(input(prompt_text))
            if val < 0:
                print("[!] Value cannot be negative. Please try again.")
                continue
            return val
        except ValueError:
            print("[!] Invalid integer format. Please try again.")


def display_menu():
    """Prints the main interactive menu."""
    print("\n" + "*" * 52)
    print("    INVENTORY MANAGEMENT SYSTEM (DICTIONARY)")
    print("*" * 52)
    print(" 1. View All Items")
    print(" 2. Add New Item")
    print(" 3. Search Item")
    print(" 4. Update Item Details")
    print(" 5. Process Sale (Sell Item)")
    print(" 6. Delete Item")
    print(" 7. Low Stock Alerts")
    print(" 8. Inventory Summary & Analytics")
    print(" 9. Reset Inventory to Default Sample Data")
    print("10. Save & Exit")
    print("*" * 52)


def pause():
    """Pauses terminal output for user readability."""
    input("\nPress Enter to return to main menu...")


def main():
    """Main interactive terminal loop."""
    inventory = load_inventory(DATA_FILE)

    while True:
        display_menu()
        choice = input("Enter your choice (1-10): ").strip()

        if choice == "1":
            view_all_items(inventory)
            pause()

        elif choice == "2":
            print("\n--- Add New Inventory Item ---")
            item_id = input("Enter Item ID (e.g. 106): ").strip()
            if not item_id:
                print("[!] Item ID cannot be empty.")
                pause()
                continue

            if item_id in inventory:
                print(f"[!] Error: Item ID '{item_id}' already exists!")
                pause()
                continue

            name = input("Enter Item Name: ").strip()
            if not name:
                print("[!] Item Name cannot be empty.")
                pause()
                continue

            category = input("Enter Category: ").strip() or "General"
            price = prompt_positive_float("Enter Price (Rs): ")
            quantity = prompt_positive_int("Enter Initial Quantity: ")
            reorder_level = prompt_positive_int("Enter Reorder Threshold Quantity: ")

            add_item(inventory, item_id, name, category, price, quantity, reorder_level)
            save_inventory(inventory, DATA_FILE)
            pause()

        elif choice == "3":
            query = input("\nEnter Item ID, Name, or Category to search: ").strip()
            if query:
                search_item(inventory, query)
            else:
                print("[!] Search query cannot be empty.")
            pause()

        elif choice == "4":
            item_id = input("\nEnter Item ID to update: ").strip()
            if item_id:
                update_item(inventory, item_id)
                save_inventory(inventory, DATA_FILE)
            pause()

        elif choice == "5":
            item_id = input("\nEnter Item ID to sell: ").strip()
            if item_id in inventory:
                qty = prompt_positive_int(f"Enter quantity to sell for '{inventory[item_id]['name']}': ")
                process_sale(inventory, item_id, qty)
                save_inventory(inventory, DATA_FILE)
            else:
                print(f"[!] Item ID '{item_id}' not found.")
            pause()

        elif choice == "6":
            item_id = input("\nEnter Item ID to delete: ").strip()
            if item_id:
                if delete_item(inventory, item_id):
                    save_inventory(inventory, DATA_FILE)
            pause()

        elif choice == "7":
            low_stock_warning(inventory)
            pause()

        elif choice == "8":
            inventory_summary(inventory)
            pause()

        elif choice == "9":
            confirm = input("\nAre you sure you want to reset inventory to sample data? (y/n): ").strip().lower()
            if confirm == 'y':
                inventory = get_default_inventory()
                save_inventory(inventory, DATA_FILE)
                print("[OK] Inventory reset to default sample dataset.")
            pause()

        elif choice == "10":
            save_inventory(inventory, DATA_FILE)
            print("\n[OK] Inventory data saved. Thank you for using Inventory Management System!")
            break

        else:
            print("\n[!] Invalid choice! Please enter a number between 1 and 10.")


if __name__ == "__main__":
    main()
