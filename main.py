from collections import UserDict
from datetime import datetime, timedelta


class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    pass


class Phone(Field):
    def __init__(self, value):
        if not value.isdigit() or len(value) != 10:
            raise ValueError("Phone must contain 10 digits.")
        super().__init__(value)


class Birthday(Field):
    def __init__(self, value):
        try:
            self.value = datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")

    def __str__(self):
        return self.value.strftime("%d.%m.%Y")


class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone_value):
        phone = Phone(phone_value)
        self.phones.append(phone)

    def remove_phone(self, phone_value):
        for p in self.phones:
            if p.value == phone_value:
                self.phones.remove(p)
                return
        raise ValueError("Phone not found.")

    def edit_phone(self, old, new):
        for p in self.phones:
            if p.value == old:
                self.phones.remove(p)
                self.phones.append(Phone(new))
                return
        raise ValueError("Old phone not found.")

    def find_phone(self, phone_value):
        for p in self.phones:
            if p.value == phone_value:
                return p
        return None

    def add_birthday(self, birthday_str):
        self.birthday = Birthday(birthday_str)

    def __str__(self):
        phones = "; ".join(p.value for p in self.phones)
        birthday = str(self.birthday) if self.birthday else "N/A"
        return f"Contact name: {self.name.value}, phones: {phones}, birthday: {birthday}"


class AddressBook(UserDict):

    def add_record(self, record: Record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def delete(self, name):
        if name in self.data:
            del self.data[name]

    def get_upcoming_birthdays(self):
        today = datetime.today().date()
        next_week = today + timedelta(days=7)
        result = []

        for record in self.data.values():
            if not record.birthday:
                continue

            birthday_this_year = record.birthday.value.replace(year=today.year)

            if birthday_this_year < today:
                birthday_this_year = birthday_this_year.replace(year=today.year + 1)

            if today <= birthday_this_year <= next_week:
                result.append({
                    "name": record.name.value,
                    "congratulation_date": birthday_this_year.strftime("%d.%m.%Y")
                })

        return result


def add_contact(args, book):
    try:
        name, phone = args
    except:
        return "Give me name and phone please."

    record = book.find(name)
    if record:
        try:
            record.add_phone(phone)
            return "Contact updated."
        except Exception as e:
            return str(e)

    try:
        new_record = Record(name)
        new_record.add_phone(phone)
        book.add_record(new_record)
        return "Contact added."
    except Exception as e:
        return str(e)


def change_contact(args, book):
    try:
        name, old, new = args
    except:
        return "Give me name, old phone and new phone please."

    record = book.find(name)
    if not record:
        return "Contact not found."

    try:
        record.edit_phone(old, new)
        return "Phone updated."
    except Exception as e:
        return str(e)


def show_phone(args, book):
    try:
        name = args[0]
    except:
        return "Enter the name."

    record = book.find(name)
    if not record:
        return "Contact not found."

    return ", ".join(p.value for p in record.phones)


def add_birthday(args, book):
    try:
        name, birthday = args
    except:
        return "Enter name and birthday."

    record = book.find(name)
    if not record:
        return "Contact not found."

    try:
        record.add_birthday(birthday)
        return "Birthday added."
    except Exception as e:
        return str(e)


def show_birthday(args, book):
    try:
        name = args[0]
    except:
        return "Enter the name."

    record = book.find(name)
    if not record:
        return "Contact not found."

    if not record.birthday:
        return "No birthday set."

    return str(record.birthday)


def birthdays(args, book):
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "No birthdays next week."

    return "\n".join(f"{item['name']}: {item['congratulation_date']}" for item in upcoming)


def parse_input(user_input):
    parts = user_input.strip().split()
    return parts[0], parts[1:]


def main():
    book = AddressBook()
    print("Welcome to the assistant bot!")

    while True:
        user_input = input("Enter a command: ")
        command, args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "add":
            print(add_contact(args, book))

        elif command == "change":
            print(change_contact(args, book))

        elif command == "phone":
            print(show_phone(args, book))

        elif command == "all":
            for rec in book.values():
                print(rec)

        elif command == "add-birthday":
            print(add_birthday(args, book))

        elif command == "show-birthday":
            print(show_birthday(args, book))

        elif command == "birthdays":
            print(birthdays(args, book))

        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()
