from rest_framework import serializers
from .models import CargoRequest


class CargoRequestSerializer(serializers.ModelSerializer):
    
    station_name = serializers.CharField(
        source="station.name",
        read_only=True
    )

    class Meta:
        model = CargoRequest
        fields = [
            "id",
            "station",
            "station_name",         
            "cargo_count",
            "total_weight_kg",
            "requested_date",
            "status",
            "assigned_vehicle_id",
            "assigned_run_id",
            "created_at",
        ]

        read_only_fields = [
           
            "status",
            "assigned_vehicle_id",
            "assigned_run_id",
            "created_at",
        ]