from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.db import models
from decimal import Decimal
from .models import User, Parking, Zone, Spot, Vehicle, Stationing, Payment, Tariff, Reservation
from .serializers import (UserSerializer, ParkingSerializer, ZoneSerializer, 
                          SpotSerializer, VehicleSerializer, StationingSerializer, 
                          PaymentSerializer, TariffSerializer, ReservationSerializer)

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_permissions(self):
        if self.action == 'register':
            return [permissions.AllowAny()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'admin':
            return User.objects.all()
        return User.objects.filter(id=user.id)

    def list(self, request, *args, **kwargs):
        if request.user.role not in ['admin']:
            return Response(
                {"detail": "Vous n'avez pas la permission de voir la liste des utilisateurs."},
                status=status.HTTP_403_FORBIDDEN,
            )
        return super().list(request, *args, **kwargs)

    def check_permissions(self, request):
        super().check_permissions(request)
        if self.action not in ['list', 'retrieve', 'me', 'register']:
            if request.user.role != 'admin':
                self.permission_denied(request, message="Seul l'administrateur peut modifier les utilisateurs.")

    @action(detail=False, methods=['get'], permission_classes=[permissions.IsAuthenticated])
    def me(self, request):
        serializer = self.get_serializer(request.user)
        return Response(serializer.data)

    @action(detail=False, methods=['post'], permission_classes=[permissions.AllowAny])
    def register(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class ParkingViewSet(viewsets.ModelViewSet):
    queryset = Parking.objects.all()
    serializer_class = ParkingSerializer

class ZoneViewSet(viewsets.ModelViewSet):
    queryset = Zone.objects.all()
    serializer_class = ZoneSerializer

class SpotViewSet(viewsets.ModelViewSet):
    queryset = Spot.objects.all()
    serializer_class = SpotSerializer

class VehicleViewSet(viewsets.ModelViewSet):
    queryset = Vehicle.objects.all()
    serializer_class = VehicleSerializer

class TariffViewSet(viewsets.ModelViewSet):
    queryset = Tariff.objects.all()
    serializer_class = TariffSerializer

class ReservationViewSet(viewsets.ModelViewSet):
    queryset = Reservation.objects.all()
    serializer_class = ReservationSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

class StationingViewSet(viewsets.ModelViewSet):
    queryset = Stationing.objects.all()
    serializer_class = StationingSerializer

    @action(detail=False, methods=['post'], url_path='enter')
    def enter_parking(self, request):
        license_plate = request.data.get('license_plate')
        vehicle_type = request.data.get('vehicle_type', 'car')
        tariff_id = request.data.get('tariff')
        
        vehicle, created = Vehicle.objects.get_or_create(
            license_plate=license_plate,
            defaults={'vehicle_type': vehicle_type}
        )

        if Stationing.objects.filter(vehicle=vehicle, exit_time__isnull=True).exists():
            return Response({"error": "Vehicle already in parking"}, status=status.HTTP_400_BAD_REQUEST)

        spot = Spot.objects.filter(status='free').first()
        if not spot:
            return Response({"error": "No free spots available"}, status=status.HTTP_400_BAD_REQUEST)

        # Handle tariff
        tariff = None
        if tariff_id:
            try:
                tariff = Tariff.objects.get(id=tariff_id)
            except Tariff.DoesNotExist:
                pass
        
        if not tariff:
            # Try to get first hourly tariff for this spot's parking
            tariff = Tariff.objects.filter(parking=spot.zone.parking, tariff_type='hourly').first()

        stationing = Stationing.objects.create(vehicle=vehicle, spot=spot, tariff=tariff)
        spot.status = 'occupied'
        spot.save()

        return Response(self.get_serializer(stationing).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'], url_path='exit')
    def exit_parking(self, request):
        license_plate = request.data.get('license_plate')
        
        try:
            vehicle = Vehicle.objects.get(license_plate=license_plate)
            stationing = Stationing.objects.get(vehicle=vehicle, exit_time__isnull=True)
        except (Vehicle.DoesNotExist, Stationing.DoesNotExist):
            return Response({"error": "Vehicle not found in parking"}, status=status.HTTP_404_NOT_FOUND)

        stationing.exit_time = timezone.now()
        duration = stationing.exit_time - stationing.entry_time
        
        # Calculation based on tariff type
        price_per_unit = Decimal('5.0') # fallback
        if stationing.tariff:
            price_per_unit = stationing.tariff.price
            
            if stationing.tariff.tariff_type == 'hourly':
                units = Decimal(str(max(1, duration.total_seconds() / 3600)))
            elif stationing.tariff.tariff_type == 'daily':
                units = Decimal(str(max(1, duration.total_seconds() / 86400)))
            elif stationing.tariff.tariff_type == 'monthly':
                units = Decimal('1') 
            else:
                units = Decimal(str(max(1, duration.total_seconds() / 3600)))
        else:
            units = Decimal(str(max(1, duration.total_seconds() / 3600)))

        stationing.total_price = (units * price_per_unit).quantize(Decimal('0.00'))
        stationing.save()

        if stationing.spot:
            stationing.spot.status = 'free'
            stationing.spot.save()

        return Response(self.get_serializer(stationing).data)

    @action(detail=False, methods=['get'], url_path='stats')
    def dashboard_stats(self, request):
        total_spots = Spot.objects.count()
        occupied_spots = Spot.objects.filter(status__in=['occupied', 'reserved']).count()
        occupation_rate = (occupied_spots / total_spots * 100) if total_spots > 0 else 0
        
        today = timezone.now().date()
        daily_revenue = Stationing.objects.filter(
            exit_time__date=today
        ).aggregate(models.Sum('total_price'))['total_price__sum'] or 0

        first_day_of_month = today.replace(day=1)
        monthly_revenue = Stationing.objects.filter(
            exit_time__date__gte=first_day_of_month
        ).aggregate(models.Sum('total_price'))['total_price__sum'] or 0

        recent_activity = Stationing.objects.all().order_by('-entry_time')[:5]
        
        return Response({
            "occupation_rate": f"{round(occupation_rate, 1)}%",
            "free_spots": total_spots - occupied_spots,
            "daily_revenue": f"{daily_revenue} €",
            "monthly_revenue": f"{monthly_revenue} €",
            "recent_activity": StationingSerializer(recent_activity, many=True).data
        })

class PaymentViewSet(viewsets.ModelViewSet):
    queryset = Payment.objects.all()
    serializer_class = PaymentSerializer
