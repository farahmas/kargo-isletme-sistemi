from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from stations.views import StationViewSet
from cargo.views import CargoRequestViewSet

from planning.views import RunPlanningAPIView

from planning.user_views import MyRouteAPIView, UserLoadScenarioAPIView
from planning.admin_views import PlanningRunsAPIView, RunVehiclesAPIView, VehicleDetailAPIView
from planning.views_admin import admin_summary

from planning.views_scenario import LoadScenarioAPIView 

router = DefaultRouter()
router.register(r"stations", StationViewSet, basename="stations")
router.register(r"cargo-requests", CargoRequestViewSet, basename="cargo-requests")

urlpatterns = [
    path("admin/", admin.site.urls),

    path("api/", include(router.urls)),
    path("api/auth/", include("accounts.urls")),

    path("api/auth/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    path("api/planning/my-route/", MyRouteAPIView.as_view(), name="my_route"),
    path("api/planning/run/", RunPlanningAPIView.as_view(), name="run_planning"),

    path("api/planning/runs/", PlanningRunsAPIView.as_view(), name="planning_runs"),
    path("api/planning/runs/<int:run_id>/vehicles/", RunVehiclesAPIView.as_view(), name="run_vehicles"),
    path("api/planning/vehicles/<int:vehicle_id>/detail/", VehicleDetailAPIView.as_view(), name="vehicle_detail"),
    path(
        "api/planning/admin/summary/",
        admin_summary,
        name="planning_admin_summary",
    ),

   
    path(
        "api/planning/load-scenario/", 
        LoadScenarioAPIView.as_view(), 
        name="load_scenario"
    ),

   
    path(
        "api/cargo-requests/load-scenario/", 
        UserLoadScenarioAPIView.as_view(), 
        name="user_load_scenario"
    ),
]