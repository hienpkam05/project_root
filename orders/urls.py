from django.urls import path,include
from rest_framework.routers import DefaultRouter
from .views import DepartmentViewSet, UserProfileViewSer, OrderViewSet

router= DefaultRouter()
router.register("departments",DepartmentViewSet, basename="department")
router.register("profiles",UserProfileViewSer, basename="profile")
router.register("orders",OrderViewSet,basename="order")

urlpatterns = [
    path("",include(router.urls))
]
