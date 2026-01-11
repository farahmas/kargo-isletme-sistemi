from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP

from django.db import transaction
from rest_framework.views import APIView
from rest_framework import permissions
from rest_framework.response import Response

from cargo.models import CargoRequest
from stations.models import Station
from .models import PlanningRun, VehicleRoute


try:
    from stations.models import to_ascii 
except Exception:
    def to_ascii(text: str) -> str:
        table = str.maketrans({
            "ç": "c", "Ç": "C",
            "ğ": "g", "Ğ": "G",
            "ı": "i", "İ": "I",
            "ö": "o", "Ö": "O",
            "ş": "s", "Ş": "S",
            "ü": "u", "Ü": "U",
        })
        return text.translate(table)

SCENARIOS = {
    1: [("Başiskele", 10, 120), ("Çayırova", 8, 80), ("Darıca", 15, 200), ("Derince", 10, 150),
        ("Dilovası", 12, 180), ("Gebze", 5, 70), ("Gölcük", 7, 90), ("Kandıra", 6, 60),
        ("Karamürsel", 9, 110), ("Kartepe", 11, 130), ("Körfez", 6, 75), ("İzmit", 14, 160)],
    2: [("Başiskele", 40, 200), ("Çayırova", 35, 175), ("Darıca", 10, 150), ("Derince", 5, 100),
        ("Gebze", 8, 120), ("İzmit", 20, 160)],
    3: [("Çayırova", 3, 700), ("Dilovası", 4, 800), ("Gebze", 5, 900), ("İzmit", 5, 300)],
    4: [("Başiskele", 30, 300), ("Gölcük", 15, 220), ("Kandıra", 5, 250), ("Karamürsel", 20, 180),
        ("Kartepe", 10, 200), ("Körfez", 8, 400)],
}

def parse_date(value):
    if not value:
        return None
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, str):
        s = value.strip()
        try:
            return date.fromisoformat(s)
        except Exception:
            return None
    return None

def find_station(district_tr: str):
    d_ascii = to_ascii(district_tr).strip()
    return (
        Station.objects.filter(name__iexact=d_ascii).first()
        or Station.objects.filter(name__icontains=d_ascii).first()
        or Station.objects.filter(name__icontains=district_tr).first()
    )


class MyRouteAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        tarih = request.query_params.get("date")
        if not tarih:
            return Response({"detay": "date=YYYY-MM-DD zorunlu"}, status=400)

        run = PlanningRun.objects.filter(
            planned_date=tarih,
            is_active=True
        ).order_by("-id").first()

        if not run:
            return Response(
                {"detay": "Bu tarih için aktif planlama (sefer) yok"},
                status=404
            )

        cargos = CargoRequest.objects.filter(
            user=request.user,
            requested_date=tarih,
            assigned_run_id=run.id,
            status=CargoRequest.Status.PLANLANDI,
            assigned_vehicle_id__isnull=False,
        ).only("assigned_vehicle_id")

        vehicle_ids = sorted(set(c.assigned_vehicle_id for c in cargos))
        if not vehicle_ids:
            return Response(
                {"detay": "Bu tarih için atanmış rota bulunamadı"},
                status=404
            )

        routes_qs = (
            VehicleRoute.objects
            .filter(id__in=vehicle_ids, planning_run=run)
            .prefetch_related("stops", "segments")
            .order_by("vehicle_no")
        )

        rotalar = []
        for vr in routes_qs:
            rotalar.append({
                "vehicle_id": vr.id,
                "vehicle_no": vr.vehicle_no,
                "total_km": float(vr.total_km),
                "total_cost": float(vr.total_cost),
                "stops": list(vr.stops.values()),
                "segments": list(vr.segments.values()),
            })

        return Response({
            "run_id": run.id,
            "planned_date": str(run.planned_date),
            "routes": rotalar,
        })



class UserLoadScenarioAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        scenario_raw = request.data.get("scenario")
        try:
            if isinstance(scenario_raw, str) and scenario_raw.startswith("SCENARIO_"):
                scenario = int(scenario_raw.split("_")[1])
            else:
                scenario = int(scenario_raw)
        except Exception:
            return Response({"detail": "Geçersiz senaryo"}, status=400)

        if scenario not in SCENARIOS:
            return Response({"detail": "Geçersiz senaryo"}, status=400)

        planned_date = parse_date(request.data.get("requested_date"))
        if not planned_date:
            return Response({"detail": "requested_date zorunlu (YYYY-MM-DD)"}, status=400)

        
        CargoRequest.objects.filter(
            user=request.user,
            requested_date=planned_date,
            assigned_run_id__isnull=True,
        ).delete()

        created = 0
        missing = []
        total_weight = Decimal("0")
        total_count = 0

        
        try:
            status_pending = CargoRequest.Status.PENDING
        except AttributeError:
            status_pending = "PENDING"

        for district, count, weight_total in SCENARIOS[scenario]:
            count = int(count)
            weight_total = Decimal(str(weight_total))

            station = find_station(district)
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
                    status=status_pending,
                )
                created += 1

            total_weight += weight_total
            total_count += count

        return Response({
            "success": True,
            "scenario": scenario,
            "requested_date": planned_date.isoformat(),
            "created_records": created,
            "missing_stations": missing,
            "scenario_total_weight_kg": float(total_weight),
            "scenario_total_cargo_count": total_count,
        })