from rest_framework import viewsets, permissions
from .models import Station
from .serializers import StationSerializer


class StationViewSet(viewsets.ModelViewSet):
    
    queryset = Station.objects.all().order_by("name")
    serializer_class = StationSerializer

    def get_permissions(self):
        
        if getattr(self, "action", None) in ["list", "retrieve"]:
            permission_classes = [permissions.IsAuthenticated]
        else:
            permission_classes = [permissions.IsAuthenticated, permissions.IsAdminUser]

        return [perm() for perm in permission_classes]
    



    
    
