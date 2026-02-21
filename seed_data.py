import os
import django
import random
from datetime import timedelta
from django.utils import timezone
from decimal import Decimal

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'parking_backend.settings')
django.setup()

from parking.models import User, Parking, Zone, Spot, Vehicle, Stationing, Tariff

def seed():
    print("Seeding data...")
    
    # 1. Create Parking
    parking, _ = Parking.objects.get_or_create(
        name="Parking Central", 
        defaults={"address": "123 Rue de la République", "total_capacity": 50}
    )
    
    # 2. Create Zones
    zone_a, _ = Zone.objects.get_or_create(name="Zone A", parking=parking, defaults={"capacity": 25})
    zone_b, _ = Zone.objects.get_or_create(name="Zone B", parking=parking, defaults={"capacity": 25})
    
    # 3. Create Spots
    for i in range(1, 11):
        Spot.objects.get_or_create(number=f"A{i}", zone=zone_a)
        Spot.objects.get_or_create(number=f"B{i}", zone=zone_b)
        
    # 4. Create Tariffs
    tariff_h, _ = Tariff.objects.get_or_create(
        parking=parking, 
        tariff_type='hourly', 
        name="Tarif Horaire Standard",
        defaults={"price": Decimal('5.00')}
    )
    tariff_d, _ = Tariff.objects.get_or_create(
        parking=parking, 
        tariff_type='daily', 
        name="Tarif Journalier",
        defaults={"price": Decimal('20.00')}
    )
    
    # 5. Create some Users
    client_user, created = User.objects.get_or_create(username="client_test")
    if created:
        client_user.set_password("password123")
        client_user.role = "client"
        client_user.save()
        
    # 6. Create Vehicles
    v1, _ = Vehicle.objects.get_or_create(license_plate="AB-123-CD", defaults={"vehicle_type": "car", "owner": client_user})
    v2, _ = Vehicle.objects.get_or_create(license_plate="XY-987-ZZ", defaults={"vehicle_type": "car", "owner": client_user})
    
    # 7. Create Past Stationing Sessions (for reports)
    now = timezone.now()
    for i in range(1, 15):
        days_ago = random.randint(0, 5)
        hours_ago = random.randint(2, 48)
        start = now - timedelta(days=days_ago, hours=hours_ago)
        duration_h = random.randint(1, 4)
        end = start + timedelta(hours=duration_h)
        
        spot = Spot.objects.filter(zone=zone_a).order_by('?').first()
        
        stationing = Stationing.objects.create(
            vehicle=v1 if i % 2 == 0 else v2,
            spot=spot,
            tariff=tariff_h,
            entry_time=start,
            exit_time=end,
            total_price=Decimal(str(duration_h * 5))
        )
        print(f"Created session: {stationing}")

    print("Seeding completed!")

if __name__ == "__main__":
    seed()
