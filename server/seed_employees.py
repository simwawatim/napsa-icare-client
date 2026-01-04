import os
import sys
import django
import random
from faker import Faker

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '../../')))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "server.settings")
django.setup()

from client.models import Employee  

fake = Faker('en_US')   

zambian_surnames = [
     "Patel", "Sharma", "Singh", "Kumar", "Gupta", "Reddy", "Chowdhury",
    "Mehta", "Agarwal", "Kapoor", "Nair", "Joshi", "Desai", "Iyer",
    "Bose", "Saxena", "Malhotra", "Chopra", "Ghosh", "Rao"
]

zambian_first_names = [
     "Arjun", "Priya", "Rohan", "Anjali", "Vikram", "Asha", "Karan",
    "Sneha", "Rahul", "Meera", "Amit", "Neha", "Siddharth", "Pooja",
    "Ravi", "Kavita", "Manish", "Isha", "Deepak", "Ananya"
]

def generate_unique_name(existing_names):
    """Generate a unique full name"""
    while True:
        first_name = random.choice(zambian_first_names)
        surname = random.choice(zambian_surnames)
        full_name = f"{first_name} {surname}"
        if full_name not in existing_names:
            existing_names.add(full_name)
            return first_name, surname

def seed_employees(n=100):
    existing_names = set()
    for _ in range(n):
        first_name, surname = generate_unique_name(existing_names)
        other_name = fake.first_name()
        ssn = str(fake.unique.random_number(digits=9))
        nrc = f"{fake.unique.random_number(digits=6)}/{fake.random_int(60, 99)}/{fake.random_int(1, 9)}"
        dob = fake.date_of_birth(minimum_age=18, maximum_age=60)
        
        Employee.objects.create(
            ssn=ssn,
            nrc=nrc,
            surname=surname.upper(),
            first_name=first_name.upper(),
            other_name=other_name.upper(),
            dob=dob
        )

    print(f"Seeded {n} employees successfully!")

if __name__ == "__main__":
    seed_employees()
