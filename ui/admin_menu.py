"""Admin menu: account management, transaction monitoring, ATM cash management."""

from services.banking import BankingError
from utils.helpers import format_currency, print_divider, generate_account_number
from utils.security import hash_secret, masked_input, mask_account_number
from utils.validators import validate_pin_format, validate_name, validate_amount


class AdminMenu:
    def __init__(self, db, banking_service, auth_service):
        self.db = db
        self.banking = banking_service
        self.auth = auth_service

    def run(self):
        while True:
            print()
            print_divider()
            print("ADMIN PANEL")
            print_divider()
            print("1. Create Account")
            print("2. View All Accounts")
            print("3. Search Accounts")
            print("4. Enable / Disable Account")
            print("5. Unlock Account")
            print("6. Delete Account")
            print("7. View All Transactions")
            print("8. ATM Cash Management")
            print("9. Logout")
            choice = input("Select an option: ").strip()

            if choice == "1":
                self._create_account()
            elif choice == "2":
                self._view_accounts()
            elif choice == "3":
                self._search_accounts()
            elif choice == "4":
                self._toggle_account_status()
            elif choice == "5":
                self._unlock_account()
            elif choice == "6":
                self._delete_account()
            elif choice == "7":
                self._view_transactions()
            elif choice == "8":
                self._cash_management()
            elif choice == "9":
                print("Admin logged out.")
                break
            else:
                print("Invalid selection. Please try again.")

    def _create_account(self):
        name = input("Customer name: ").strip()
        is_valid, message = validate_name(name)
        if not is_valid:
            print(f"Error: {message}")
            return

        pin = masked_input("Set 4-digit PIN for the new account: ").strip()
        is_valid, message = validate_pin_format(pin)
        if not is_valid:
            print(f"Error: {message}")
            return

        account_type = input("Account type (SAVINGS/CURRENT) [SAVINGS]: ").strip().upper() or "SAVINGS"
        opening_balance_str = input("Opening balance [0]: ").strip() or "0"
        is_valid, message, opening_balance = validate_amount(opening_balance_str, minimum=0)
        if not is_valid and opening_balance_str != "0":
            print(f"Error: {message}")
            return
        opening_balance = opening_balance or 0.0

        account_number = generate_account_number()
        try:
            self.banking.create_account(account_number, name, hash_secret(pin), account_type, opening_balance)
        except BankingError as e:
            print(f"Error: {e}")
            return

        print("\nAccount created successfully!")
        print(f"Account Number: {account_number}")
        print("(Share this with the customer securely.)")

    def _view_accounts(self):
        accounts = self.banking.list_accounts()
        self._print_account_table(accounts)

    def _search_accounts(self):
        keyword = input("Search by account number or name: ").strip()
        accounts = self.banking.search_accounts(keyword)
        self._print_account_table(accounts)

    def _print_account_table(self, accounts):
        if not accounts:
            print("No accounts found.")
            return
        print_divider()
        print(f"{'Account':<14}{'Name':<20}{'Type':<10}{'Status':<10}{'Balance'}")
        print_divider()
        for acc in accounts:
            print(f"{mask_account_number(acc.account_number):<14}{acc.name:<20}{acc.account_type:<10}{acc.status:<10}{format_currency(acc.balance)}")

    def _toggle_account_status(self):
        account_number = input("Enter account number: ").strip()
        new_status = input("New status (ACTIVE/DISABLED): ").strip().upper()
        try:
            self.banking.set_account_status(account_number, new_status)
        except BankingError as e:
            print(f"Error: {e}")
            return
        print(f"Account {mask_account_number(account_number)} status set to {new_status}.")

    def _unlock_account(self):
        account_number = input("Enter account number to unlock: ").strip()
        self.auth.unlock_account(account_number)
        print(f"Account {mask_account_number(account_number)} unlocked (status set to ACTIVE).")

    def _delete_account(self):
        account_number = input("Enter account number to delete: ").strip()
        confirm = input(f"Type DELETE to confirm removal of {mask_account_number(account_number)}: ").strip()
        if confirm != "DELETE":
            print("Cancelled.")
            return
        try:
            self.banking.delete_account(account_number)
        except BankingError as e:
            print(f"Error: {e}")
            return
        print("Account deleted.")

    def _view_transactions(self):
        transactions = self.banking.transactions.get_all_transactions()
        if not transactions:
            print("No transactions found.")
            return
        print_divider()
        for tx in transactions:
            print(f"{mask_account_number(tx.account_number)}  {tx}")

    def _cash_management(self):
        print_divider()
        print("1. View cash inventory")
        print("2. Load cash")
        print("3. Back")
        choice = input("Select an option: ").strip()

        if choice == "1":
            inventory = self.banking.atm_service.get_inventory()
            print_divider()
            for denom, qty in sorted(inventory.items(), reverse=True):
                print(f"Rs.{denom:<8} x {qty:<6} = {format_currency(denom * qty)}")
            print_divider()
            print(f"Total ATM cash: {format_currency(self.banking.atm_service.total_cash())}")
        elif choice == "2":
            try:
                denom = int(input("Denomination (e.g. 500): ").strip())
                qty = int(input("Quantity to load: ").strip())
                if denom <= 0 or qty <= 0:
                    raise ValueError
            except ValueError:
                print("Invalid denomination or quantity.")
                return
            self.banking.atm_service.load_cash(denom, qty)
            print(f"Loaded {qty} x Rs.{denom} notes into the ATM.")
