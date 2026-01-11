from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal, ROUND_HALF_UP

from django.contrib.auth import get_user_model
from django.db import transaction

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, IsAdminUser

from cargo.models import CargoRequest
from stations.models import Station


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
    1: [
        ("Başiskele", 10, 120),
        ("Çayırova", 8, 80),
        ("Darıca", 15, 200),
        ("Derince", 10, 150),
        ("Dilovası", 12, 180),
        ("Gebze", 5, 70),
        ("Gölcük", 7, 90),
        ("Kandıra", 6, 60),
        ("Karamürsel", 9, 110),
        ("Kartepe", 11, 130),
        ("Körfez", 6, 75),
        ("İzmit", 14, 160),
    ],
    2: [
        ("Başiskele", 40, 200),
        ("Çayırova", 35, 175),
        ("Darıca", 10, 150),
        ("Derince", 5, 100),
        ("Gebze", 8, 120),
        ("İzmit", 20, 160),
    ],
    3: [
        ("Çayırova", 3, 700),
        ("Dilovası", 4, 800),
        ("Gebze", 5, 900),
        ("İzmit", 5, 300),
    ],
    4: [
        ("Başiskele", 30, 300),
        ("Gölcük", 15, 220),
        ("Kandıra", 5, 250),
        ("Karamürsel", 20, 180),
        ("Kartepe", 10, 200),
        ("Körfez", 8, 400),
    ],
}

def parse_planned_date(value) -> date | None:
    if value is None or value == "":
        return None
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, str):
        s = value.strip()
        try:
            if "." in s:
                return datetime.strptime(s, "%d.%m.%Y").date()
            return date.fromisoformat(s)
        except Exception:
            return None
    return None

def get_effective_user(request):
    user = getattr(request, "user", None)
    if user is not None and getattr(user, "is_authenticated", False):
        return user
    
    
    User = get_user_model()
    return User.objects.filter(is_superuser=True).first() or User.objects.first()

def find_station_for_district(district_tr: str) -> Station | None:
    d_ascii = to_ascii(district_tr).strip()
    return (
        Station.objects.filter(name__iexact=d_ascii).first()
        or Station.objects.filter(name__icontains=d_ascii).first()
        or Station.objects.filter(name__icontains=district_tr).first()
    )

def get_pending_status():
    try:
        if hasattr(CargoRequest.Status, 'PENDING'):
             return CargoRequest.Status.PENDING
        return "PENDING"
    except Exception:
        return "PENDING"

class LoadScenarioAPIView(APIView):
    
    permission_classes = [IsAuthenticated, IsAdminUser]

    @transaction.atomic
    def post(self, request):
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

        planned_date = parse_planned_date(request.data.get("planned_date"))
        if planned_date is None:
            return Response({"detail": "planned_date geçersiz"}, status=400)

        user = get_effective_user(request)

       
        CargoRequest.objects.filter(
            requested_date=planned_date, 
            source="SCENARIO"
        ).delete()

        pending = get_pending_status()
        missing = []
        created = 0
        total_weight = Decimal("0")
        total_count = 0

        for district, count, weight_total in SCENARIOS[scenario]:
            count = int(count)
            weight_total = Decimal(str(weight_total))

            if count <= 0 or weight_total <= 0:
                continue

            station = find_station_for_district(district)
            if not station:
                missing.append(district)
                continue

            per_piece = (weight_total / Decimal(count)).quantize(
                Decimal("0.01"), rounding=ROUND_HALF_UP
            )

            for _ in range(count):
                data = dict(
                    station=station,
                    requested_date=planned_date,
                    cargo_count=1,
                    total_weight_kg=per_piece,
                    status=pending,
                    user=user,
                    source="SCENARIO", 
                )
                
                CargoRequest.objects.create(**data)
                created += 1

            total_weight += weight_total
            total_count += count

        return Response({
            "success": True,
            "scenario": scenario,
            "planned_date": planned_date.isoformat(),
            "created_records": created,
            "missing_stations": missing,
            "scenario_total_weight_kg": float(total_weight),
            "scenario_total_cargo_count": total_count,
            "chunk_capacity_kg": 500.0,
        })