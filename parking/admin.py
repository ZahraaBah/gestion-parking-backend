from django.contrib import admin
from .models import User, Parking, Zone, Spot, Vehicle, Stationing, Payment, Tariff, Reservation

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'role')

@admin.register(Parking)
class ParkingAdmin(admin.ModelAdmin):
    list_display = ('name', 'address', 'total_capacity', 'is_active')

@admin.register(Zone)
class ZoneAdmin(admin.ModelAdmin):
    list_display = ('name', 'parking', 'capacity')

@admin.register(Spot)
class SpotAdmin(admin.ModelAdmin):
    list_display = ('number', 'zone', 'status')
    list_filter = ('status', 'zone')

@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('license_plate', 'owner', 'vehicle_type')

@admin.register(Stationing)
class StationingAdmin(admin.ModelAdmin):
    list_display = ('vehicle', 'spot', 'entry_time', 'exit_time', 'total_price')

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('stationing', 'amount', 'payment_time', 'status')

@admin.register(Tariff)
class TariffAdmin(admin.ModelAdmin):
    list_display = ('name', 'parking', 'tariff_type', 'price')

@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ('user', 'spot', 'start_time', 'end_time', 'is_active')
