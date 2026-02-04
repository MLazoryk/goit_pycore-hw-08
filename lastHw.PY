import pickle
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
        if len(value) != 10 or not value.isdigit():
            raise ValueError("Phone must be 10 digits")
        super().__init__(value)

class Birthday(Field):
    def __init__(self, value):
        try:
            self.value = datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError:
            raise ValueError("Use DD.MM.YYYY format")

class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def edit_phone(self, old, new):
        for p in self.phones:
            if p.value == old:
                p.value = new
                return
        raise ValueError("Phone not found")

    def add_birthday(self, date):
        self.birthday = Birthday(date)

    def __str__(self):
        phones = '; '.join(p.value for p in self.phones)
        info = f"{self.name.value}: {phones}"
        if self.birthday:
            info += f", birthday: {self.birthday}"
        return info

class AddressBook(UserDict):
    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def delete(self, name):
        if name in self.data:
            del self.data[name]
            return True
        return False

    def get_upcoming_birthdays(self):
        today = datetime.today().date()
        week_later = today + timedelta(days=7)
        upcoming = []
        
        for record in self.data.values():
            if record.birthday:
                bday = record.birthday.value.replace(year=today.year)
                if bday < today:
                    bday = bday.replace(year=today.year + 1)
                
                if today <= bday <= week_later:
                    if bday.weekday() == 5:
                        congrats_date = bday + timedelta(days=2)
                    elif bday.weekday() == 6:
                        congrats_date = bday + timedelta(days=1)
                    else:
                        congrats_date = bday
                    
                    upcoming.append({
                        "name": record.name.value,
                        "congratulation_date": congrats_date.strftime("%d.%m.%Y")
                    })
        
        return upcoming

def save_data(book, filename="addressbook.pkl"):
    with open(filename, "wb") as f:
        pickle.dump(book, f)

def load_data(filename="addressbook.pkl"):
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        return AddressBook()

def parse_input(user_input):
    parts = user_input.strip().split()
    return parts[0].lower(), parts[1:]

def main():
    book = load_data()
    print("Welcome! Type 'help' for commands.")
    
    while True:
        user_input = input("> ")
        command, args = parse_input(user_input)
        
        if command in ["exit", "close"]:
            save_data(book)
            print("Goodbye!")
            break
            
        elif command == "help":
            print("Commands: add [name] [phone], change [name] [old] [new], phone [name], all, add-birthday [name] [date], show-birthday [name], birthdays, exit")
            
        elif command == "add":
            if len(args) >= 2:
                name, phone = args[0], args[1]
                record = book.find(name)
                if not record:
                    record = Record(name)
                    book.add_record(record)
                record.add_phone(phone)
                print("Contact added.")
            else:
                print("Need name and phone.")
                
        elif command == "change":
            if len(args) == 3:
                name, old_phone, new_phone = args
                record = book.find(name)
                if record:
                    record.edit_phone(old_phone, new_phone)
                    print("Phone changed.")
                else:
                    print("Contact not found.")
            else:
                print("Need name, old phone, and new phone.")
                
        elif command == "phone":
            if args:
                record = book.find(args[0])
                if record:
                    print(record)
                else:
                    print("Contact not found.")
            else:
                print("Need name.")
                
        elif command == "all":
            if book.data:
                for record in book.data.values():
                    print(record)
            else:
                print("No contacts.")
                
        elif command == "add-birthday":
            if len(args) == 2:
                name, date = args
                record = book.find(name)
                if record:
                    record.add_birthday(date)
                    print("Birthday added.")
                else:
                    print("Contact not found.")
            else:
                print("Need name and date.")
                
        elif command == "show-birthday":
            if args:
                record = book.find(args[0])
                if record and record.birthday:
                    print(f"{args[0]}: {record.birthday}")
                else:
                    print("No birthday set.")
            else:
                print("Need name.")
                
        elif command == "birthdays":
            upcoming = book.get_upcoming_birthdays()
            if upcoming:
                for item in upcoming:
                    print(f"{item['name']}: {item['congratulation_date']}")
            else:
                print("No upcoming birthdays.")
                
        else:
            print("Unknown command. Type 'help'.")

if __name__ == "__main__":
    main()