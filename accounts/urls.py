from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("connexion/", views.SavoirLoginView.as_view(), name="login"),
    path("gestion/connexion/", views.AdminLoginView.as_view(), name="admin_login"),
    path("inscription/", views.register, name="register"),
    path("deconnexion/", LogoutView.as_view(), name="logout"),
    path("mot-de-passe/oublie/", views.PasswordResetView.as_view(), name="password_reset"),
    path("mot-de-passe/envoye/", views.PasswordResetDoneView.as_view(), name="password_reset_done"),
    path("mot-de-passe/nouveau/<uidb64>/<token>/", views.PasswordResetConfirmView.as_view(), name="password_reset_confirm"),
    path("mot-de-passe/modifie/", views.PasswordResetCompleteView.as_view(), name="password_reset_complete"),
    path("activation/<uidb64>/<token>/", views.activate, name="activate"),
    path("profil/", views.profile, name="profile"),
]
