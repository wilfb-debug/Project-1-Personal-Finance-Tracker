from storage import load_transactions, save_transactions
from datetime import date, datetime

CURRENCY = "£" 
transactions = load_transactions()

def filter_transactions(tx_list, category=None, month=None):
    """Return matching transactions filtered by category or month (MM-YYYY)."""
    if category:
        return [t for t in tx_list if t["category"].lower() == category.lower()]
    if month:
        return [t for t in tx_list if t.get("date", "").endswith(month)]
    return tx_list

def calculate_balance(tx_list):
    """Calculate net balance from a list of transactions."""
    balance = 0.0
    for t in tx_list:
        if t["type"] == "income":
            balance += t["amount"]
        else:
            balance -= t["amount"]
    return balance

def get_category_totals(tx_list):
    """Return two dictionaries: (income_totals, expense_totals)."""
    income_totals = {}
    expense_totals = {}
    for t in tx_list:
        cat = t["category"].capitalize()
        if t["type"] == "income":
            income_totals[cat] = income_totals.get(cat, 0.0) + t["amount"]
        else:
            expense_totals[cat] = expense_totals.get(cat, 0.0) + t["amount"]
    return income_totals, expense_totals


def add_transaction():
    # 1. Always ask for Amount first, and validate positive, finite amount
    while True:
        try:
            amount = float(input("Enter amount: ").strip())
            if amount <= 0:
                raise ValueError("Amount must be greater than 0.")
            break
        except ValueError as e:
            print(f"Invalid input! {e} Please enter a positive number (e.g., 50 or 12.50).")

    # 2. Ask for Type (income or expense) before Category
    while True:
        trans_type = input("Is this 'income' or 'expense'?: ").strip().lower()
        if trans_type in ["income", "expense"]:
            break
        print("Invalid type! Please type strictly 'income' or 'expense'.")

    # 3. Ask for Category (showing previous categories, blocking 'income'/'expense')
    existing_categories = list(
        dict.fromkeys(
            t["category"].capitalize()
            for t in transactions
            if t["category"].lower() not in ["income", "expense"]
        )
    )

    while True:
        if existing_categories:
            print("\nPrevious categories:")
            for idx, cat in enumerate(existing_categories, start=1):
                print(f"  {idx}. {cat}")
            cat_input = input("Pick a category number above or type a new category (e.g., Food, Rent, Salary): ").strip()

            if cat_input.isdigit():
                choice_idx = int(cat_input) - 1
                if 0 <= choice_idx < len(existing_categories):
                    category = existing_categories[choice_idx]
                    break
                else:
                    print("Invalid number. Pick a number from the list or type a new category.")
                    continue
        else:
            cat_input = input("Enter category (e.g., Food, Rent, Salary): ").strip()

        if not cat_input:
            print("Category cannot be blank. Please enter a category.")
        elif not any(char.isalpha() for char in cat_input):
            print("Invalid category! Please enter a text name (e.g., Food, Rent), not just numbers.")
        elif cat_input.lower() in ["income", "expense"]:
            print("That's the transaction type! Please enter a specific category like Food, Rent, or Salary.")
        else:
            category = cat_input.capitalize()
            break

    # 4. Date in DD-MM-YYYY format
    while True:
        date_input = input("Enter date (DD-MM-YYYY) or press Enter for today: ").strip()
        if not date_input:
            date_str = datetime.now().strftime("%d-%m-%Y")
            break
        try:
            datetime.strptime(date_input, "%d-%m-%Y")
            date_str = date_input
            break
        except ValueError:
            print("Invalid date format! Please enter date in DD-MM-YYYY format (e.g., 12-12-2023).")

    transaction = {
        "amount": amount,
        "category": category,
        "type": trans_type,
        "date": date_str,
    }

    transactions.append(transaction)
    save_transactions(transactions)
    print(f"\nSuccess! Added and saved {trans_type} of {CURRENCY}{amount:.2f} under '{category}' on {date_str}.")

def view_transactions():
    if not transactions:
        print("No transactions found.")
        return

    print("\nFilter options: [A]ll | [C]ategory | [M]onth (MM-YYYY)")
    filter_choice = input("Choose filter (press Enter for All): ").strip().lower()

    if filter_choice == "c":
        target_cat = input("Enter category to filter by: ").strip().lower()
        filtered = [t for t in transactions if t["category"].lower() == target_cat]
    elif filter_choice == "m":
        target_month = input("Enter month (MM-YYYY, e.g., 11-2026): ").strip()
        filtered = [t for t in transactions if t.get("date", "").endswith(target_month)]
    else:
        filtered = [t for t in transactions]

    if not filtered:
        print("No matching transactions found.")
        return

    print("\n--- Filtered Transactions ---" )
    for t in filtered:
        date_display = t.get("date", "N/A")
        print(f"[{date_display}] {t['type'].capitalize()}: {CURRENCY}{t['amount']:.2f} - Category: {t['category']}")    

    balance = calculate_balance(filtered)
    print(f"\nFiltered Net Balance: {CURRENCY}{balance:.2f}")

def category_summary():
    if not transactions:
        print("No transactions found.")
        return

    income_totals, expense_totals = get_category_totals(transactions)

    print("\n--- Summary by Category ---")
    if income_totals:
        print("Income:")
        for category, total in income_totals.items():
            print(f"  {category}: +{CURRENCY}{total:.2f}")

    if expense_totals:
        print("Expenses:")
        for category, total in expense_totals.items():
            print(f"  {category}: -{CURRENCY}{total:.2f}")

def delete_transaction():
    if not transactions:
        print("No transactions to delete.")
        return

    print("\n--- Select a Transaction to Delete ---")
    for idx, t in enumerate(transactions, start=1):
        date_display = t.get("date", "N/A")
        print(f"{idx}. [{date_display}] {t['type'].capitalize()}: {CURRENCY}{t['amount']:.2f} - {t['category']}")

    while True:
        choice = input("\nEnter the number to delete (or 'c' to cancel): ").strip().lower()
        if choice == "c":
            print("Deletion cancelled.")
            return
        if choice.isdigit():
            idx = int(choice) - 1
            if 0 <= idx < len(transactions):
                removed = transactions.pop(idx)
                save_transactions(transactions)  # Auto-save immediately!
                print(f"Deleted: {removed['type'].capitalize()} of {CURRENCY}{removed['amount']:.2f} ({removed['category']}).")
                return
        print(f"Invalid selection. Enter a number between 1 and {len(transactions)}, or 'c' to cancel.")

def display_menu():
    print("\n=== Personal Finance Tracker ===")
    print("1. Add Transaction")
    print("2. View Transactions")
    print("3. Category Summary")
    print("4. Delete Transaction")
    print("5. Exit")

def main():
    global transactions
    transactions = load_transactions()

    while True:
        display_menu()
        choice = input("Select an option (1-5): ").strip()

        if choice == "1":
            add_transaction()
        elif choice == "2":
            view_transactions()
        elif choice == "3":
            category_summary()
        elif choice == "4":
            delete_transaction()
        elif choice == "5":
            save_transactions(transactions)
            print("Transactions saved. Goodbye!")
            break
        else:
            print("Invalid selection. Please enter a number between 1 and 5.")

if __name__ == "__main__":
     main()
