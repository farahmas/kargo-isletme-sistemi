from django.db import models
from django.conf import settings


class PlanningRun(models.Model):
    

    class Mode(models.TextChoices):
        SINIRSIZ = "UNLIMITED", "Sınırsız"
        SABIT = "FIXED", "Sabit"

    class Objective(models.TextChoices):
        MIN_MALIYET = "MIN_COST", "Min Maliyet"
        MIN_MALIYET_MAX_ADET = "MIN_COST_MAX_COUNT", "Min Maliyet + Max Adet"
        MIN_MALIYET_MAX_AGIRLIK = "MIN_COST_MAX_WEIGHT", "Min Maliyet + Max Ağırlık"

    planned_date = models.DateField(verbose_name="Planlama Tarihi")
    mode = models.CharField(max_length=20, choices=Mode.choices, verbose_name="Mod")
    objective = models.CharField(max_length=30, choices=Objective.choices, verbose_name="Amaç")

    
    km_cost = models.DecimalField(max_digits=10, decimal_places=2, default=1, verbose_name="Km Başına Maliyet")
    rental_vehicle_capacity_kg = models.DecimalField(
        max_digits=10, decimal_places=2, default=500, verbose_name="Kiralık Araç Kapasitesi (kg)"
    )
    rental_vehicle_cost = models.DecimalField(
        max_digits=10, decimal_places=2, default=200, verbose_name="Kiralık Araç Maliyeti"
    )

    
    base_vehicle_capacities = models.JSONField(default=list, verbose_name="Sabit Araç Kapasiteleri")

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Oluşturan"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Oluşturulma Zamanı")

  
    is_active = models.BooleanField(default=True, verbose_name="Aktif mi?")

    def __str__(self):
        return f"Sefer#{self.id} - {self.planned_date} - {self.mode} - {self.objective}"


class VehicleRoute(models.Model):
    

    planning_run = models.ForeignKey(
        PlanningRun, on_delete=models.CASCADE, related_name="vehicle_routes", verbose_name="Sefer"
    )
    vehicle_no = models.PositiveIntegerField(verbose_name="Araç No")
    capacity_kg = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Kapasite (kg)")
    is_rented = models.BooleanField(default=False, verbose_name="Kiralık mı?")

    used_weight_kg = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Kullanılan Ağırlık (kg)")
    used_count = models.PositiveIntegerField(default=0, verbose_name="Kullanılan Adet")

    
    total_km = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Toplam Km")
    total_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="Toplam Maliyet")

    def __str__(self):
        return f"AraçRota#{self.id} - Araç {self.vehicle_no} (Sefer {self.planning_run_id})"


class RouteStop(models.Model):
  

    vehicle_route = models.ForeignKey(
        VehicleRoute, on_delete=models.CASCADE, related_name="stops", verbose_name="Araç Rotası"
    )
    station_name = models.CharField(max_length=100, verbose_name="İstasyon Adı")
    latitude = models.DecimalField(max_digits=9, decimal_places=6, verbose_name="Enlem")
    longitude = models.DecimalField(max_digits=9, decimal_places=6, verbose_name="Boylam")
    stop_order = models.PositiveIntegerField(verbose_name="Sıra")

    class Meta:
        ordering = ["stop_order"]

    def __str__(self):
        return f"Stop#{self.id} - {self.station_name} ({self.stop_order})"


class RouteSegment(models.Model):
    vehicle_route = models.ForeignKey(
        VehicleRoute, on_delete=models.CASCADE, related_name="segments", verbose_name="Araç Rotası"
    )
    from_order = models.PositiveIntegerField(verbose_name="Başlangıç Sırası")
    to_order = models.PositiveIntegerField(verbose_name="Bitiş Sırası")

    distance_km = models.DecimalField(max_digits=10, decimal_places=3, default=0, verbose_name="Mesafe (km)")
    polyline_geojson = models.JSONField(default=dict, verbose_name="Polyline GeoJSON")

    class Meta:
        ordering = ["from_order"]

    def __str__(self):
        return f"Segment#{self.id} ({self.from_order}->{self.to_order})"


