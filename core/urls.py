from django.urls import path
from . import views

urlpatterns = [
    # Authentification
    path('', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Patients
    path('patients/', views.patient_list, name='patient_list'),
    path('patients/nouveau/', views.patient_create, name='patient_create'),
    path('patients/<int:pk>/', views.patient_detail, name='patient_detail'),
    path('patients/<int:pk>/modifier/', views.patient_update, name='patient_update'),
    
    # Examens
    path('examens/', views.examen_list, name='examen_list'),
    
    # Dossiers
    path('dossiers/', views.dossier_list, name='dossier_list'),
    path('dossiers/nouveau/<int:patient_id>/', views.dossier_create, name='dossier_create'),
    path('dossiers/<int:pk>/', views.dossier_detail, name='dossier_detail'),
    path('dossiers/<int:pk>/generer-facture/', views.generer_facture_pdf_view, name='generer_facture'),
    path('dossiers/<int:pk>/generer-rapport/', views.generer_rapport_pdf_view, name='generer_rapport'),
    
    # Résultats
    path('resultats/<int:dossier_id>/saisie/', views.resultat_saisie, name='resultat_saisie'),
    # path('resultats/<int:resultat_id>/valider/', views.resultat_valider, name='resultat_valider'),
    path('dossiers/<int:pk>/paiement/', views.dossier_update_paiement, name='dossier_update_paiement'),
    # Configuration
    path('configuration/', views.configuration_edit, name='configuration_edit'),
    # URLs pour les QR codes
    path('dossiers/<int:pk>/qr-rapport/', views.rediriger_vers_rapport, name='qr_rapport'),
    path('dossiers/<int:pk>/qr-facture/', views.rediriger_vers_facture, name='qr_facture'),
    path('ajax/get-examens-by-categorie/', views.get_examens_by_categorie, name='get_examens_by_categorie'),
    
    # Ou si vous utilisez cette structure :
    path('get-examens-by-categorie/', views.get_examens_by_categorie, name='get_examens_by_categorie'),
]