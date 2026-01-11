from django.contrib import admin
from .models import PlanningRun, VehicleRoute, RouteStop, RouteSegment

admin.site.register(PlanningRun)
admin.site.register(VehicleRoute)
admin.site.register(RouteStop)
admin.site.register(RouteSegment)
