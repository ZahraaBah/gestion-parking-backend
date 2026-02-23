import random
from datetime import timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand
from django.utils import timezone

from parking.models import (
    User, Parking, Tariff, Zone, Spot, Vehicle,
    Stationing, Payment, Reservation,
)

MOROCCAN_CITIES = [
    ("Casablanca", "Bd Mohammed V"),
    ("Rabat", "Av Hassan II"),
    ("Marrakech", "Av Mohammed VI"),
    ("Fès", "Bd Allal El Fassi"),
    ("Tanger", "Av des FAR"),
    ("Agadir", "Bd Hassan II"),
    ("Meknès", "Av Moulay Ismail"),
    ("Oujda", "Bd Derfoufi"),
    ("Kénitra", "Av Mohammed V"),
    ("Tétouan", "Bd Al Massira"),
]

PARKING_NAMES = [
    "Parking Central", "Parking Gare", "Parking Médina",
    "Parking Centre Commercial", "Parking Aéroport",
    "Parking Hôpital", "Parking Université", "Parking Marina",
    "Parking Stade", "Parking Marché",
]

ZONE_NAMES = ["Zone A", "Zone B", "Zone C", "Zone D", "Zone E", "Zone F"]

FIRST_NAMES = [
    "Youssef", "Fatima", "Mohammed", "Amina", "Omar",
    "Khadija", "Hassan", "Salma", "Rachid", "Nadia",
    "Ahmed", "Zineb", "Karim", "Houda", "Mehdi",
    "Sanaa", "Hamza", "Laila", "Zakaria", "Meryem",
    "Amine", "Sara", "Bilal", "Imane", "Soufiane",
    "Hajar", "Adil", "Asmae", "Ilyas", "Chaima",
]

LAST_NAMES = [
    "Alami", "Bennani", "Chaoui", "Drissi", "El Fassi",
    "Filali", "Ghazi", "Hajji", "Idrissi", "Jamal",
    "Khalil", "Lamrani", "Mansouri", "Naciri", "Ouazzani",
    "Rami", "Saidi", "Tahiri", "Wahbi", "Zouheir",
]

PLATE_PREFIXES = [
    "A", "B", "D", "H", "W", "M",
]

VEHICLE_TYPES = ["car", "car", "car", "car", "motorcycle", "truck"]


class Command(BaseCommand):
    help = "Seed the database with lots of realistic test data"

    def add_arguments(self, parser):
        parser.add_argument("--clear", action="store_true", help="Clear all data before seeding")

    def handle(self, *args, **options):
        if options["clear"]:
            self.stdout.write("Clearing existing data...")
            Payment.objects.all().delete()
            Reservation.objects.all().delete()
            Stationing.objects.all().delete()
            Vehicle.objects.all().delete()
            Spot.objects.all().delete()
            Zone.objects.all().delete()
            Tariff.objects.all().delete()
            Parking.objects.all().delete()
            User.objects.filter(is_superuser=False).delete()
            self.stdout.write(self.style.SUCCESS("Data cleared."))

        self.create_users()
        self.create_parkings()
        self.create_vehicles()
        self.create_stationings()
        self.create_reservations()

        self.stdout.write(self.style.SUCCESS("\n=== SEED COMPLETE ==="))
        self.stdout.write(f"  Users:        {User.objects.count()}")
        self.stdout.write(f"  Parkings:     {Parking.objects.count()}")
        self.stdout.write(f"  Zones:        {Zone.objects.count()}")
        self.stdout.write(f"  Spots:        {Spot.objects.count()}")
        self.stdout.write(f"  Tariffs:      {Tariff.objects.count()}")
        self.stdout.write(f"  Vehicles:     {Vehicle.objects.count()}")
        self.stdout.write(f"  Stationings:  {Stationing.objects.count()}")
        self.stdout.write(f"  Payments:     {Payment.objects.count()}")
        self.stdout.write(f"  Reservations: {Reservation.objects.count()}")

    def create_users(self):
        self.stdout.write("Creating users...")

        managers = []
        for i in range(5):
            fn = FIRST_NAMES[i]
            ln = LAST_NAMES[i]
            u = User.objects.create_user(
                username=f"manager_{fn.lower()}",
                email=f"{fn.lower()}.{ln.lower()}@parking.ma",
                password="password123",
                first_name=fn,
                last_name=ln,
                role="manager",
            )
            managers.append(u)
        self.stdout.write(f"  -> {len(managers)} managers created")

        clients = []
        for i in range(50):
            fn = random.choice(FIRST_NAMES)
            ln = random.choice(LAST_NAMES)
            username = f"client_{fn.lower()}_{i}"
            u = User.objects.create_user(
                username=username,
                email=f"{username}@email.com",
                password="password123",
                first_name=fn,
                last_name=ln,
                role="client",
            )
            clients.append(u)
        self.stdout.write(f"  -> {len(clients)} clients created")

        admin_exists = User.objects.filter(role="admin", is_superuser=False).exists()
        if not admin_exists:
            User.objects.create_user(
                username="admin_parking",
                email="admin@parking.ma",
                password="password123",
                first_name="Admin",
                last_name="Principal",
                role="admin",
                is_staff=True,
            )
            self.stdout.write("  -> 1 admin created")

    def create_parkings(self):
        self.stdout.write("Creating parkings, zones, spots, tariffs...")

        for i, (city, street) in enumerate(MOROCCAN_CITIES):
            capacity = random.choice([80, 100, 150, 200, 250, 300])
            parking = Parking.objects.create(
                name=f"{PARKING_NAMES[i]} - {city}",
                address=f"{random.randint(1, 200)} {street}, {city}, Maroc",
                total_capacity=capacity,
                is_active=True,
            )

            Tariff.objects.create(
                parking=parking, name="Tarif Horaire",
                tariff_type="hourly", price=Decimal("5.00"),
            )
            Tariff.objects.create(
                parking=parking, name="Tarif Journalier",
                tariff_type="daily", price=Decimal("40.00"),
            )
            Tariff.objects.create(
                parking=parking, name="Abonnement Mensuel",
                tariff_type="monthly", price=Decimal("500.00"),
            )

            num_zones = random.randint(3, 6)
            spot_counter = 0
            for z in range(num_zones):
                zone_cap = capacity // num_zones
                zone = Zone.objects.create(
                    parking=parking,
                    name=ZONE_NAMES[z],
                    capacity=zone_cap,
                )

                for s in range(zone_cap):
                    spot_counter += 1
                    status = random.choices(
                        ["free", "occupied", "reserved"],
                        weights=[60, 30, 10],
                    )[0]
                    Spot.objects.create(
                        zone=zone,
                        number=f"{ZONE_NAMES[z][-1]}{spot_counter:03d}",
                        status=status,
                    )

            self.stdout.write(f"  -> {parking.name}: {num_zones} zones, {spot_counter} spots")

    def create_vehicles(self):
        self.stdout.write("Creating vehicles...")

        clients = list(User.objects.filter(role="client"))
        vehicles = []

        for client in clients:
            num_vehicles = random.randint(1, 3)
            for _ in range(num_vehicles):
                prefix = random.choice(PLATE_PREFIXES)
                number = random.randint(1000, 99999)
                region = random.randint(1, 80)
                plate = f"{prefix}-{number}-{region}"

                if not Vehicle.objects.filter(license_plate=plate).exists():
                    v = Vehicle.objects.create(
                        owner=client,
                        license_plate=plate,
                        vehicle_type=random.choice(VEHICLE_TYPES),
                    )
                    vehicles.append(v)

        for _ in range(30):
            prefix = random.choice(PLATE_PREFIXES)
            number = random.randint(1000, 99999)
            region = random.randint(1, 80)
            plate = f"{prefix}-{number}-{region}"
            if not Vehicle.objects.filter(license_plate=plate).exists():
                Vehicle.objects.create(
                    owner=None,
                    license_plate=plate,
                    vehicle_type=random.choice(VEHICLE_TYPES),
                )

        self.stdout.write(f"  -> {Vehicle.objects.count()} vehicles created")

    def create_stationings(self):
        self.stdout.write("Creating stationings & payments...")

        vehicles = list(Vehicle.objects.all())
        parkings = list(Parking.objects.all())
        now = timezone.now()
        stationings_created = 0
        payments_created = 0

        for days_ago in range(90, 0, -1):
            num_entries = random.randint(10, 40)
            for _ in range(num_entries):
                parking = random.choice(parkings)
                spots = list(Spot.objects.filter(zone__parking=parking))
                if not spots:
                    continue

                spot = random.choice(spots)
                vehicle = random.choice(vehicles)
                tariffs = list(Tariff.objects.filter(parking=parking))
                tariff = random.choice(tariffs) if tariffs else None

                entry = now - timedelta(
                    days=days_ago,
                    hours=random.randint(0, 23),
                    minutes=random.randint(0, 59),
                )

                has_exited = days_ago > 1 or random.random() < 0.7
                if has_exited:
                    duration_hours = random.choices(
                        [1, 2, 3, 4, 6, 8, 12, 24],
                        weights=[20, 25, 15, 10, 10, 10, 5, 5],
                    )[0]
                    exit_time = entry + timedelta(
                        hours=duration_hours,
                        minutes=random.randint(0, 59),
                    )
                    if tariff:
                        if tariff.tariff_type == "hourly":
                            price = tariff.price * duration_hours
                        elif tariff.tariff_type == "daily":
                            price = tariff.price * max(1, duration_hours // 24 + 1)
                        else:
                            price = tariff.price
                    else:
                        price = Decimal(str(duration_hours * 5))
                else:
                    exit_time = None
                    price = Decimal("0.00")

                stationing = Stationing(
                    vehicle=vehicle,
                    spot=spot,
                    tariff=tariff,
                    total_price=price,
                )
                stationing.save()
                Stationing.objects.filter(pk=stationing.pk).update(entry_time=entry)
                if exit_time:
                    Stationing.objects.filter(pk=stationing.pk).update(exit_time=exit_time)
                stationings_created += 1

                if has_exited and random.random() < 0.9:
                    payment = Payment(
                        stationing=stationing,
                        amount=price,
                        status=random.choices(
                            ["paid", "pending"],
                            weights=[85, 15],
                        )[0],
                    )
                    payment.save()
                    Payment.objects.filter(pk=payment.pk).update(
                        payment_time=exit_time + timedelta(minutes=random.randint(1, 10))
                    )
                    payments_created += 1

        self.stdout.write(f"  -> {stationings_created} stationings created")
        self.stdout.write(f"  -> {payments_created} payments created")

    def create_reservations(self):
        self.stdout.write("Creating reservations...")

        clients = list(User.objects.filter(role="client"))
        parkings = list(Parking.objects.all())
        now = timezone.now()
        count = 0

        for _ in range(100):
            client = random.choice(clients)
            parking = random.choice(parkings)
            spots = list(Spot.objects.filter(zone__parking=parking))
            if not spots:
                continue

            spot = random.choice(spots)
            days_offset = random.randint(-30, 14)
            start = now + timedelta(
                days=days_offset,
                hours=random.randint(8, 18),
            )
            duration = random.choice([2, 4, 6, 8, 12, 24])
            end = start + timedelta(hours=duration)
            is_active = days_offset >= 0

            Reservation.objects.create(
                user=client,
                spot=spot,
                start_time=start,
                end_time=end,
                is_active=is_active,
            )
            count += 1

        self.stdout.write(f"  -> {count} reservations created")
