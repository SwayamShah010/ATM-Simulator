"""Top-level welcome screen: routes the user to customer or admin login."""

from services.authentication import AuthenticationService, AuthenticationError, AccountLockedError
from services.banking import BankingService
from ui.customer_menu import CustomerMenu
from ui.admin_menu import AdminMenu
from utils.helpers import print_divider
from utils.security import masked_input
from utils.validators import validate_account_number_format


class MainMenu:
    def __init__(self, db):
        self.db = db
        self.auth_service = AuthenticationService(db)
        self.banking_service = BankingService(db)

    def run(self):
        while True:
            print()
            print_divider("=")
            print("        WELCOME TO THE PYTHON ATM SIMULATOR")
            print_divider("=")
            print("1. Customer Login")
            print("2. Admin Login")
            print("3. Exit")
            choice = input("Select an option: ").strip()

            if choice == "1":
                self._customer_login()
            elif choice == "2":
                self._admin_login()
            elif choice == "3":
                print("Thank you for using the ATM. Goodbye!")
                break
            else:
                print("Invalid selection. Please try again.")

    def _customer_login(self):
        print_divider()
        account_number = input("Enter account number: ").strip()
        is_valid, message = validate_account_number_format(account_number)
        if not is_valid:
            print(f"Error: {message}")
            return

        pin = masked_input("Enter PIN: ").strip()

        try:
            user = self.auth_service.login(account_number, pin)
        except AccountLockedError as e:
            print(f"Access denied: {e}")
            return
        except AuthenticationError as e:
            print(f"Login failed: {e}")
            return

        print(f"\nWelcome, {user.name}!")
        CustomerMenu(self.db, self.banking_service, self.auth_service, user.account_number).run()

    def _admin_login(self):
        print_divider()
        username = input("Admin username: ").strip()
        password = masked_input("Admin password: ").strip()

        try:
            self.auth_service.admin_login(username, password)
        except AuthenticationError as e:
            print(f"Login failed: {e}")
            return

        print(f"\nWelcome, {username} (Administrator)!")
        AdminMenu(self.db, self.banking_service, self.auth_service).run()
