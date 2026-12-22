from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path
from rest_framework.routers import DefaultRouter

from samples import views
from samples.api import SampleViewSet, SequencingRunViewSet

router = DefaultRouter()
router.register("samples", SampleViewSet, basename="api-sample")
router.register("runs", SequencingRunViewSet, basename="api-run")

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("samples/new/", views.sample_create, name="sample-create"),
    path("samples/export/", views.sample_export, name="sample-export"),
    path("samples/<int:pk>/", views.sample_detail, name="sample-detail"),
    path("samples/<int:pk>/move/", views.sample_move, name="sample-move"),
    path("runs/", views.run_list, name="run-list"),
    path("runs/new/", views.run_create, name="run-create"),
    path("runs/<int:pk>/", views.run_detail, name="run-detail"),
    path("login/", auth_views.LoginView.as_view(), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("api/", include(router.urls)),
    path("admin/", admin.site.urls),
]
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
