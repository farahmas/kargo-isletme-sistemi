from django.conf import settings
from django.db import models
from django.utils.timezone import localdate
from stations.models import Station


class CargoRequest(models.Model):

    class Status(models.TextChoices):
        BEKLEMEDE = "PENDING", "Beklemede"
        PLANLANDI = "PLANNED", "Planlandı"
        REDDEDILDI = "REJECTED", "Reddedildi"

    
    SOURCE_CHOICES = (
        ("USER", "User"),
        ("SCENARIO", "Scenario"),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)

    station = models.ForeignKey(Station, on_delete=models.PROTECT)

    cargo_count = models.PositiveIntegerField(default=1)
    total_weight_kg = models.DecimalField(max_digits=10, decimal_places=2)

    requested_date = models.DateField(default=localdate)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.BEKLEMEDE,
    )

    source = models.CharField(
        max_length=20, 
        choices=SOURCE_CHOICES, 
        default="USER", 
        db_index=True
    )

    assigned_vehicle_id = models.IntegerField(null=True, blank=True)
    assigned_run_id = models.IntegerField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Kargo#{self.id} - {self.station} - {self.requested_date} ({self.source})"