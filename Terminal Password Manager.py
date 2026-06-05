import os
import json
import base64
import hashlib
import secrets
import getpass

DB_FILE = "vault.dat"

def key(master):
    return hashlib.sha256(master.encode()).digest()

def encrypt(text, master):
    k = key(master)
    data = text.encode()
    enc = bytes(data[i] ^ k[i % len(k)] for i in range(len(data)))
    return base64.b64encode(enc).decode()

def decrypt(text, master):
    k = key(master)
    data = base64.b64decode(text)
    dec = bytes(data[i] ^ k[i % len(k)] for i in range(len(data)))
    return dec.decode()

def load(master):
    if not os.path.exists(DB_FILE):
        return {}

    with open(DB_FILE, "r") as f:
        encrypted = f.read()

    try:
        return json.loads(decrypt(encrypted, master))
    except:
        print("Wrong master password!")
        exit()

def save(data, master):
    encrypted = encrypt(json.dumps(data), master)
    with open(DB_FILE, "w") as f:
        f.write(encrypted)

def generate_password(length=16):
    chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*"
    return "".join(secrets.choice(chars) for _ in range(length))

def add_account(data):
    site = input("Site: ")
    user = input("Username: ")
    pwd = input("Password (leave blank to generate): ")

    if not pwd:
        pwd = generate_password()

    data[site] = {
        "username": user,
        "password": pwd
    }

    print("Saved!")
    print("Password:", pwd)

def view_accounts(data):
    if not data:
        print("No accounts.")
        return

    for site, info in data.items():
        print("\nSite:", site)
        print("Username:", info["username"])
        print("Password:", info["password"])

def search(data):
    name = input("Search: ").lower()

    for site, info in data.items():
        if name in site.lower():
            print("\nFound")
            print("Site:", site)
            print("Username:", info["username"])
            print("Password:", info["password"])

def delete_account(data):
    site = input("Site name: ")

    if site in data:
        del data[site]
        print("Deleted")
    else:
        print("Not found")

def main():
    print("=== PASSWORD VAULT ===")

    master = getpass.getpass("Master Password: ")

    data = load(master)

    while True:
        print("\n1.Add")
        print("2.View")
        print("3.Search")
        print("4.Delete")
        print("5.Generate Password")
        print("6.Save & Exit")

        choice = input("Choice: ")

        if choice == "1":
            add_account(data)

        elif choice == "2":
            view_accounts(data)

        elif choice == "3":
            search(data)

        elif choice == "4":
            delete_account(data)

        elif choice == "5":
            print(generate_password())

        elif choice == "6":
            save(data, master)
            print("Saved.")
            break

if __name__ == "__main__":
    main()