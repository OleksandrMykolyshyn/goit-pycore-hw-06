from collections import UserDict


# Класи для зберігання контактів

class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    def __init__(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Name cannot be empty.")

        super().__init__(value)


class Phone(Field):
    def __init__(self, value):
        if (
            not isinstance(value, str)
            or len(value) != 10
            or not value.isascii()
            or not value.isdigit()
        ):
            raise ValueError("Phone must contain exactly 10 digits.")

        super().__init__(value)


class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []

    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def remove_phone(self, phone):
        found_phone = self.find_phone(phone)

        if found_phone is None:
            raise ValueError("Phone not found.")

        self.phones.remove(found_phone)

    def edit_phone(self, old_phone, new_phone):
        found_phone = self.find_phone(old_phone)

        if found_phone is None:
            raise ValueError("Phone not found.")

        # Перевіряємо новий номер перед зміною старого.
        validated_phone = Phone(new_phone)
        found_phone.value = validated_phone.value

    def find_phone(self, phone):
        for saved_phone in self.phones:
            if saved_phone.value == phone:
                return saved_phone

        return None

    def __str__(self):
        phones = "; ".join(phone.value for phone in self.phones)
        return f"Contact name: {self.name.value}, phones: {phones}"


class AddressBook(UserDict):
    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def delete(self, name):
        self.data.pop(name, None)


# Обробка помилок

def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as error:
            return str(error)
        except KeyError:
            return "Contact not found."
        except IndexError:
            return "Enter user name."

    return inner


# Розбір команди

def parse_input(user_input):
    parts = user_input.strip().split()
    cmd = parts[0].lower() if parts else ""
    args = parts[1:]
    return cmd, args


# Обробники команд

@input_error
def hello_handler():
    return "How can I help you?"


@input_error
def add_contact(args, contacts):
    if len(args) != 2:
        raise ValueError("Usage: add <username> <phone>")

    username, phone = args
    record = contacts.find(username)

    if record is None:
        record = Record(username)
        record.add_phone(phone)
        contacts.add_record(record)
        return "Contact added."

    record.add_phone(phone)
    return "Phone added."


@input_error
def change_contact(args, contacts):
    if len(args) != 3:
        raise ValueError(
            "Usage: change <username> <old_phone> <new_phone>"
        )

    username, old_phone, new_phone = args
    record = contacts.find(username)

    if record is None:
        raise KeyError(username)

    record.edit_phone(old_phone, new_phone)
    return "Contact updated."


@input_error
def get_phone(args, contacts):
    username = args[0]

    if len(args) != 1:
        raise ValueError("Usage: phone <username>")

    record = contacts.find(username)

    if record is None:
        raise KeyError(username)

    if not record.phones:
        return "No phones found."

    return "; ".join(phone.value for phone in record.phones)


@input_error
def get_all_contacts(contacts):
    if not contacts:
        return "No contacts found."

    return "\n".join(str(record) for record in contacts.values())


@input_error
def remove_phone_handler(args, contacts):
    if len(args) != 2:
        raise ValueError("Usage: remove-phone <username> <phone>")

    username, phone = args
    record = contacts.find(username)

    if record is None:
        raise KeyError(username)

    record.remove_phone(phone)
    return "Phone removed."


@input_error
def delete_contact(args, contacts):
    if len(args) != 1:
        raise ValueError("Usage: delete <username>")

    username = args[0]

    if contacts.find(username) is None:
        raise KeyError(username)

    contacts.delete(username)
    return "Contact deleted."


# Головний цикл бота

def main():
    contacts = AddressBook()
    print("Welcome to the assistant bot!")

    while True:
        user_input = input("Enter a command: ")
        command, args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Good bye!")
            break

        elif command == "hello":
            print(hello_handler())

        elif command == "add":
            print(add_contact(args, contacts))

        elif command == "change":
            print(change_contact(args, contacts))

        elif command == "phone":
            print(get_phone(args, contacts))

        elif command == "all":
            print(get_all_contacts(contacts))

        elif command == "remove-phone":
            print(remove_phone_handler(args, contacts))

        elif command == "delete":
            print(delete_contact(args, contacts))

        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()