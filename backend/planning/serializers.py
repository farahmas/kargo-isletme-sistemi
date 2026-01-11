from rest_framework import serializers
from .models import PlanningRun, VehicleRoute, RouteStop, RouteSegment


class RotaStopSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = RouteStop
        fields = ["id", "stop_order", "station_name", "latitude", "longitude"]


class RotaSegmentSerializer(serializers.ModelSerializer):
   
    class Meta:
        model = RouteSegment
        fields = ["id", "from_order", "to_order", "polyline_geojson"]


class AracRotaSerializer(serializers.ModelSerializer):
   
    stops = RotaStopSerializer(many=True, read_only=True)
    segments = RotaSegmentSerializer(many=True, read_only=True)

    
    total_distance_km = serializers.SerializerMethodField()

    class Meta:
        model = VehicleRoute
        fields = [
            "id",
            "vehicle_no",
            "capacity_kg",
            "is_rented",
            "used_weight_kg",
            "used_count",
            "total_km",
            "total_distance_km",   
            "total_cost",
            "stops",
            "segments",
        ]

    def get_total_distance_km(self, obj):
      
        return float(obj.total_km)


class SeferSerializer(serializers.ModelSerializer):
    
    vehicle_routes = AracRotaSerializer(many=True, read_only=True)

    total_distance_km = serializers.SerializerMethodField()
    total_cost = serializers.SerializerMethodField()

    class Meta:
        model = PlanningRun
        fields = [
            "id",
            "planned_date",
            "mode",
            "objective",
            "is_active",
            "km_cost",
            "rental_vehicle_capacity_kg",
            "rental_vehicle_cost",
            "base_vehicle_capacities",
            "created_at",
            "total_distance_km",  
            "total_cost",         
            "vehicle_routes",
        ]

    def get_total_distance_km(self, run: PlanningRun):
        vehicles = run.vehicle_routes.all()
        return float(sum(v.total_km for v in vehicles))

    def get_total_cost(self, run: PlanningRun):
        vehicles = run.vehicle_routes.all()
        return float(sum(v.total_cost for v in vehicles))


class SeferOlusturSerializer(serializers.Serializer):
   
    planned_date = serializers.DateField()
    mode = serializers.ChoiceField(choices=PlanningRun.Mode.choices)
    objective = serializers.ChoiceField(choices=PlanningRun.Objective.choices)

    
    km_cost = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    rental_vehicle_capacity_kg = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    rental_vehicle_cost = serializers.DecimalField(max_digits=10, decimal_places=2, required=False)
    base_vehicle_capacities = serializers.ListField(child=serializers.IntegerField(), required=False)



