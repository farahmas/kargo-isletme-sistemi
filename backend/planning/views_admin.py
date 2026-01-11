from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser
from rest_framework.response import Response
from django.db.models import Sum
from cargo.models import CargoRequest
from planning.models import PlanningRun, VehicleRoute

@api_view(["GET"])
@permission_classes([IsAdminUser])
def admin_summary(request):
    
    runs = PlanningRun.objects.all()
    active_run = runs.filter(is_active=True).first()
    vehicles = VehicleRoute.objects.all()

   
    total_km = sum(float(v.total_km) for v in vehicles)
    total_cost = sum(float(v.total_cost) for v in vehicles)

    
    total_cargo_count = CargoRequest.objects.count()
    
    total_cargo_weight = CargoRequest.objects.aggregate(s=Sum("total_weight_kg"))["s"] or 0

    return Response({
        "total_runs": runs.count(),
        "has_active_run": bool(active_run),
        "active_run_date": str(active_run.planned_date) if active_run else None,
        "active_run_objective": active_run.objective if active_run else None,
        "total_vehicles": vehicles.count(),
        "total_km": round(total_km, 2),
        "total_cost": round(total_cost, 2),
        
        
        "total_cargo_count": total_cargo_count,
        "total_cargo_weight": float(total_cargo_weight),
    })