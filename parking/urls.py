from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (UserViewSet, ParkingViewSet, ZoneViewSet, 
                    SpotViewSet, VehicleViewSet, StationingViewSet, 
                    PaymentViewSet, TariffViewSet, ReservationViewSet)

router = DefaultRouter()
router.register(r'users', UserViewSet)
router.register(r'parkings', ParkingViewSet)
router.register(r'zones', ZoneViewSet)
router.register(r'spots', SpotViewSet)
router.register(r'vehicles', VehicleViewSet)
router.register(r'stationings', StationingViewSet)
router.register(r'payments', PaymentViewSet)
router.register(r'tariffs', TariffViewSet)
router.register(r'reservations', ReservationViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
