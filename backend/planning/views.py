from decimal import Decimal
from math import radians, sin, cos, asin, sqrt

from django.db import transaction
from django.db.models import Q
from rest_framework.views import APIView
from rest_framework import permissions
from rest_framework.response import Response

from stations.models import Station
from .models import PlanningRun, VehicleRoute, RouteStop, RouteSegment
from cargo.models import CargoRequest
from routing.services import en_kisa_yol_geojson_ve_mesafe


class RunPlanningAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated, permissions.IsAdminUser]

    @transaction.atomic
    def post(self, request):
        planned_date = request.data.get("planned_date")
        mode = (request.data.get("mode", "FIXED") or "FIXED").upper()
        objective = (request.data.get("objective", "MIN_COST") or "MIN_COST").upper()

        if not planned_date:
            return Response({"detay": "planned_date zorunlu (YYYY-MM-DD)"}, status=400)

        if mode not in ("FIXED", "UNLIMITED"):
            return Response({"detay": "mode sadece FIXED veya UNLIMITED olabilir"}, status=400)

        if objective not in ("MIN_COST", "MIN_COST_MAX_COUNT", "MIN_COST_MAX_WEIGHT"):
            return Response({"detay": "objective geçersiz"}, status=400)

        def D(x) -> Decimal:
            return Decimal(str(x))

        STATUS_PENDING = CargoRequest.Status.BEKLEMEDE
        STATUS_PLANNED = CargoRequest.Status.PLANLANDI
        STATUS_REJECTED = CargoRequest.Status.REDDEDILDI

        kou = (
            Station.objects.filter(is_active=True)
            .filter(
                Q(name__iexact="Kocaeli Üniversitesi (Umuttepe)")
                | Q(name__iexact="Kocaeli Universitesi (Umuttepe)")
            )
            .first()
        )
        if not kou:
            return Response({"detay": "KOU istasyonu yok (seed calistir)."}, status=400)

        def haversine_km(lon1, lat1, lon2, lat2) -> float:
            r = 6371.0
            lon1, lat1, lon2, lat2 = map(radians, [float(lon1), float(lat1), float(lon2), float(lat2)])
            dlon = lon2 - lon1
            dlat = lat2 - lat1
            a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
            c = 2 * asin(sqrt(a))
            return r * c

        def greedy_order_from_depot(depot: Station, stations: list[Station]) -> list[Station]:
            remaining = [s for s in stations if s.id != depot.id]
            ordered = []
            cur_lon, cur_lat = depot.longitude, depot.latitude
            while remaining:
                nxt = min(remaining, key=lambda s: haversine_km(cur_lon, cur_lat, s.longitude, s.latitude))
                ordered.append(nxt)
                cur_lon, cur_lat = nxt.longitude, nxt.latitude
                remaining.remove(nxt)
            return ordered

        PlanningRun.objects.filter(planned_date=planned_date, is_active=True).update(is_active=False)

        CargoRequest.objects.filter(requested_date=planned_date).update(
            status=STATUS_PENDING,
            assigned_vehicle_id=None,
            assigned_run_id=None,
        )

        run = PlanningRun.objects.create(
            planned_date=planned_date,
            mode=mode,
            objective=objective,
            base_vehicle_capacities=request.data.get("base_vehicle_capacities", [500, 750, 1000]),
            km_cost=D(request.data.get("km_cost", 1)),
            rental_vehicle_capacity_kg=D(request.data.get("rental_vehicle_capacity_kg", 500)),
            rental_vehicle_cost=D(request.data.get("rental_vehicle_cost", 200)),
            created_by=request.user,
            is_active=True,
        )

        vehicles: list[VehicleRoute] = []
        next_vehicle_no = 1
        for cap in run.base_vehicle_capacities:
            vehicles.append(
                VehicleRoute.objects.create(
                    planning_run=run,
                    vehicle_no=next_vehicle_no,
                    capacity_kg=D(cap),
                    is_rented=False,
                    used_weight_kg=D(0),
                    used_count=0,
                    total_km=D(0),
                    total_cost=D(0),
                )
            )
            next_vehicle_no += 1

        cargos = list(
            CargoRequest.objects.filter(
                requested_date=planned_date,
                status=STATUS_PENDING,
            ).select_related("station")
        )

        if objective == "MIN_COST_MAX_COUNT":
            cargos.sort(key=lambda c: int(c.cargo_count), reverse=True)
        elif objective == "MIN_COST_MAX_WEIGHT":
            cargos.sort(key=lambda c: float(c.total_weight_kg), reverse=True)
        else:
            cargos.sort(key=lambda c: float(c.total_weight_kg), reverse=True)

        vehicle_station_ids: dict[int, set[int]] = {v.id: set() for v in vehicles}
        station_cache: dict[int, Station] = {kou.id: kou}

        def get_station_cached(st_id: int) -> Station | None:
            if st_id in station_cache:
                return station_cache[st_id]
            st = Station.objects.filter(id=st_id).only("id", "latitude", "longitude", "name").first()
            if st:
                station_cache[st.id] = st
            return st

        def araca_sigar_mi(cargo: CargoRequest, arac: VehicleRoute) -> bool:
            return (arac.used_weight_kg + D(cargo.total_weight_kg)) <= arac.capacity_kg

        def tahmini_ek_km(arac: VehicleRoute, station: Station) -> float:
            sids = vehicle_station_ids.get(arac.id, set())
            if station.id in sids:
                return 0.0
            if not sids:
                return 2.0 * haversine_km(kou.longitude, kou.latitude, station.longitude, station.latitude)

            nearest = None
            for sid in sids:
                st = get_station_cached(sid)
                if not st:
                    continue
                d = haversine_km(st.longitude, st.latitude, station.longitude, station.latitude)
                if nearest is None or d < nearest:
                    nearest = d

            if nearest is None:
                return 2.0 * haversine_km(kou.longitude, kou.latitude, station.longitude, station.latitude)
            return 2.0 * float(nearest)

        def kargoyu_araca_yerlestir(cargo: CargoRequest, arac: VehicleRoute) -> None:
            cargo.status = STATUS_PLANNED
            cargo.assigned_vehicle_id = arac.id
            cargo.assigned_run_id = run.id
            cargo.save(update_fields=["status", "assigned_vehicle_id", "assigned_run_id"])

            arac.used_weight_kg = arac.used_weight_kg + D(cargo.total_weight_kg)
            arac.used_count = int(arac.used_count) + int(cargo.cargo_count)
            arac.save(update_fields=["used_weight_kg", "used_count"])

            if cargo.station_id and cargo.station:
                station_cache[cargo.station_id] = cargo.station
                vehicle_station_ids.setdefault(arac.id, set()).add(cargo.station_id)

        def kargoyu_reddet(cargo: CargoRequest) -> None:
            cargo.status = STATUS_REJECTED
            cargo.assigned_vehicle_id = None
            cargo.assigned_run_id = run.id
            cargo.save(update_fields=["status", "assigned_vehicle_id", "assigned_run_id"])

        def yeni_kiralik_arac() -> VehicleRoute:
            nonlocal next_vehicle_no
            kiralik = VehicleRoute.objects.create(
                planning_run=run,
                vehicle_no=next_vehicle_no,
                capacity_kg=run.rental_vehicle_capacity_kg,
                is_rented=True,
                used_weight_kg=D(0),
                used_count=0,
                total_km=D(0),
                total_cost=D(0),
            )
            next_vehicle_no += 1
            vehicles.append(kiralik)
            vehicle_station_ids[kiralik.id] = set()
            return kiralik

        for c in cargos:
            if not c.station_id or not c.station:
                kargoyu_reddet(c)
                continue

            best_vehicle = None
            best_extra_cost = None

            for v in vehicles:
                if not araca_sigar_mi(c, v):
                    continue
                ek_km = tahmini_ek_km(v, c.station)
                ek_cost = D(ek_km) * run.km_cost
                if best_extra_cost is None or ek_cost < best_extra_cost:
                    best_extra_cost = ek_cost
                    best_vehicle = v

            if best_vehicle is None:
                if mode == "UNLIMITED":
                    kiralik = yeni_kiralik_arac()
                    if araca_sigar_mi(c, kiralik):
                        kargoyu_araca_yerlestir(c, kiralik)
                    else:
                        kargoyu_reddet(c)
                else:
                    kargoyu_reddet(c)
                continue

            if mode == "UNLIMITED" and best_extra_cost is not None and best_extra_cost > run.rental_vehicle_cost:
                kiralik = yeni_kiralik_arac()
                if araca_sigar_mi(c, kiralik):
                    kargoyu_araca_yerlestir(c, kiralik)
                else:
                    kargoyu_araca_yerlestir(c, best_vehicle)
            else:
                kargoyu_araca_yerlestir(c, best_vehicle)

        for v in vehicles:
            assigned = CargoRequest.objects.filter(
                assigned_run_id=run.id,
                assigned_vehicle_id=v.id,
                status=STATUS_PLANNED,
            ).select_related("station")

            v.stops.all().delete()
            v.segments.all().delete()

            unique: dict[int, Station] = {}
            for c in assigned:
                if c.station_id and c.station:
                    unique[c.station_id] = c.station

            district_stops = list(unique.values())

            if not district_stops:
                v.total_km = D(0)
                v.total_cost = run.rental_vehicle_cost if v.is_rented else D(0)
                v.save(update_fields=["total_km", "total_cost"])
                continue

            district_stops = greedy_order_from_depot(kou, district_stops)
            full_stops = [kou] + district_stops + [kou]

            for idx, s in enumerate(full_stops, start=1):
                RouteStop.objects.create(
                    vehicle_route=v,
                    station_name=s.name,
                    latitude=s.latitude,
                    longitude=s.longitude,
                    stop_order=idx,
                )

            created_stops = list(v.stops.all().order_by("stop_order"))

            toplam_km = D(0)
            for i in range(len(created_stops) - 1):
                a = created_stops[i]
                b = created_stops[i + 1]

                geojson, km_float = en_kisa_yol_geojson_ve_mesafe(
                    float(a.longitude), float(a.latitude),
                    float(b.longitude), float(b.latitude),
                )

                km = D(km_float)

                RouteSegment.objects.create(
                    vehicle_route=v,
                    from_order=a.stop_order,
                    to_order=b.stop_order,
                    distance_km=km,
                    polyline_geojson=geojson,
                )

                toplam_km += km

            toplam_maliyet = toplam_km * run.km_cost
            if v.is_rented:
                toplam_maliyet += run.rental_vehicle_cost

            v.total_km = toplam_km
            v.total_cost = toplam_maliyet
            v.save(update_fields=["total_km", "total_cost"])

        rejected_count = CargoRequest.objects.filter(
            requested_date=planned_date,
            assigned_run_id=run.id,
            status=STATUS_REJECTED,
        ).count()

        return Response(
            {
                "run_id": run.id,
                "planned_date": str(run.planned_date),
                "mode": run.mode,
                "objective": run.objective,
                "arac_sayisi": len(vehicles),
                "reddedilen_kargo_sayisi": rejected_count,
            }
        )




