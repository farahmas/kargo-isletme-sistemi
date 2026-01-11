from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from django.db import transaction  
from datetime import timedelta, date, datetime 
from decimal import Decimal, ROUND_HALF_UP 

from .models import CargoRequest
from .serializers import CargoRequestSerializer
from stations.models import Station 

from planning.views_scenario import SCENARIOS, parse_planned_date, find_station_for_district, get_pending_status

class CargoRequestViewSet(viewsets.ModelViewSet):
    serializer_class = CargoRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = CargoRequest.objects.all().order_by("-created_at")

        requested_date = self.request.query_params.get("requested_date")
        if requested_date:
            qs = qs.filter(requested_date=requested_date)

        if not (self.request.user.is_staff or self.request.user.is_superuser):
            qs = qs.filter(user=self.request.user, source="USER")

        return qs

    def perform_create(self, serializer):
        tomorrow = timezone.localdate() + timedelta(days=1)

        try:
            if hasattr(CargoRequest.Status, 'PENDING'):
                pending = CargoRequest.Status.PENDING
            else:
                pending = "PENDING"
        except Exception:
            pending = "PENDING"

        serializer.save(
            user=self.request.user,
            requested_date=tomorrow,
            status=pending,
            source="USER"
        )

    @action(detail=False, methods=["get"], url_path="my-vehicle")
    def my_vehicle(self, request):
        cargo = (
            CargoRequest.objects
            .filter(
                user=request.user,
                assigned_vehicle_id__isnull=False
            )
            .order_by("-created_at")
            .first()
        )

        if not cargo:
            return Response(
                {"assigned": False},
                status=status.HTTP_200_OK
            )

        return Response(
            {
                "assigned": True,
                "assigned_vehicle_id": cargo.assigned_vehicle_id,
                "assigned_run_id": cargo.assigned_run_id,
            },
            status=status.HTTP_200_OK
        )

    @action(detail=True, methods=["post"], url_path="cancel")
    def cancel(self, request, pk=None):
        cargo = self.get_object()

        try:
            if hasattr(CargoRequest.Status, 'PENDING'):
                pending = CargoRequest.Status.PENDING
            elif hasattr(CargoRequest.Status, 'BEKLEMEDE'):
                pending = CargoRequest.Status.BEKLEMEDE
            else:
                pending = "PENDING"
        except Exception:
            pending = "PENDING"

        try:
            if hasattr(CargoRequest.Status, 'REJECTED'):
                rejected = CargoRequest.Status.REJECTED
            elif hasattr(CargoRequest.Status, 'REDDEDILDI'):
                rejected = CargoRequest.Status.REDDEDILDI
            else:
                rejected = "REJECTED"
        except Exception:
            rejected = "REJECTED"

        if cargo.status != pending:
            return Response(
                {"error": "Bu kargo iptal edilemez. (Zaten işleme alınmış veya iptal edilmiş)"},
                status=status.HTTP_400_BAD_REQUEST
            )

        cargo.status = rejected
        cargo.save()

        return Response({"success": True}, status=status.HTTP_200_OK)

    @action(detail=False, methods=["post"], url_path="load-scenario")
    @transaction.atomic
    def load_scenario(self, request):
        scenario_raw = request.data.get("scenario")
        try:
            if isinstance(scenario_raw, str) and scenario_raw.startswith("SCENARIO_"):
                scenario = int(scenario_raw.split("_")[1])
            else:
                scenario = int(scenario_raw)
        except Exception:
            return Response({"detail": "Geçersiz senaryo formatı"}, status=400)

        if scenario not in SCENARIOS:
            return Response({"detail": "Geçersiz senaryo"}, status=400)

        planned_date = parse_planned_date(request.data.get("planned_date") or request.data.get("requested_date"))
        if planned_date is None:
            return Response({"detail": "planned_date geçersiz"}, status=400)

        
        CargoRequest.objects.filter(user=request.user, requested_date=planned_date).delete()

        pending = get_pending_status()
        missing = []
        created = 0

        for district, count, weight_total in SCENARIOS[scenario]:
            count = int(count)
            weight_total = Decimal(str(weight_total))
            if count <= 0 or weight_total <= 0:
                continue

            station = find_station_for_district(district)
            if not station:
                missing.append(district)
                continue

            per_piece = (weight_total / Decimal(count)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

            for _ in range(count):
                CargoRequest.objects.create(
                    user=request.user,              
                    station=station,
                    requested_date=planned_date,
                    cargo_count=1,
                    total_weight_kg=per_piece,
                    status=pending,
                )
                created += 1

        return Response(
            {
                "success": True,
                "scenario": scenario,
                "planned_date": planned_date.isoformat(),
                "created_records": created,
                "missing_stations": missing,
            },
            status=status.HTTP_200_OK,
        )