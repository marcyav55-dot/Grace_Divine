from rest_framework.routers import DefaultRouter

from .views import CategoryViewSet, ProductViewSet

app_name = "services"

router = DefaultRouter()
router.register(r"categories", CategoryViewSet, basename="category")
router.register(r"list", ProductViewSet, basename="product")

urlpatterns = router.urls
