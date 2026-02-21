from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = (
        ('admin', 'Administrateur'),
        ('manager', 'Gestionnaire'),
        ('client', 'Client'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='client')

    def __str__(self):
        return f"{self.username} ({self.role})"

class Parking(models.Model):
    name = models.CharField(max_length=100)
    address = models.TextField()
    total_capacity = models.IntegerField()
    # Added for global config
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Tariff(models.Model):
    TARIFF_TYPES = (
        ('hourly', 'Horaire'),
        ('daily', 'Journalier'),
        ('monthly', 'Mensuel/Abonnement'),
    )
    parking = models.ForeignKey(Parking, related_name='tariffs', on_delete=models.CASCADE)
    name = models.CharField(max_length=50)
    tariff_type = models.CharField(max_length=20, choices=TARIFF_TYPES)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    
    def __str__(self):
        return f"{self.parking.name} - {self.name} ({self.price}€)"

class Zone(models.Model):
    parking = models.ForeignKey(Parking, related_name='zones', on_delete=models.CASCADE)
    name = models.CharField(max_length=50) # e.g., 'Zone A', 'Section 1'
    capacity = models.IntegerField()

    def __str__(self):
        return f"{self.parking.name} - {self.name}"

class Spot(models.Model):
    STATUS_CHOICES = (
        ('free', 'Libre'),
        ('occupied', 'Occupée'),
        ('reserved', 'Réservée'),
    )
    zone = models.ForeignKey(Zone, related_name='spots', on_delete=models.CASCADE)
    number = models.CharField(max_length=10) # e.g., 'A1', 'A2'
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='free')

    def __str__(self):
        return f"{self.zone.name} - {self.number}"

class Vehicle(models.Model):
    TYPE_CHOICES = (
        ('car', 'Voiture'),
        ('motorcycle', 'Moto'),
        ('truck', 'Camion'),
    )
    owner = models.ForeignKey(User, related_name='vehicles', on_delete=models.CASCADE, null=True, blank=True)
    license_plate = models.CharField(max_length=20, unique=True)
    vehicle_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='car')

    def __str__(self):
        return self.license_plate

class Stationing(models.Model):
    vehicle = models.ForeignKey(Vehicle, related_name='stationings', on_delete=models.CASCADE)
    spot = models.ForeignKey(Spot, related_name='stationings', on_delete=models.SET_NULL, null=True)
    tariff = models.ForeignKey(Tariff, on_delete=models.SET_NULL, null=True, blank=True)
    entry_time = models.DateTimeField(auto_now_add=True)
    exit_time = models.DateTimeField(null=True, blank=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    def __str__(self):
        return f"{self.vehicle.license_plate} at {self.entry_time}"

class Payment(models.Model):
    stationing = models.OneToOneField(Stationing, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_time = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, default='paid') # e.g., 'pending', 'paid'

    def __str__(self):
        return f"Payment {self.id} for {self.stationing}"

class Reservation(models.Model):
    user = models.ForeignKey(User, related_name='reservations', on_delete=models.CASCADE)
    spot = models.ForeignKey(Spot, related_name='reservations', on_delete=models.CASCADE)
    start_time = models.DateTimeField()
    end_time = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Reservation {self.id} by {self.user.username}"
