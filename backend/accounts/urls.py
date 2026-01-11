from django.urls import path
from .views import RegisterAPIView, MeAPIView
from .views import register

urlpatterns = [
    path("register/", register),
]



urlpatterns = [
    path("register/", RegisterAPIView.as_view(), name="register"),
    path("me/", MeAPIView.as_view(), name="me"),
]
