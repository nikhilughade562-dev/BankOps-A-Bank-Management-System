from database import *
import datetime
import re  # For sanitizing usernames

# ---------- Helper to sanitize table names ----------
def sanitize_username(username):
    # Convert any non-alphanumeric characters to underscore
    return re.sub(r'\W+', '_', username)


class Bank:
    def __init__(self, username, account_number):
        self.__username = username
        self.__account_number = account_number
        self.__sanitized_username = sanitize_username(username)

    # ---------- CREATE TRANSACTION TABLE ----------
    def create_transaction_table(self):
        table = f"{self.__sanitized_username}_transaction"
        db_query(f"""
            CREATE TABLE IF NOT EXISTS `{table}` (
                timedate VARCHAR(30),
                account_number INTEGER,
                remarks VARCHAR(30),
                amount INTEGER
            )
        """)

    # ---------- BALANCE ENQUIRY ----------
    def balanceequiry(self):
        temp = db_query(
            f"SELECT balance FROM customers WHERE username = '{self.__username}'"
        )
        print(f"{self.__username} Balance is {temp[0][0]}")

    # ---------- DEPOSIT ----------
    def deposit(self, amount):
        temp = db_query(
            f"SELECT balance FROM customers WHERE username = '{self.__username}'"
        )
        new_balance = temp[0][0] + amount

        db_query(
            f"UPDATE customers SET balance = {new_balance} WHERE username = '{self.__username}'"
        )

        table = f"{self.__sanitized_username}_transaction"
        db_query(f"""
            INSERT INTO `{table}` VALUES (
                '{datetime.datetime.now()}',
                {self.__account_number},
                'Amount Deposit',
                {amount}
            )
        """)

        self.balanceequiry()
        print(f"{self.__username} Amount Successfully Deposited into Account {self.__account_number}")

    # ---------- WITHDRAW ----------
    def withdraw(self, amount):
        temp = db_query(
            f"SELECT balance FROM customers WHERE username = '{self.__username}'"
        )

        if amount > temp[0][0]:
            print("Insufficient Balance. Please Deposit Money.")
            return

        new_balance = temp[0][0] - amount

        db_query(
            f"UPDATE customers SET balance = {new_balance} WHERE username = '{self.__username}'"
        )

        table = f"{self.__sanitized_username}_transaction"
        db_query(f"""
            INSERT INTO `{table}` VALUES (
                '{datetime.datetime.now()}',
                {self.__account_number},
                'Amount Withdraw',
                {amount}
            )
        """)

        self.balanceequiry()
        print(f"{self.__username} Amount Successfully Withdrawn from Account {self.__account_number}")

    # ---------- FUND TRANSFER ----------
    def fundtransfer(self, receive, amount):
        # Sender balance
        temp = db_query(
            f"SELECT balance FROM customers WHERE username = '{self.__username}'"
        )

        if amount > temp[0][0]:
            print("Insufficient Balance. Please Deposit Money.")
            return

        # Receiver balance
        temp2 = db_query(
            f"SELECT balance FROM customers WHERE account_number = {receive}"
        )
        if not temp2:
            print("Receiver Account Number Does Not Exist.")
            return

        sender_newbal = temp[0][0] - amount
        receiver_newbal = temp2[0][0] + amount

        db_query(
            f"UPDATE customers SET balance = {sender_newbal} WHERE username = '{self.__username}'"
        )
        db_query(
            f"UPDATE customers SET balance = {receiver_newbal} WHERE account_number = {receive}"
        )

        receiver_username = db_query(
            f"SELECT username FROM customers WHERE account_number = {receive}"
        )[0][0]
        sanitized_receiver = sanitize_username(receiver_username)

        # Insert into receiver's transaction table
        r_table = f"{sanitized_receiver}_transaction"
        db_query(f"""
            INSERT INTO `{r_table}` VALUES (
                '{datetime.datetime.now()}',
                {self.__account_number},
                'Fund Transfer From {self.__account_number}',
                {amount}
            )
        """)

        # Insert into sender's transaction table
        s_table = f"{self.__sanitized_username}_transaction"
        db_query(f"""
            INSERT INTO `{s_table}` VALUES (
                '{datetime.datetime.now()}',
                {self.__account_number},
                'Fund Transfer -> {receive}',
                {amount}
            )
        """)

        self.balanceequiry()
        print(f"{self.__username} Successfully Transferred Amount to Account {receive}")
