from django.urls import path

from . import views

app_name = "activity"

urlpatterns = [
    path("", views.notification_list, name="list"),
    path("<int:pk>/", views.open_notification, name="open"),
    path("tout-lire/", views.read_all, name="read_all"),
]
