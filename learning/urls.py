from django.urls import path

from . import views

app_name = "learning"

urlpatterns = [
    path("tableau-de-bord/", views.dashboard, name="dashboard"),
    path("mes-cours/", views.my_courses, name="my_courses"),
    path("quiz/<int:pk>/commencer/", views.start_quiz, name="start"),
    path("tentative/<int:pk>/", views.take, name="take"),
    path("tentative/<int:pk>/resultat/", views.result, name="result"),
    path("tentative/<int:pk>/mes-erreurs/", views.retry_mistakes, name="retry_mistakes"),
    path("progression/", views.progress, name="progress"),
    path("certifications/", views.certifications, name="certifications"),
    path("certifications/<int:pk>/telecharger/", views.certificate_download, name="certificate"),
    path("verifier/<str:code>/", views.verify, name="verify"),
]
