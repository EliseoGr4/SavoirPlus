from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("formations/", views.public_catalog, name="public"),
    path("explorer/", views.browse, name="browse"),
    path("domaines/", views.browse),  # ancienne adresse
    path("recherche/", views.search, name="search"),
    path("matieres/<int:pk>/", views.subject_courses, name="subject"),
    path("cours/<int:pk>/", views.course_detail, name="course"),
    path("cours/<int:pk>/fichier/<str:kind>/", views.course_file, name="course_file"),
    path("cours/<int:pk>/lecture/", views.record_reading, name="reading"),
    path("cours/<int:pk>/avis/", views.review, name="review"),
]
