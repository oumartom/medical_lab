from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.http import HttpResponse
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
from .models import Patient, Examen, Dossier, Resultat, ResultatSousElement, UserProfile, CategorieExamen, CabinetConfiguration
from .forms import PatientForm, DossierForm, ResultatForm, LoginForm, CabinetConfigurationForm
from .utils import generer_facture_pdf, generer_rapport_pdf, verifier_resultats_complets
from .decorators import role_required

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        
        if user is not None:
            login(request, user)
            messages.success(request, f'Bienvenue {user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect.')
    
    return render(request, 'core/login.html')

@login_required
def logout_view(request):
    logout(request)
    messages.success(request, 'Vous avez été déconnecté avec succès.')
    return redirect('login')

@login_required
def dashboard(request):
    user_role = request.user.profile.role if hasattr(request.user, 'profile') else None
    
    aujourd_hui = timezone.now().date()
    debut_semaine = aujourd_hui - timedelta(days=aujourd_hui.weekday())
    debut_mois = aujourd_hui.replace(day=1)
    
    stats = {
        'patients_total': Patient.objects.count(),
        'patients_jour': Patient.objects.filter(date_creation__date=aujourd_hui).count(),
        'patients_semaine': Patient.objects.filter(date_creation__date__gte=debut_semaine).count(),
        'patients_mois': Patient.objects.filter(date_creation__date__gte=debut_mois).count(),
        'dossiers_total': Dossier.objects.count(),
        'dossiers_jour': Dossier.objects.filter(date_creation__date=aujourd_hui).count(),
        'dossiers_en_cours': Dossier.objects.filter(statut='en_cours').count(),
        'dossiers_termines': Dossier.objects.filter(statut='termine').count(),
        'recettes_jour': Dossier.objects.filter(date_creation__date=aujourd_hui, statut_paiement='paye').aggregate(total=Sum('montant_total'))['total'] or 0,
        'recettes_mois': Dossier.objects.filter(date_creation__date__gte=debut_mois, statut_paiement='paye').aggregate(total=Sum('montant_total'))['total'] or 0,
    }
    
    dossiers_recents = Dossier.objects.select_related('patient').order_by('-date_creation')[:5]
    examens_populaires = Examen.objects.filter(dossiers__isnull=False).annotate(
        nb_utilisations=Count('dossiers')
    ).order_by('-nb_utilisations')[:5]
    
    context = {
        'user_role': user_role,
        'stats': stats,
        'dossiers_recents': dossiers_recents,
        'examens_populaires': examens_populaires,
    }
    
    return render(request, 'core/dashboard.html', context)

@login_required
def patient_list(request):
    query = request.GET.get('q', '')
    if query:
        patients = Patient.objects.filter(
            Q(nom__icontains=query) | Q(prenom__icontains=query) | Q(telephone__icontains=query)
        )
    else:
        patients = Patient.objects.all()
    
    return render(request, 'core/patient_list.html', {'patients': patients, 'query': query})

@login_required
@role_required(['admin', 'caissier'])
def patient_create(request):
    if request.method == 'POST':
        form = PatientForm(request.POST)
        if form.is_valid():
            patient = form.save()
            messages.success(request, f'Patient {patient} créé avec succès.')
            return redirect('patient_list')
    else:
        form = PatientForm()
    
    return render(request, 'core/patient_form.html', {'form': form, 'title': 'Nouveau Patient'})

@login_required
def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    dossiers = patient.dossiers.all().order_by('-date_creation')
    return render(request, 'core/patient_detail.html', {'patient': patient, 'dossiers': dossiers})

@login_required
@role_required(['admin', 'caissier'])
def patient_update(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    if request.method == 'POST':
        form = PatientForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, f'Patient {patient} modifié avec succès.')
            return redirect('patient_detail', pk=patient.pk)
    else:
        form = PatientForm(instance=patient)
    
    return render(request, 'core/patient_form.html', {'form': form, 'title': 'Modifier Patient'})

@login_required
def examen_list(request):
    # Récupérer toutes les catégories avec leurs examens actifs
    categories = CategorieExamen.objects.all().order_by('ordre')
    
    # Pour chaque catégorie, récupérer les examens associés
    categories_with_exams = []
    total_examens = 0
    total_actifs = 0
    total_prix = 0
    
    for categorie in categories:
        examens = Examen.objects.filter(categorie=categorie, actif=True)
        categories_with_exams.append({
            'categorie': categorie,
            'examens': examens
        })
        total_examens += examens.count()
        total_actifs += examens.filter(actif=True).count()
        total_prix += sum(examen.prix for examen in examens if examen.actif)
    
    # Calcul du prix moyen
    prix_moyen = total_prix / total_actifs if total_actifs > 0 else 0
    
    return render(request, 'core/examen_list.html', {
        'categories_with_exams': categories_with_exams,
        'total_examens': total_examens,
        'total_actifs': total_actifs,
        'prix_moyen': prix_moyen
    })

# @login_required
# @role_required(['admin', 'caissier'])
# def dossier_create(request, patient_id):
#     patient = get_object_or_404(Patient, pk=patient_id)
    
#     if request.method == 'POST':
#         form = DossierForm(request.POST)
#         if form.is_valid():
#             try:
#                 dossier = form.save(commit=False)
#                 dossier.patient = patient
#                 dossier.cree_par = request.user
                
#                 # Récupérer les examens sélectionnés
#                 examens = form.cleaned_data['examens']
                
#                 # Sauvegarder d'abord le dossier pour avoir un ID
#                 dossier.save()
                
#                 # Ajouter les examens (ManyToMany nécessite que l'objet soit sauvegardé)
#                 dossier.examens.set(examens)
                
#                 # Calculer et sauvegarder le montant total
#                 montant_total = sum(examen.prix for examen in examens)
#                 dossier.montant_total = montant_total
#                 dossier.save()
                
#                 messages.success(request, f'Dossier {dossier.numero} créé avec succès!')
#                 return redirect('dossier_detail', pk=dossier.pk)
                
#             except Exception as e:
#                 messages.error(request, f'Erreur lors de la création du dossier: {str(e)}')
#         else:
#             messages.error(request, 'Veuillez corriger les erreurs ci-dessous.')
#     else:
#         form = DossierForm()
    
#     return render(request, 'core/dossier_form.html', {
#         'form': form,
#         'patient': patient,
#         'title': f'Nouveau Dossier - {patient}'
#     })
@login_required
@role_required(['admin', 'caissier'])
def dossier_create(request, patient_id):
    patient = get_object_or_404(Patient, pk=patient_id)
    
    if request.method == 'POST':
        form = DossierForm(request.POST)
        if form.is_valid():
            try:
                dossier = form.save(commit=False)
                dossier.patient = patient
                dossier.cree_par = request.user
                
                # Calcul du montant total
                examens = form.cleaned_data['examens']
                montant_total = sum(examen.prix for examen in examens)
                dossier.montant_total = montant_total
                
                # Récupérer le statut de paiement
                dossier.statut_paiement = form.cleaned_data['statut_paiement']
                
                # Sauvegarder d'abord pour générer le numéro
                dossier.save()
                
                # Ensuite ajouter les examens
                dossier.examens.set(examens)
                
                messages.success(request, f'Dossier {dossier.numero} créé avec succès.')
                return redirect('dossier_detail', pk=dossier.pk)
                
            except Exception as e:
                messages.error(request, f'Erreur lors de la création du dossier: {str(e)}')
                # Log l'erreur pour le débogage
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Erreur création dossier: {str(e)}")
                
        else:
            # Afficher les erreurs de validation du formulaire
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{field}: {error}")
    else:
        form = DossierForm()
    
    return render(request, 'core/dossier_form.html', {
        'form': form,
        'patient': patient,
        'title': f'Nouveau Dossier - {patient}'
    })
    
@login_required
@role_required(['admin', 'caissier'])
def dossier_update_paiement(request, pk):
    """Modifier le statut de paiement d'un dossier"""
    dossier = get_object_or_404(Dossier, pk=pk)
    
    if request.method == 'POST':
        nouveau_statut = request.POST.get('statut_paiement')
        if nouveau_statut in dict(Dossier.STATUT_PAIEMENT_CHOICES):
            ancien_statut = dossier.get_statut_paiement_display()
            dossier.statut_paiement = nouveau_statut
            dossier.save()
            
            messages.success(
                request, 
                f'Statut de paiement modifié: {ancien_statut} → {dossier.get_statut_paiement_display()}'
            )
        else:
            messages.error(request, 'Statut de paiement invalide.')
        
        return redirect('dossier_detail', pk=dossier.pk)
    
    return redirect('dossier_detail', pk=dossier.pk)
@login_required
def dossier_detail(request, pk):
    dossier = get_object_or_404(Dossier, pk=pk)
    return render(request, 'core/dossier_detail.html', {'dossier': dossier})

@login_required
def dossier_list(request):
    statut = request.GET.get('statut', '')
    if statut:
        dossiers = Dossier.objects.filter(statut=statut).select_related('patient')
    else:
        dossiers = Dossier.objects.select_related('patient').all()
    
    return render(request, 'core/dossier_list.html', {'dossiers': dossiers})
@login_required
@role_required(['admin', 'laborantin'])
def resultat_saisie(request, dossier_id):
    """Vue pour saisir et valider les résultats avec sous-éléments"""
    dossier = get_object_or_404(Dossier, pk=dossier_id)
    
    # Créer les résultats manquants
    examens_manquants = dossier.examens.exclude(
        id__in=dossier.resultats.values_list('examen_id', flat=True)
    )
    for examen in examens_manquants:
        resultat = Resultat.objects.create(
            dossier=dossier,
            examen=examen,
            saisi_par=request.user
        )
        
        # Créer les sous-éléments manquants pour cet examen
        for sous_element in examen.sous_elements.all():
            ResultatSousElement.objects.create(
                resultat_parent=resultat,
                sous_element=sous_element
            )
    
    resultats = dossier.resultats.all().select_related('examen__categorie').prefetch_related('sous_resultats__sous_element')
    
    # Récupérer les catégories - CORRECTION
    categories = CategorieExamen.objects.filter(
        examens__resultat__dossier=dossier
    ).distinct().order_by('ordre')
    
    if request.method == 'POST':
        # Sauvegarde des valeurs des sous-éléments
        for resultat in resultats:
            for sous_resultat in resultat.sous_resultats.all():
                valeur_key = f'sous_valeur_{sous_resultat.id}'
                if valeur_key in request.POST:
                    sous_resultat.valeur = request.POST[valeur_key]
                    
                    # Vérifier si la valeur est dans les normes
                    try:
                        if sous_resultat.valeur and sous_resultat.sous_element.valeur_min is not None and sous_resultat.sous_element.valeur_max is not None:
                            valeur_clean = str(sous_resultat.valeur).replace(',', '.').replace(' ', '')
                            valeur_num = float(valeur_clean)
                            valeur_min = float(sous_resultat.sous_element.valeur_min)
                            valeur_max = float(sous_resultat.sous_element.valeur_max)
                            
                            sous_resultat.normal = valeur_min <= valeur_num <= valeur_max
                    except (ValueError, TypeError, AttributeError):
                        sous_resultat.normal = True
                    
                    sous_resultat.save()
            
            # Sauvegarde du commentaire principal
            commentaire_key = f'commentaire_{resultat.id}'
            if commentaire_key in request.POST:
                resultat.commentaire = request.POST[commentaire_key]
            
            # Validation individuelle
            valider_key = f'valider_{resultat.id}'
            if valider_key in request.POST and not resultat.valide:
                resultat.valide = True
                resultat.valide_par = request.user
                resultat.date_validation = timezone.now()
                messages.success(request, f"Résultat {resultat.examen.nom} validé.")
            
            resultat.save()
        
        # Validation de tous les résultats - CORRECTION : vérifier si le bouton existe
        if 'valider_tout' in request.POST:
            for resultat in resultats.filter(valide=False):
                resultat.valide = True
                resultat.valide_par = request.user
                resultat.date_validation = timezone.now()
                resultat.save()
            messages.success(request, "Tous les résultats ont été validés.")
            
            # Mettre à jour le statut du dossier
            dossier.statut = 'termine'
            dossier.save()
            
            # Rediriger après validation totale
            return redirect('resultat_saisie', dossier_id=dossier_id)
        
        messages.success(request, "Résultats sauvegardés avec succès.")
        return redirect('resultat_saisie', dossier_id=dossier_id)
    
    context = {
        'dossier': dossier,
        'resultats': resultats,
        'categories': categories,
        'peut_valider': request.user.profile.role in ['admin', 'laborantin'] if hasattr(request.user, 'profile') else False,
    }
    
    return render(request, 'core/resultat_saisie.html', context)

def verifier_resultats_complets(dossier):
    """Vérifie si tous les résultats sont validés et complets"""
    if not dossier.resultats.exists():
        return False
    
    # Vérifier que tous les examens ont un résultat
    if dossier.resultats.count() != dossier.examens.count():
        return False
    
    # Vérifier que tous les résultats sont validés
    if not all(resultat.valide for resultat in dossier.resultats.all()):
        return False
    
    # Vérifier que tous les sous-éléments sont remplis (si applicable)
    for resultat in dossier.resultats.all():
        if resultat.sous_resultats.exists():
            for sous_resultat in resultat.sous_resultats.all():
                if not sous_resultat.valeur:
                    return False
    
    return True
# @login_required
# @role_required(['admin', 'laborantin'])
# def resultat_saisie(request, dossier_id):
#     """Vue pour saisir et valider les résultats"""
#     dossier = get_object_or_404(Dossier, pk=dossier_id)
    
#     # Créer les résultats manquants
#     examens_manquants = dossier.examens.exclude(
#         id__in=dossier.resultats.values_list('examen_id', flat=True)
#     )
#     for examen in examens_manquants:
#         Resultat.objects.create(
#             dossier=dossier,
#             examen=examen,
#             saisi_par=request.user
#         )
    
#     resultats = dossier.resultats.all().select_related('examen__categorie')
    
#     # CORRECTION : Récupérer les catégories via les examens du dossier
#     # Méthode 1 : Via les examens du dossier
#     categories_ids = dossier.examens.values_list('categorie_id', flat=True).distinct()
#     categories = CategorieExamen.objects.filter(id__in=categories_ids).order_by('ordre')
    
#     # OU Méthode 2 : Via les résultats existants
#     # categories = CategorieExamen.objects.filter(
#     #     id__in=resultats.values_list('examen__categorie_id', flat=True)
#     # ).distinct().order_by('ordre')
    
#     if request.method == 'POST':
#         # Sauvegarde des valeurs et commentaires
#         for resultat in resultats:
#             valeur_key = f'valeur_{resultat.id}'
#             commentaire_key = f'commentaire_{resultat.id}'
#             valider_key = f'valider_{resultat.id}'
            
#             if valeur_key in request.POST:
#                 resultat.valeur = request.POST[valeur_key]
            
#             if commentaire_key in request.POST:
#                 resultat.commentaire = request.POST[commentaire_key]
            
#             # Validation individuelle
#             if valider_key in request.POST and not resultat.valide:
#                 resultat.valide = True
#                 resultat.valide_par = request.user
#                 resultat.date_validation = timezone.now()
#                 messages.success(request, f"Résultat {resultat.examen.nom} validé.")
            
#             resultat.save()
        
#         # Validation de tous les résultats
#         if 'valider_tout' in request.POST:
#             for resultat in resultats.filter(valide=False):
#                 resultat.valide = True
#                 resultat.valide_par = request.user
#                 resultat.date_validation = timezone.now()
#                 resultat.save()
#             messages.success(request, "Tous les résultats ont été validés.")
            
#             # Mettre à jour le statut du dossier
#             dossier.statut = 'termine'
#             dossier.save()
        
#         messages.success(request, "Résultats sauvegardés avec succès.")
#         return redirect('resultat_saisie', dossier_id=dossier_id)
    
#     context = {
#         'dossier': dossier,
#         'resultats': resultats,
#         'categories': categories,
#         'peut_valider': request.user.profile.role in ['admin', 'laborantin'] if hasattr(request.user, 'profile') else False,
#     }
    
#     return render(request, 'core/resultat_saisie.html', context)

@login_required
@role_required(['admin', 'laborantin'])
def generer_rapport_pdf_view(request, pk):
    """Vue pour générer et télécharger le rapport PDF"""
    from .models import Dossier
    dossier = get_object_or_404(Dossier, pk=pk)
    
    # Vérifier que tous les résultats sont validés
    if not verifier_resultats_complets(dossier):
        messages.warning(request, "Impossible de générer le rapport : certains résultats ne sont pas encore validés ou manquants.")
        return redirect('dossier_detail', pk=pk)
    
    try:
        pdf = generer_rapport_pdf(dossier)
        response = HttpResponse(pdf, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="rapport_{dossier.numero}.pdf"'
        return response
    except Exception as e:
        messages.error(request, f"Erreur lors de la génération du PDF: {str(e)}")
        return redirect('dossier_detail', pk=pk)

from django.shortcuts import get_object_or_404
from django.http import HttpResponseRedirect

def rediriger_vers_rapport(request, pk):
    """Redirige vers la génération du rapport PDF"""
    dossier = get_object_or_404(Dossier, pk=pk)
    return HttpResponseRedirect(f'/dossiers/{pk}/generer-rapport/')

def rediriger_vers_facture(request, pk):
    """Redirige vers la génération de la facture PDF"""
    dossier = get_object_or_404(Dossier, pk=pk)
    return HttpResponseRedirect(f'/dossiers/{pk}/generer-facture/')
# @login_required
# @role_required(['admin', 'laborantin'])
# def resultat_saisie(request, dossier_id):
#     """Vue pour saisir et valider les résultats"""
#     dossier = get_object_or_404(Dossier, pk=dossier_id)
    
#     # Créer les résultats manquants
#     examens_manquants = dossier.examens.exclude(
#         id__in=dossier.resultats.values_list('examen_id', flat=True)
#     )
#     for examen in examens_manquants:
#         Resultat.objects.create(
#             dossier=dossier,
#             examen=examen,
#             saisi_par=request.user
#         )
    
#     resultats = dossier.resultats.all().select_related('examen__categorie')
#     categories = CategorieExamen.objects.filter(
#         examen__dossiers=dossier
#     ).distinct().order_by('ordre')
    
#     if request.method == 'POST':
#         # Sauvegarde des valeurs et commentaires
#         for resultat in resultats:
#             valeur_key = f'valeur_{resultat.id}'
#             commentaire_key = f'commentaire_{resultat.id}'
#             valider_key = f'valider_{resultat.id}'
            
#             if valeur_key in request.POST:
#                 resultat.valeur = request.POST[valeur_key]
            
#             if commentaire_key in request.POST:
#                 resultat.commentaire = request.POST[commentaire_key]
            
#             # Validation individuelle
#             if valider_key in request.POST and not resultat.valide:
#                 resultat.valide = True
#                 resultat.valide_par = request.user
#                 resultat.date_validation = timezone.now()
#                 messages.success(request, f"Résultat {resultat.examen.nom} validé.")
            
#             resultat.save()
        
#         # Validation de tous les résultats
#         if 'valider_tout' in request.POST:
#             for resultat in resultats.filter(valide=False):
#                 resultat.valide = True
#                 resultat.valide_par = request.user
#                 resultat.date_validation = timezone.now()
#                 resultat.save()
#             messages.success(request, "Tous les résultats ont été validés.")
            
#             # Mettre à jour le statut du dossier
#             dossier.statut = 'termine'
#             dossier.save()
        
#         messages.success(request, "Résultats sauvegardés avec succès.")
#         return redirect('resultat_saisie', dossier_id=dossier_id)
    
#     context = {
#         'dossier': dossier,
#         'resultats': resultats,
#         'categories': categories,
#         'peut_valider': request.user.profile.role in ['admin', 'laborantin'] if hasattr(request.user, 'profile') else False,
#     }
    
#     return render(request, 'core/resultat_saisie.html', context)

# @login_required
# @role_required(['admin', 'laborantin'])
# def resultat_valider(request, resultat_id):
#     resultat = get_object_or_404(Resultat, pk=resultat_id)
    
#     if not resultat.valide:
#         resultat.valide = True
#         resultat.valide_par = request.user
#         resultat.date_validation = timezone.now()
#         resultat.save()
        
#         dossier = resultat.dossier
#         tous_valides = all(r.valide for r in dossier.resultats.all())
#         if tous_valides and dossier.resultats.count() == dossier.examens.count():
#             dossier.statut = 'termine'
#             dossier.save()
        
#         messages.success(request, 'Résultat validé avec succès.')
    
#     return redirect('resultat_saisie', dossier_id=resultat.dossier.pk)

@login_required
@role_required(['admin'])
def configuration_edit(request):
    config, created = CabinetConfiguration.objects.get_or_create(actif=True)
    
    if request.method == 'POST':
        form = CabinetConfigurationForm(request.POST, request.FILES, instance=config)
        if form.is_valid():
            form.save()
            messages.success(request, "Configuration mise à jour avec succès!")
            return redirect('configuration_edit')
    else:
        form = CabinetConfigurationForm(instance=config)
    
    return render(request, 'core/configuration/edit.html', {'form': form})

from django.http import HttpResponse
from django.utils.text import slugify

@login_required
@role_required(['admin', 'caissier'])
def generer_facture_pdf_view(request, pk):
    """Vue pour générer et télécharger la facture PDF"""
    from .models import Dossier
    dossier = get_object_or_404(Dossier, pk=pk)
    
    try:
        pdf = generer_facture_pdf(dossier)
        if pdf:
            # Nom du fichier avec le format demandé
            nom_fichier = f"facture_{dossier.numero}_{slugify(dossier.patient.prenom)}_{slugify(dossier.patient.nom)}.pdf"
            
            response = HttpResponse(pdf, content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="{nom_fichier}"'
            return response
        else:
            messages.error(request, "Erreur lors de la génération du PDF")
            return redirect('dossier_detail', pk=pk)
            
    except Exception as e:
        messages.error(request, f"Erreur lors de la génération de la facture: {str(e)}")
        return redirect('dossier_detail', pk=pk)

@login_required
@role_required(['admin', 'laborantin'])
def generer_rapport_pdf_view(request, pk):
    """Vue pour générer et télécharger le rapport PDF"""
    from .models import Dossier
    dossier = get_object_or_404(Dossier, pk=pk)
    
    # Vérifier que tous les résultats sont validés
    resultats_non_valides = dossier.resultats.filter(valide=False)
    if resultats_non_valides.exists():
        messages.warning(request, "Certains résultats ne sont pas encore validés.")
        return redirect('dossier_detail', pk=pk)
    
    try:
        pdf = generer_rapport_pdf(dossier)
        if pdf:
            # Nom du fichier avec le format demandé
            nom_fichier = f"rapport_{dossier.numero}_{slugify(dossier.patient.prenom)}_{slugify(dossier.patient.nom)}.pdf"
            
            response = HttpResponse(pdf, content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="{nom_fichier}"'
            return response
        else:
            messages.error(request, "Erreur lors de la génération du PDF")
            return redirect('dossier_detail', pk=pk)
            
    except Exception as e:
        messages.error(request, f"Erreur lors de la génération du rapport: {str(e)}")
        return redirect('dossier_detail', pk=pk)
# @login_required
# @role_required(['admin', 'caissier'])
# def generer_facture_pdf_view(request, pk):
#     """Vue pour générer et télécharger la facture PDF"""
#     dossier = get_object_or_404(Dossier, pk=pk)
    
#     try:
#         pdf = generer_facture_pdf(dossier)
#         response = HttpResponse(pdf, content_type='application/pdf')
#         response['Content-Disposition'] = f'attachment; filename="facture_{dossier.numero}.pdf"'
#         return response
#     except Exception as e:
#         messages.error(request, f"Erreur lors de la génération de la facture: {str(e)}")
#         return redirect('dossier_detail', pk=pk)

# @login_required
# @role_required(['admin', 'laborantin'])
# def generer_rapport_pdf_view(request, pk):
#     """Vue pour générer et télécharger le rapport PDF"""
#     dossier = get_object_or_404(Dossier, pk=pk)
    
#     # Vérifier que tous les résultats sont validés
#     resultats_non_valides = dossier.resultats.filter(valide=False)
#     if resultats_non_valides.exists():
#         messages.warning(request, "Certains résultats ne sont pas encore validés.")
#         return redirect('dossier_detail', pk=pk)
    
#     try:
#         pdf = generer_rapport_pdf(dossier)
#         response = HttpResponse(pdf, content_type='application/pdf')
#         response['Content-Disposition'] = f'attachment; filename="rapport_{dossier.numero}.pdf"'
#         return response
#     except Exception as e:
#         messages.error(request, f"Erreur lors de la génération du PDF: {str(e)}")
#         return redirect('dossier_detail', pk=pk)