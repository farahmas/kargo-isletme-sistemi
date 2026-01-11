from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from rest_framework import permissions
from rest_framework.response import Response

from .models import PlanningRun, VehicleRoute
from cargo.models import CargoRequest


class PlanningRunsAPIView(APIView):
    
    permission_classes = [permissions.IsAuthenticated, permissions.IsAdminUser]

    def get(self, request):
        tarih = request.query_params.get("date")

        qs = PlanningRun.objects.all().order_by("-id")
        if tarih:
            qs = qs.filter(planned_date=tarih)

        qs = qs.prefetch_related("vehicle_routes")

        sonuc = []
        for run in qs:
            araclar = list(run.vehicle_routes.all())

            toplam_km = sum(float(v.total_km) for v in araclar)
            toplam_maliyet = sum(float(v.total_cost) for v in araclar)

            sonuc.append({
                "run_id": run.id,
                "planned_date": str(run.planned_date),
                "mode": run.mode,
                "objective": run.objective,
                "is_active": run.is_active,
                "km_cost": float(run.km_cost),
                "rental_vehicle_cost": float(run.rental_vehicle_cost),
                "toplam_km": toplam_km,
                "toplam_maliyet": toplam_maliyet,
                "arac_sayisi": len(araclar),
            })

        return Response(sonuc)


class RunVehiclesAPIView(APIView):
   
    permission_classes = [permissions.IsAuthenticated, permissions.IsAdminUser]

    def get(self, request, run_id: int):
        run = get_object_or_404(PlanningRun, id=run_id)

        vehicles = (
            VehicleRoute.objects
            .filter(planning_run=run)
            .prefetch_related("stops", "segments")
            .order_by("vehicle_no")
        )

        data = []
        for v in vehicles:
            data.append({
                "vehicle_id": v.id,
                "vehicle_no": v.vehicle_no,
                "is_rented": v.is_rented,
                "capacity_kg": float(v.capacity_kg),
                "used_weight_kg": float(v.used_weight_kg),
                "used_count": int(v.used_count),
                "total_km": float(v.total_km),
                "total_cost": float(v.total_cost),
                "stops": list(v.stops.values("id", "vehicle_route_id", "station_name", "latitude", "longitude", "stop_order")),
                "segments": list(v.segments.values("id", "vehicle_route_id", "from_order", "to_order", "distance_km", "polyline_geojson")),
            })

        return Response({
            "run_id": run.id,
            "planned_date": str(run.planned_date),
            "vehicles": data,
        })


class VehicleDetailAPIView(APIView):
   
    permission_classes = [permissions.IsAuthenticated, permissions.IsAdminUser]

    def get(self, request, vehicle_id: int):
        vr = get_object_or_404(
            VehicleRoute.objects.select_related("planning_run").prefetch_related("stops", "segments"),
            id=vehicle_id,
        )

        run = vr.planning_run

        cargos = (
            CargoRequest.objects
            .filter(
                assigned_vehicle_id=vr.id,
                assigned_run_id=run.id,
                status="PLANNED",
            )
            .select_related("user", "station")
            .order_by("id")
        )

        sahipler = {}
        for c in cargos:
            u = c.user
            if u.id not in sahipler:
                sahipler[u.id] = {
                    "user_id": u.id,
                    "username": u.username,
                    "toplam_agirlik_kg": 0.0,
                    "toplam_adet": 0,
                    "kargolar": [],
                }

            sahipler[u.id]["kargolar"].append({
                "cargo_id": c.id,
                "station_id": c.station_id,
                "station_name": c.station.name if c.station else None,
                "weight_kg": float(c.total_weight_kg),
                "count": int(c.cargo_count),
            })

            sahipler[u.id]["toplam_agirlik_kg"] += float(c.total_weight_kg)
            sahipler[u.id]["toplam_adet"] += int(c.cargo_count)

        return Response({
            "run_id": run.id,
            "planned_date": str(run.planned_date),
            "vehicle_id": vr.id,
            "vehicle_no": vr.vehicle_no,
            "total_km": float(vr.total_km),
            "total_cost": float(vr.total_cost),
            "stops": list(vr.stops.values("id", "vehicle_route_id", "station_name", "latitude", "longitude", "stop_order")),
            "segments": list(vr.segments.values("id", "vehicle_route_id", "from_order", "to_order", "distance_km", "polyline_geojson")),
            "sahipler": list(sahipler.values()),
        })
    







    
