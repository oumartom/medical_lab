from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.http import HttpResponse
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
from .models import Patient, Examen, Dossier, Resultat, UserProfile, CategorieExamen
from .forms import PatientForm, DossierForm, ResultatForm, LoginForm
from .utils import generer_facture_pdf, generer_rapport_pdf
from .decorators import role_required

def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('dashboard')
            else:
                messages.error(request, 'Nom d\'utilisateur ou mot de passe incorrect.')
    else:
        form = LoginForm()
    
    return render(request, 'core/login.html', {'form': form})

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
            return redirect('patient_detail', pk=patient.pk)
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
    categories = CategorieExamen.objects.prefetch_related('examens').all()
    return render(request, 'core/examen_list.html', {'categories': categories})

@login_required
@role_required(['admin', 'caissier'])
def dossier_create(request, patient_id):
    patient = get_object_or_404(Patient, pk=patient_id)
    
    if request.method == 'POST':
        form = DossierForm(request.POST)
        if form.is_valid():
            dossier = form.save(commit=False)
            dossier.patient = patient
            dossier.cree_par = request.user
            dossier.save()
            
            examens = form.cleaned_data['examens']
            dossier.examens.set(examens)
            
            montant_total = sum(examen.prix for examen in examens)
            dossier.montant_total = montant_total
            dossier.statut_paiement = form.cleaned_data.get('statut_paiement', 'en_attente')
            dossier.save()
            
            messages.success(request, f'Dossier {dossier.numero} créé avec succès.')
            return redirect('dossier_detail', pk=dossier.pk)
    else:
        form = DossierForm()
    
    return render(request, 'core/dossier_form.html', {
        'form': form,
        'patient': patient,
        'title': f'Nouveau Dossier - {patient}'
    })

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
@role_required(['admin', 'caissier'])
def generer_facture(request, pk):
    dossier = get_object_or_404(Dossier, pk=pk)
    pdf = generer_facture_pdf(dossier)
    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="facture_{dossier.numero}.pdf"'
    return response

@login_required
@role_required(['admin', 'laborantin'])
def resultat_create(request, dossier_id):
    dossier = get_object_or_404(Dossier, pk=dossier_id)
    
    if request.method == 'POST':
        examen_id = request.POST.get('examen_id')
        examen = get_object_or_404(Examen, pk=examen_id)
        
        resultat, created = Resultat.objects.get_or_create(
            dossier=dossier,
            examen=examen,
            defaults={'saisi_par': request.user}
        )
        
        resultat.valeur = request.POST.get('valeur', '')
        resultat.commentaire = request.POST.get('commentaire', '')
        resultat.saisi_par = request.user
        resultat.save()
        
        messages.success(request, f'Résultat pour {examen} enregistré.')
        return redirect('resultat_saisie', dossier_id=dossier.pk)
    
    resultats_existants = {r.examen.id: r for r in dossier.resultats.all()}
    
    return render(request, 'core/resultat_saisie.html', {
        'dossier': dossier,
        'resultats_existants': resultats_existants
    })

@login_required
@role_required(['admin', 'laborantin'])
def resultat_valider(request, resultat_id):
    resultat = get_object_or_404(Resultat, pk=resultat_id)
    
    if not resultat.valide:
        resultat.valide = True
        resultat.valide_par = request.user
        resultat.date_validation = timezone.now()
        resultat.save()
        
        dossier = resultat.dossier
        tous_valides = all(r.valide for r in dossier.resultats.all())
        if tous_valides and dossier.resultats.count() == dossier.examens.count():
            dossier.statut = 'termine'
            dossier.save()
        
        messages.success(request, 'Résultat validé avec succès.')
    
    return redirect('resultat_saisie', dossier_id=resultat.dossier.pk)

@login_required
@role_required(['admin', 'laborantin'])
def generer_rapport(request, pk):
    dossier = get_object_or_404(Dossier, pk=pk)
    pdf = generer_rapport_pdf(dossier)
    response = HttpResponse(pdf, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="rapport_{dossier.numero}.pdf"'
    return response
# @login_required
# @role_required(['admin', 'laborantin'])
# def resultat_valider(request, resultat_id):
#     resultat = get_object_or_404(Resultat, pk=resultat_id)
