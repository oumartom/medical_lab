from django.urls import path
from . import views

urlpatterns = [
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    path('patients/', views.patient_list, name='patient_list'),
    path('patients/nouveau/', views.patient_create, name='patient_create'),
    path('patients/<int:pk>/', views.patient_detail, name='patient_detail'),
    path('patients/<int:pk>/modifier/', views.patient_update, name='patient_update'),
    
    path('examens/', views.examen_list, name='examen_list'),
    
    path('dossiers/', views.dossier_list, name='dossier_list'),
    path('dossiers/nouveau/<int:patient_id>/', views.dossier_create, name='dossier_create'),
    path('dossiers/<int:pk>/', views.dossier_detail, name='dossier_detail'),
    path('dossiers/<int:pk>/facture/', views.generer_facture, name='generer_facture'),
    path('dossiers/<int:pk>/rapport/', views.generer_rapport, name='generer_rapport'),
    
    path('resultats/<int:dossier_id>/saisie/', views.resultat_create, name='resultat_saisie'),
    path('resultats/<int:resultat_id>/valider/', views.resultat_valider, name='resultat_valider'),
]
