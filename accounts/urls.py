from django.urls import path
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from .views import RegisterView, MeView, LogoutView

urlpatterns = [
    path("token/",         TokenObtainPairView.as_view(), name="token_obtain"),
    path("token/refresh/", TokenRefreshView.as_view(),   name="token_refresh"),
    path("register/",      RegisterView.as_view(),        name="register"),
    path("me/",            MeView.as_view(),              name="me"),
    path("logout/",        LogoutView.as_view(),          name="logout"),
]
