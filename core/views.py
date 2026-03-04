from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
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

# @login_required
# @role_required(['admin', 'caissier'])
# def dossier_create(request, patient_id):
#     patient = get_object_or_404(Patient, pk=patient_id)
    
#     if request.method == 'POST':
#         form = DossierForm(request.POST)
#         if form.is_valid():
#             dossier = form.save(commit=False)
#             dossier.patient = patient
#             dossier.cree_par = request.user
            
#             # Calcul du montant total basé sur les examens sélectionnés
#             examens = form.cleaned_data['examens']
#             montant_total = sum(examen.prix for examen in examens)
#             dossier.montant_total = montant_total
            
#             dossier.save()
            
#             # Sauvegarder les relations ManyToMany
#             dossier.examens.set(examens)
            
#             # CORRECTION : Utiliser le bon nom de champ (categories au lieu de categories_selectionnees)
#             categorie = form.cleaned_data['categorie']
#             if categorie:
#                 dossier.categories.add(categorie)  # CORRIGÉ ICI
            
#             messages.success(request, f'Dossier {dossier.numero} créé avec succès.')
#             return redirect('dossier_detail', pk=dossier.pk)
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
        print("=" * 60)
        print("DEBUG - CRÉATION DE DOSSIER")
        print("=" * 60)
        print(f"POST data: {request.POST}")
        
        form = DossierForm(request.POST)
        
        # Récupérer manuellement les examens sélectionnés
        examens_ids = request.POST.getlist('examens')
        print(f"Examens IDs reçus: {examens_ids}")
        
        if not examens_ids:
            messages.error(request, '⚠️ Veuillez sélectionner au moins un examen.')
            return render(request, 'core/dossier_form.html', {
                'form': form,
                'patient': patient,
                'title': f'Nouveau Dossier - {patient}'
            })
        
        if form.is_valid():
            print("Formulaire valide ✓")
            
            # Créer le dossier
            dossier = form.save(commit=False)
            dossier.patient = patient
            dossier.cree_par = request.user
            
            # Récupérer les examens
            examens = Examen.objects.filter(id__in=examens_ids)
            print(f"Examens trouvés: {examens.count()}")
            
            # Calculer le montant total
            montant_total = sum(examen.prix for examen in examens)
            dossier.montant_total = montant_total
            print(f"Montant total: {montant_total} FCFA")
            
            # Gérer le montant payé et le reste
            montant_paye = form.cleaned_data.get('montant_paye') or 0
            dossier.montant_paye = montant_paye
            
            # Calculer le reste (peut être négatif si paiement partiel)
            reste = montant_paye - montant_total
            dossier.reste = reste
            print(f"Montant payé: {montant_paye} FCFA")
            print(f"Reste: {reste} FCFA")
            
            # Mettre à jour automatiquement le statut de paiement
            if montant_paye >= montant_total:
                dossier.statut_paiement = 'paye'
            elif montant_paye > 0:
                dossier.statut_paiement = 'partiel'
            else:
                dossier.statut_paiement = 'en_attente'
            
            # Sauvegarder le dossier
            dossier.save()
            print(f"Dossier créé: {dossier.numero}")
            
            # Associer les examens
            dossier.examens.set(examens)
            
            # Associer les catégories des examens sélectionnés
            categories = CategorieExamen.objects.filter(examens__in=examens).distinct()
            dossier.categories_selectionnees.set(categories)
            print(f"Catégories associées: {categories.count()}")
            
            # Message de succès avec info sur le reste
            if reste > 0:
                messages.success(request, f'✅ Dossier {dossier.numero} créé avec succès ! Montant à rendre: {reste} FCFA')
            elif reste < 0:
                messages.warning(request, f'⚠️ Dossier {dossier.numero} créé. Paiement partiel. Reste à payer: {abs(reste)} FCFA')
            else:
                messages.success(request, f'✅ Dossier {dossier.numero} créé avec succès ! Montant payé: {montant_total} FCFA')
            
            return redirect('dossier_detail', pk=dossier.pk)
        else:
            print("Formulaire invalide ✗")
            print(f"Erreurs: {form.errors}")
            messages.error(request, 'Erreur lors de la création du dossier.')
    else:
        form = DossierForm()
    
    return render(request, 'core/dossier_form.html', {
        'form': form,
        'patient': patient,
        'title': f'Nouveau Dossier - {patient}'
    })

from django.views.decorators.http import require_http_methods

@login_required
@require_http_methods(["GET"])
def get_examens_by_categorie(request):
    """Retourne les examens d'une catégorie en JSON (pour AJAX)"""
    
    categorie_id = request.GET.get('categorie_id')
    
    print("=" * 60)
    print("DEBUG - AJAX GET EXAMENS")
    print("=" * 60)
    print(f"GET params: {dict(request.GET)}")
    print(f"Catégorie ID: {categorie_id}")
    
    if not categorie_id:
        return JsonResponse({'examens': [], 'error': 'Aucune catégorie sélectionnée'})
    
    try:
        categorie_id = int(categorie_id)
        
        # Récupérer les examens
        examens = Examen.objects.filter(
            categorie_id=categorie_id,
            actif=True
        ).select_related('categorie').order_by('nom')
        
        print(f"Examens trouvés: {examens.count()}")
        
        # Construire la réponse JSON
        examens_data = []
        for examen in examens:
            examens_data.append({
                'id': examen.id,
                'nom': examen.nom,
                'code': examen.code,
                'prix': float(examen.prix),
                'categorie_nom': examen.categorie.nom,
                'categorie_id': examen.categorie.id,
                'unite_mesure': examen.unite_mesure or '',
                'description': examen.description or ''
            })
        
        print(f"JSON préparé: {len(examens_data)} examens")
        print("=" * 60)
        
        return JsonResponse({
            'examens': examens_data,
            'count': len(examens_data)
        })
        
    except ValueError:
        return JsonResponse({'examens': [], 'error': 'ID de catégorie invalide'}, status=400)
    except Exception as e:
        print(f"ERROR: {e}")
        import traceback
        traceback.print_exc()
        return JsonResponse({'examens': [], 'error': str(e)}, status=500)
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
                
#                 # Calcul du montant total
#                 examens = form.cleaned_data['examens']
#                 montant_total = sum(examen.prix for examen in examens)
#                 dossier.montant_total = montant_total
                
#                 # Récupérer le statut de paiement
#                 dossier.statut_paiement = form.cleaned_data['statut_paiement']
                
#                 # Sauvegarder d'abord pour générer le numéro
#                 dossier.save()
                
#                 # Ensuite ajouter les examens
#                 dossier.examens.set(examens)
                
#                 messages.success(request, f'Dossier {dossier.numero} créé avec succès.')
#                 return redirect('dossier_detail', pk=dossier.pk)
                
#             except Exception as e:
#                 messages.error(request, f'Erreur lors de la création du dossier: {str(e)}')
#                 # Log l'erreur pour le débogage
#                 import logging
#                 logger = logging.getLogger(__name__)
#                 logger.error(f"Erreur création dossier: {str(e)}")
                
#         else:
#             # Afficher les erreurs de validation du formulaire
#             for field, errors in form.errors.items():
#                 for error in errors:
#                     messages.error(request, f"{field}: {error}")
#     else:
#         form = DossierForm()
    
#     return render(request, 'core/dossier_form.html', {
#         'form': form,
#         'patient': patient,
#         'title': f'Nouveau Dossier - {patient}'
#     })
    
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
    
    # Importer depuis models maintenant
    from .models import verifier_resultats_complets
    
    # Calcul des variables
    resultats_valides_count = dossier.resultats.filter(valide=True).count()
    a_des_resultats_valides = resultats_valides_count > 0
    
    return render(request, 'core/dossier_detail.html', {
        'dossier': dossier,
        'peut_generer_rapport': verifier_resultats_complets(dossier),
        'a_des_resultats_valides': a_des_resultats_valides,
    })

@login_required
def dossier_list(request):
    statut = request.GET.get('statut', '')
    if statut:
        dossiers = Dossier.objects.filter(statut=statut).select_related('patient')
    else:
        dossiers = Dossier.objects.select_related('patient').all()
    
    return render(request, 'core/dossier_list.html', {'dossiers': dossiers})
# @login_required
# @role_required(['admin', 'laborantin'])
# def resultat_saisie(request, dossier_id):
#     """Vue pour saisir et valider les résultats avec sous-éléments"""
#     dossier = get_object_or_404(Dossier, pk=dossier_id)
    
#     # Créer les résultats manquants
#     examens_manquants = dossier.examens.exclude(
#         id__in=dossier.resultats.values_list('examen_id', flat=True)
#     )
#     for examen in examens_manquants:
#         resultat = Resultat.objects.create(
#             dossier=dossier,
#             examen=examen,
#             saisi_par=request.user
#         )
        
#         # Créer les sous-éléments manquants pour cet examen
#         for sous_element in examen.sous_elements.all():
#             ResultatSousElement.objects.create(
#                 resultat_parent=resultat,
#                 sous_element=sous_element
#             )
    
#     # CORRECTION : Précharger les sous-éléments avec leurs relations
#     resultats = dossier.resultats.all().select_related(
#         'examen__categorie'
#     ).prefetch_related(
#         'sous_resultats__sous_element'
#     )
    
#     # Récupérer les catégories
#     categories = CategorieExamen.objects.filter(
#         examen__resultat__dossier=dossier
#     ).distinct().order_by('ordre')
    
#     if request.method == 'POST':
#         # Sauvegarde des valeurs des sous-éléments
#         for resultat in resultats:
#             for sous_resultat in resultat.sous_resultats.all():
#                 valeur_key = f'sous_valeur_{sous_resultat.id}'
#                 if valeur_key in request.POST:
#                     sous_resultat.valeur = request.POST[valeur_key]
                    
#                     # Vérifier si la valeur est dans les normes
#                     try:
#                         if sous_resultat.valeur and sous_resultat.sous_element.valeur_min is not None and sous_resultat.sous_element.valeur_max is not None:
#                             valeur_clean = str(sous_resultat.valeur).replace(',', '.').replace(' ', '')
#                             valeur_num = float(valeur_clean)
#                             valeur_min = float(sous_resultat.sous_element.valeur_min)
#                             valeur_max = float(sous_resultat.sous_element.valeur_max)
                            
#                             sous_resultat.normal = valeur_min <= valeur_num <= valeur_max
#                     except (ValueError, TypeError, AttributeError):
#                         sous_resultat.normal = True
                    
#                     sous_resultat.save()
            
#             # Sauvegarde du commentaire principal
#             commentaire_key = f'commentaire_{resultat.id}'
#             if commentaire_key in request.POST:
#                 resultat.commentaire = request.POST[commentaire_key]
            
#             # Validation individuelle
#             valider_key = f'valider_{resultat.id}'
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
            
#             return redirect('resultat_saisie', dossier_id=dossier_id)
        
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
def resultat_saisie(request, dossier_id):
    """Vue pour saisir et valider les résultats avec gestion des types par catégorie"""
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
        # Créer les sous-éléments UNIQUEMENT s'ils existent
        for sous_element in examen.sous_elements.all():
            ResultatSousElement.objects.create(
                resultat_parent=resultat,
                sous_element=sous_element
            )
    
    # Précharger avec toutes les relations nécessaires
    resultats = dossier.resultats.all().select_related(
        'examen', 'examen__categorie'
    ).prefetch_related(
        'sous_resultats__sous_element'
    )
    
    # CORRECTION : Récupérer les catégories via les examens
    categories = CategorieExamen.objects.filter(
        examens__dossiers=dossier
    ).distinct().order_by('ordre')
    
    if request.method == 'POST':
        # Sauvegarde de la conclusion médicale personnalisée
        if 'conclusion_medicale' in request.POST:
            dossier.conclusion_medicale = request.POST['conclusion_medicale']
            dossier.save()
        
        # Sauvegarde des valeurs principales ET des sous-éléments
        for resultat in resultats:
            # CORRECTION : Sauvegarde de la valeur principale pour les examens sans sous-éléments
            if not resultat.examen.sous_elements.exists():
                valeur_key = f'valeur_{resultat.id}'
                if valeur_key in request.POST:
                    resultat.valeur = request.POST[valeur_key]
                    
                    # Appliquer le format selon la catégorie
                    resultat.valeur = formater_resultat_selon_categorie(
                        resultat.valeur, 
                        resultat.examen.categorie.nom
                    )
                    
                    # Vérification des normes pour les examens simples
                    if (resultat.valeur and 
                        resultat.examen.valeur_min is not None and 
                        resultat.examen.valeur_max is not None):
                        try:
                            valeur_num = float(resultat.valeur.replace(',', '.'))
                            valeur_min = float(resultat.examen.valeur_min)
                            valeur_max = float(resultat.examen.valeur_max)
                            resultat.normal = valeur_min <= valeur_num <= valeur_max
                        except (ValueError, TypeError):
                            resultat.normal = True
            
            # Sauvegarde des sous-éléments
            for sous_resultat in resultat.sous_resultats.all():
                valeur_key = f'sous_valeur_{sous_resultat.id}'
                if valeur_key in request.POST:
                    valeur_saisie = request.POST[valeur_key]
                    
                    # Appliquer le format selon la catégorie parente
                    valeur_formatee = formater_resultat_selon_categorie(
                        valeur_saisie, 
                        resultat.examen.categorie.nom
                    )
                    sous_resultat.valeur = valeur_formatee
                    
                    # Vérification des normes
                    try:
                        if (sous_resultat.valeur and 
                            sous_resultat.sous_element.valeur_min is not None and 
                            sous_resultat.sous_element.valeur_max is not None):
                            valeur_num = float(sous_resultat.valeur.replace(',', '.'))
                            valeur_min = float(sous_resultat.sous_element.valeur_min)
                            valeur_max = float(sous_resultat.sous_element.valeur_max)
                            sous_resultat.normal = valeur_min <= valeur_num <= valeur_max
                    except (ValueError, TypeError):
                        sous_resultat.normal = True
                    
                    sous_resultat.save()
            
            # Commentaire
            commentaire_key = f'commentaire_{resultat.id}'
            if commentaire_key in request.POST:
                resultat.commentaire = request.POST[commentaire_key]
            
            # Validation individuelle
            valider_key = f'valider_{resultat.id}'
            if valider_key in request.POST and not resultat.valide:
                tous_remplis = True
                
                # Vérifier les sous-éléments si ils existent
                if resultat.examen.sous_elements.exists():
                    for sous_resultat in resultat.sous_resultats.all():
                        if not sous_resultat.valeur or sous_resultat.valeur.strip() == '':
                            tous_remplis = False
                            messages.warning(request, f"❌ Impossible de valider {resultat.examen.nom} : sous-éléments incomplets.")
                            break
                # Pour les examens simples, vérifier la valeur principale
                else:
                    if not resultat.valeur or resultat.valeur.strip() == '':
                        tous_remplis = False
                        messages.warning(request, f"❌ Impossible de valider {resultat.examen.nom} : résultat non saisi.")
                
                if tous_remplis:
                    resultat.valide = True
                    resultat.valide_par = request.user
                    resultat.date_validation = timezone.now()
                    messages.success(request, f"✅ Résultat {resultat.examen.nom} validé.")
            
            resultat.save()
        
        # Validation globale
        if 'valider_tout' in request.POST:
            can_validate_all = True
            for resultat in resultats.filter(valide=False):
                if resultat.examen.sous_elements.exists():
                    for sous_resultat in resultat.sous_resultats.all():
                        if not sous_resultat.valeur or sous_resultat.valeur.strip() == '':
                            can_validate_all = False
                            messages.error(request, f"❌ {resultat.examen.nom} : sous-éléments incomplets.")
                            break
                else:
                    if not resultat.valeur or resultat.valeur.strip() == '':
                        can_validate_all = False
                        messages.error(request, f"❌ {resultat.examen.nom} : résultat non saisi.")
            
            if can_validate_all:
                for resultat in resultats.filter(valide=False):
                    resultat.valide = True
                    resultat.valide_par = request.user
                    resultat.date_validation = timezone.now()
                    resultat.save()
                
                messages.success(request, f"✅ Tous les résultats validés.")
                
                # Marquer le dossier comme terminé
                dossier.statut = 'termine'
                dossier.save()
                messages.info(request, "📁 Dossier marqué comme terminé.")
        
        messages.success(request, "✅ Résultats sauvegardés.")
        return redirect('resultat_saisie', dossier_id=dossier_id)
    
    context = {
        'dossier': dossier,
        'resultats': resultats,
        'categories': categories,
        'peut_valider': request.user.profile.role in ['admin', 'laborantin'] if hasattr(request.user, 'profile') else False,
    }
    
    return render(request, 'core/resultat_saisie.html', context)


def formater_resultat_selon_categorie(valeur, nom_categorie):
    """Formate le résultat selon le type de catégorie"""
    if not valeur or not valeur.strip():
        return valeur
    
    valeur = valeur.strip().upper()
    nom_categorie = nom_categorie.upper()
    
    # Sérologie : Positive/Négative
    if 'SEROLOGIE' in nom_categorie or 'IMMUNO' in nom_categorie:
        if valeur in ['POSITIVE', 'POSITIF', 'POS', '+', '1', 'OUI']:
            return 'Positive +'
        elif valeur in ['NEGATIVE', 'NEGATIF', 'NEG', '-', '0', 'NON']:
            return 'Négative -'
        else:
            return valeur
    
    # Biochimie : High/Low
    elif 'BIOCHIMIE' in nom_categorie or 'BIOCHIMIQUE' in nom_categorie:
        if valeur in ['HIGH', 'HAUT', 'ELEVE', '↑', 'H']:
            return 'High'
        elif valeur in ['LOW', 'BAS', 'FAIBLE', '↓', 'L']:
            return 'Low'
        else:
            # Pour les valeurs numériques, garder la valeur
            try:
                float(valeur.replace(',', '.'))
                return valeur
            except ValueError:
                return valeur
    
    # Hématologie : garder les valeurs numériques
    elif 'HEMATOLOGIE' in nom_categorie or 'NFS' in nom_categorie:
        try:
            # Essayer de convertir en numérique
            float(valeur.replace(',', '.'))
            return valeur
        except ValueError:
            return valeur
    
    # Autres catégories : garder la valeur originale
    return valeur
# # DANS models.py, à la fin du fichier (après ResultatSousElement)

# def verifier_resultats_complets(dossier):
#     """
#     Vérifie si TOUS les résultats d'un dossier sont validés.
#     Les sous-éléments sont optionnels : si un examen en a, ils doivent être remplis.
#     """
#     if not dossier.resultats.exists():
#         return False
    
#     # Vérifier que chaque examen a un résultat validé
#     if dossier.resultats.filter(valide=True).count() != dossier.examens.count():
#         return False
    
#     # Vérifier les sous-éléments pour les résultats validés
#     for resultat in dossier.resultats.filter(valide=True):
#         # Si l'examen a des sous-éléments configurés
#         if resultat.examen.sous_elements.exists():
#             # Chaque sous-résultat doit avoir une valeur
#             for sous_resultat in resultat.sous_resultats.all():
#                 if not sous_resultat.valeur or sous_resultat.valeur.strip() == '':
#                     return False
    
#     return True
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

# SUPPRIMER CE BLOC EN DOUBLON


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

# ✅ GARDER CETTE VERSION (avec slugify)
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