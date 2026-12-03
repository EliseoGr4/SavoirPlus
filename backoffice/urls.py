from django.urls import path

from . import views

app_name = "backoffice"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("journal/", views.activity_log, name="activity"),
    path("recherche/", views.search, name="search"),
    path("catalogue/", views.catalog, name="catalog"),
    path("catalogue/<str:kind>/ajouter/", views.taxonomy_edit, name="taxonomy_add"),
    path("catalogue/<str:kind>/<int:pk>/modifier/", views.taxonomy_edit, name="taxonomy_edit"),
    path("catalogue/<str:kind>/<int:pk>/supprimer/", views.taxonomy_delete, name="taxonomy_delete"),
    path("cours/", views.courses, name="courses"),
    path("cours/ajouter/", views.course_edit, name="course_add"),
    path("cours/<int:pk>/modifier/", views.course_edit, name="course_edit"),
    path("cours/<int:pk>/supprimer/", views.course_delete, name="course_delete"),
    path("cours/<int:pk>/restaurer/", views.course_restore, name="course_restore"),
    path("quiz/", views.quizzes, name="quizzes"),
    path("quiz/ajouter/", views.quiz_edit, name="quiz_add"),
    path("quiz/<int:pk>/", views.quiz_detail, name="quiz"),
    path("quiz/<int:pk>/modifier/", views.quiz_edit, name="quiz_edit"),
    path("quiz/<int:pk>/supprimer/", views.quiz_delete, name="quiz_delete"),
    path("quiz/<int:quiz_pk>/questions/ajouter/", views.question_edit, name="question_add"),
    path("questions/<int:pk>/modifier/", views.question_edit, name="question_edit"),
    path("questions/<int:pk>/supprimer/", views.question_delete, name="question_delete"),
    path("imports/", views.imports, name="imports"),
    path("imports/modele.xlsx", views.import_template, name="import_template"),
    path("imports/<int:pk>/rapport.csv", views.import_report, name="import_report"),
    path("utilisateurs/", views.users, name="users"),
    path("utilisateurs/inviter/", views.user_invite, name="user_invite"),
    path("utilisateurs/<int:pk>/modifier/", views.user_edit, name="user_edit"),
    path("utilisateurs/<int:pk>/basculer/", views.user_toggle, name="user_toggle"),
    path("utilisateurs/<int:pk>/reinviter/", views.user_reinvite, name="user_reinvite"),
    path("statistiques/", views.statistics, name="stats"),
    path("exports/<str:kind>.<str:fmt>", views.export, name="export"),
]
