"""Customer menu: balance, withdraw, deposit, transfer, history, PIN change."""

from services.authentication import AuthenticationError
from services.banking import BankingError
from utils.helpers import format_currency, print_divider
from utils.security import masked_input, mask_account_number
from utils.validators import (
    validate_withdrawal_amount,
    validate_deposit_amount,
    validate_account_number_format,
    validate_pin_format,
)


class CustomerMenu:
    def __init__(self, db, banking_service, auth_service, account_number):
        self.db = db
        self.banking = banking_service
        self.auth = auth_service
        self.account_number = account_number

    def run(self):
        while True:
            print()
            print_divider()
            print("ATM MAIN MENU")
            print_divider()
            print("1. Check Balance")
            print("2. Withdraw Cash")
            print("3. Deposit Cash")
            print("4. Transfer Funds")
            print("5. Transaction History")
            print("6. Change PIN")
            print("7. Account Details")
            print("8. Logout")
            choice = input("Select an option: ").strip()

            if choice == "1":
                self._check_balance()
            elif choice == "2":
                self._withdraw()
            elif choice == "3":
                self._deposit()
            elif choice == "4":
                self._transfer()
            elif choice == "5":
                self._transaction_history()
            elif choice == "6":
                self._change_pin()
            elif choice == "7":
                self._account_details()
            elif choice == "8":
                print("Logging out. Thank you!")
                break
            else:
                print("Invalid selection. Please try again.")

    def _check_balance(self):
        try:
            balance = self.banking.get_balance(self.account_number)
        except BankingError as e:
            print(f"Error: {e}")
            return
        print_divider()
        print(f"Available Balance: {format_currency(balance)}")

    def _withdraw(self):
        amount_str = input("Enter amount to withdraw: ").strip()
        is_valid, message, amount = validate_withdrawal_amount(amount_str)
        if not is_valid:
            print(f"Error: {message}")
            return
        try:
            breakdown = self.banking.withdraw(self.account_number, amount)
        except BankingError as e:
            print(f"Transaction failed: {e}")
            return
        print(f"\nDispensing {format_currency(amount)}...")
        for denom, count in sorted(breakdown.items(), reverse=True):
            print(f"  {count} x Rs.{denom} note(s)")
        new_balance = self.banking.get_balance(self.account_number)
        print(f"Withdrawal successful. New balance: {format_currency(new_balance)}")

    def _deposit(self):
        amount_str = input("Enter amount to deposit: ").strip()
        is_valid, message, amount = validate_deposit_amount(amount_str)
        if not is_valid:
            print(f"Error: {message}")
            return
        try:
            self.banking.deposit(self.account_number, amount)
        except BankingError as e:
            print(f"Transaction failed: {e}")
            return
        new_balance = self.banking.get_balance(self.account_number)
        print(f"Deposit successful. New balance: {format_currency(new_balance)}")

    def _transfer(self):
        to_account = input("Enter recipient account number: ").strip()
        is_valid, message = validate_account_number_format(to_account)
        if not is_valid:
            print(f"Error: {message}")
            return
        amount_str = input("Enter amount to transfer: ").strip()
        is_valid, message, amount = validate_deposit_amount(amount_str)
        if not is_valid:
            print(f"Error: {message}")
            return
        try:
            self.banking.transfer(self.account_number, to_account, amount)
        except BankingError as e:
            print(f"Transfer failed: {e}")
            return
        new_balance = self.banking.get_balance(self.account_number)
        print(f"Transfer of {format_currency(amount)} to {mask_account_number(to_account)} successful.")
        print(f"New balance: {format_currency(new_balance)}")

    def _transaction_history(self):
        print_divider()
        print("1. Mini statement (last 10)")
        print("2. Full history")
        choice = input("Select an option: ").strip()
        if choice == "2":
            history = self.banking.transactions.get_history(self.account_number)
        else:
            history = self.banking.transactions.get_mini_statement(self.account_number)

        if not history:
            print("No transactions found.")
            return
        print_divider()
        for tx in history:
            print(tx)

    def _change_pin(self):
        old_pin = masked_input("Enter current PIN: ").strip()
        new_pin = masked_input("Enter new PIN: ").strip()
        is_valid, message = validate_pin_format(new_pin)
        if not is_valid:
            print(f"Error: {message}")
            return
        confirm_pin = masked_input("Confirm new PIN: ").strip()
        try:
            self.auth.change_pin(self.account_number, old_pin, new_pin, confirm_pin)
        except AuthenticationError as e:
            print(f"PIN change failed: {e}")
            return
        print("PIN changed successfully.")

    def _account_details(self):
        try:
            account = self.banking.get_account_details(self.account_number)
        except BankingError as e:
            print(f"Error: {e}")
            return
        print_divider()
        print(f"Name:            {account.name}")
        print(f"Account Number:  {mask_account_number(account.account_number)}")
        print(f"Account Type:    {account.account_type}")
        print(f"Status:          {account.status}")
        print(f"Balance:         {format_currency(account.balance)}")
