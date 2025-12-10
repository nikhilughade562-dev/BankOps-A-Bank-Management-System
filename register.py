from customer import *
from bank import Bank
import random

def SignUp():
    while True:
        username = input("Create Username: ").strip()
        if username == "":
            print("Username cannot be empty.")
            continue

        temp = db_query(f"SELECT username FROM customers WHERE username = '{username}';")
        if temp:
            print("Username Already Exists. Try again.")
            continue
        else:
            print("Username is Available. Please Proceed.")
            break

    while True:
        password = input("Enter Your Password: ").strip()
        if password == "":
            print("Password cannot be empty.")
            continue
        break

    name = input("Enter Your Name: ").strip()
    age = input("Enter Your Age: ").strip()
    city = input("Enter Your City: ").strip()

    # Ensure account number is unique
    while True:
        account_number = random.randint(10000000, 99999999)
        temp = db_query(f"SELECT account_number FROM customers WHERE account_number = {account_number};")
        if temp:
            continue
        else:
            print("Your Account Number is:", account_number)
            break

    # Create customer and insert into DB
    cobj = Customer(username, password, name, age, city, account_number)
    cobj.createuser()

    # Create transaction table for this user
    bobj = Bank(username, account_number)
    bobj.create_transaction_table()

    print(f"\nAccount Created Successfully for {username}!\n")

# ---------------- SignIn ----------------

def SignIn():
    while True:
        username = input("Enter Username: ").strip()
        temp = db_query(f"SELECT username FROM customers WHERE username = '{username}';")
        if not temp:
            print("Username not found. Try again.")
            continue

        while True:
            password = input(f"Welcome {username.capitalize()}! Enter Password: ").strip()
            temp_pass = db_query(f"SELECT password FROM customers WHERE username = '{username}';")
            if temp_pass[0][0] == password:
                print("Sign IN Successfully")
                return username
            else:
                print("Wrong Password. Try Again.")
