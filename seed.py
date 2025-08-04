from app.database import SessionLocal
from app import models
from faker import Faker
import random

db = SessionLocal()
faker = Faker("ru_RU")

# 🔥 Очищаем таблицы
db.execute(models.organization_activity.delete())
db.query(models.OrganizationPhone).delete()
db.query(models.Organization).delete()
db.query(models.Activity).delete()
db.query(models.Building).delete()
db.commit()

# 📍 Создаём здания
cities = ["Москва", "СПб", "Казань", "Новосибирск", "Екатеринбург", "Краснодар"]
buildings = []
for _ in range(10):
    city = random.choice(cities)
    b = models.Building(
        address=f"{city}, {faker.street_name()} {random.randint(1, 50)}",
        latitude=round(random.uniform(45.0, 60.0), 5),
        longitude=round(random.uniform(30.0, 80.0), 5),
    )
    db.add(b)
    buildings.append(b)
db.commit()

# 🎯 Создаём дерево с 3 уровнями
root_activities = []
for _ in range(2):  # создаём 2 корневых категории
    root = models.Activity(name=faker.word().capitalize())
    db.add(root)
    db.commit()
    root_activities.append(root)

    # 2 уровень
    for _ in range(3):
        sub = models.Activity(name=faker.word().capitalize(), parent=root)
        db.add(sub)
        db.commit()

        # 3 уровень
        for _ in range(2):
            sub_sub = models.Activity(name=faker.word().capitalize(), parent=sub)
            db.add(sub_sub)
            db.commit()

# 🏢 Создаём организации
all_activities = db.query(models.Activity).all()

for _ in range(50):
    building = random.choice(buildings)
    org = models.Organization(name=faker.company(), building=building)
    db.add(org)
    db.commit()

    # 📞 Добавляем телефоны
    for _ in range(random.randint(1, 3)):
        db.add(models.OrganizationPhone(phone=faker.phone_number(), organization=org))

    # 🔗 Привязываем 1–3 случайные активности
    for _ in range(random.randint(1, 3)):
        activity = random.choice(all_activities)
        if activity not in org.activities:
            org.activities.append(activity)

db.commit()

print("✅ База заполнена тестовыми данными с 3 уровнями вложенности!")
