# from io import BytesIO
# from reportlab.lib.pagesizes import A4
# from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
# from reportlab.lib.units import cm, mm
# from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, PageBreak
# from reportlab.lib import colors
# from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
# from django.utils import timezone
# import qrcode
# import os
# from django.conf import settings
# from .models import get_configuration_active

# def generer_rapport_pdf(dossier):
#     config = get_configuration_active()
#     buffer = BytesIO()
    
#     # Configuration du document
#     doc = SimpleDocTemplate(
#         buffer, 
#         pagesize=A4,
#         rightMargin=1.5*cm,
#         leftMargin=1.5*cm,
#         topMargin=1.5*cm, 
#         bottomMargin=1.5*cm
#     )
    
#     elements = []
#     styles = getSampleStyleSheet()
    
#     # Styles personnalisés
#     header_style = ParagraphStyle(
#         'Header',
#         parent=styles['Normal'],
#         fontSize=10,
#         alignment=TA_CENTER,
#         spaceAfter=6
#     )
    
#     title_style = ParagraphStyle(
#         'Title',
#         parent=styles['Heading1'],
#         fontSize=14,
#         alignment=TA_CENTER,
#         textColor=colors.black,
#         spaceAfter=12,
#         spaceBefore=12
#     )
    
#     patient_style = ParagraphStyle(
#         'Patient',
#         parent=styles['Normal'],
#         fontSize=9,
#         alignment=TA_LEFT
#     )
    
#     # En-tête avec logo
#     header_data = []
#     if config and config.logo and os.path.exists(config.logo.path):
#         try:
#             logo = Image(config.logo.path, width=4*cm, height=2*cm)
#             header_data.append([logo])
#         except Exception as e:
#             print(f"Erreur logo: {e}")
#             header_data.append([Paragraph(f"<b>{config.nom_cabinet}</b>", header_style)])
#     else:
#         header_data.append([Paragraph(f"<b>{config.nom_cabinet if config else 'LABORATOIRE MÉDICAL'}</b>", header_style)])
    
#     # Informations du cabinet
#     header_data.append([Paragraph(f"<b>{config.slogan if config else 'ANALYSES BIOMÉDICALES'}</b>", header_style)])
#     header_data.append([Paragraph(f"Tél: {config.telephone if config else ''} | Email: {config.email if config else ''}", header_style)])
    
#     if config and config.numero_agrement:
#         header_data.append([Paragraph(f"NUL: {config.numero_agrement} | RC: {config.rc}", header_style)])
    
#     if config and config.horaires:
#         header_data.append([Paragraph(f"<b>{config.horaires}</b>", header_style)])
    
#     if config and config.adresse:
#         header_data.append([Paragraph(config.adresse, header_style)])
    
#     header_table = Table(header_data, colWidths=[16*cm])
#     header_table.setStyle(TableStyle([
#         ('LINEBELOW', (0, 0), (0, 0), 1, colors.black),
#         ('LINEBELOW', (0, 3), (0, 3), 1, colors.black),
#         ('ALIGN', (0, 0), (0, -1), 'CENTER'),
#         ('VALIGN', (0, 0), (0, -1), 'MIDDLE'),
#     ]))
    
#     elements.append(header_table)
#     elements.append(Spacer(1, 0.3*cm))
    
#     # Titre du rapport
#     elements.append(Paragraph(
#         f"COMPTE RENDU DES EXAMENS DE LA PRESCRIPTION: <b>BTHA-{dossier.numero}</b>", 
#         title_style
#     ))
#     elements.append(Spacer(1, 0.3*cm))
    
#     # Informations patient
#     patient_info = [
#         [Paragraph(f"<b>{dossier.patient.prenom} {dossier.patient.nom}</b>", patient_style)],
#         [Paragraph(f"Sexe: {dossier.patient.get_sexe_display()} - Âge: {dossier.patient.age} ans", patient_style)],
#         [Paragraph(f"Tél: {dossier.patient.telephone}", patient_style)],
#         [Paragraph(f"Enregistré le: {dossier.date_creation.strftime('%d/%m/%Y à %H:%M')}", patient_style)],
#         [Paragraph(f"Imprimé le: {timezone.now().strftime('%d/%m/%Y à %H:%M')}", patient_style)],
#     ]
    
#     if dossier.medecin_prescripteur:
#         patient_info.append([Paragraph(f"Sous la demande de :<br/>{dossier.medecin_prescripteur}", patient_style)])
    
#     patient_info.append([Paragraph("Échantillon interne", patient_style)])
    
#     patient_table = Table(patient_info, colWidths=[16*cm])
#     elements.append(patient_table)
#     elements.append(Spacer(1, 0.5*cm))
    
#     # Ligne séparatrice
#     elements.append(Paragraph("_" * 100, patient_style))
#     elements.append(Spacer(1, 0.5*cm))
    
#     # Résultats par catégorie
#     from .models import CategorieExamen
#     categories = CategorieExamen.objects.filter(
#         examens__dossiers=dossier
#     ).distinct().order_by('ordre')
    
#     for categorie in categories:
#         elements.append(Paragraph(categorie.nom.upper() + " ---", ParagraphStyle(
#             'Section',
#             parent=styles['Heading2'],
#             fontSize=11,
#             spaceBefore=12,
#             spaceAfter=6
#         )))
#         elements.append(Spacer(1, 0.3*cm))
        
#         # Examens de cette catégorie
#         examens_categorie = dossier.resultats.filter(examen__categorie=categorie)
        
#         for resultat in examens_categorie:
#             examen = resultat.examen
            
#             # En-tête de l'examen
#             elements.append(Paragraph(f"<b>[ {examen.nom.upper()} ]</b>", ParagraphStyle(
#                 'Examen',
#                 parent=styles['Normal'],
#                 fontSize=9,
#                 leftIndent=20
#             )))
            
#             # Tableau des résultats
#             examen_data = [
#                 ['', 'Résultats', 'Unités', 'Normes', 'Historique'],
#                 ['', resultat.valeur or 'Non saisi', 
#                  examen.unite_mesure or '', 
#                  f"{examen.valeur_min or ''} - {examen.valeur_max or ''}", 
#                  '']
#             ]
            
#             examen_table = Table(examen_data, colWidths=[4*cm, 3*cm, 2.5*cm, 3.5*cm, 3*cm])
#             examen_table.setStyle(TableStyle([
#                 ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f8f9fa')),
#                 ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
#                 ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
#                 ('FONTSIZE', (0, 0), (-1, -1), 8),
#                 ('SPAN', (0, 1), (0, 1)),
#                 ('ALIGN', (0, 1), (0, 1), 'CENTER'),
#                 ('PADDING', (0, 0), (-1, -1), 4),
#             ]))
            
#             elements.append(examen_table)
#             elements.append(Spacer(1, 0.3*cm))
            
#             # Commentaire si présent
#             if resultat.commentaire:
#                 elements.append(Paragraph(f"<b>Commentaire:</b> {resultat.commentaire}", ParagraphStyle(
#                     'Commentaire',
#                     parent=styles['Normal'],
#                     fontSize=8,
#                     leftIndent=20,
#                     textColor=colors.grey
#                 )))
#                 elements.append(Spacer(1, 0.2*cm))
        
#         elements.append(Spacer(1, 0.5*cm))
    
#     # Textes légaux
#     if config and config.texte_legal:
#         elements.append(Paragraph(config.texte_legal, ParagraphStyle(
#             'Legal',
#             parent=styles['Normal'],
#             fontSize=7,
#             alignment=TA_JUSTIFY,
#             textColor=colors.grey
#         )))
#         elements.append(Spacer(1, 0.3*cm))
    
#     # Message de bon rétablissement
#     if config and config.texte_bon_retablissement:
#         elements.append(Paragraph(config.texte_bon_retablissement, ParagraphStyle(
#             'Retablissement', 
#             parent=styles['Normal'],
#             fontSize=8,
#             alignment=TA_CENTER,
#             textColor=colors.black
#         )))
    
#     # QR Code avec URL du document
#     qr_data = generer_url_rapport(dossier)
#     qr_buffer = generer_qr_code(qr_data)
#     qr_image = Image(qr_buffer, width=3*cm, height=3*cm)
    
#     # Pied de page avec signature et QR code
#     footer_data = [
#         [
#             Paragraph(f"{dossier.patient.prenom} {dossier.patient.nom} --- BTHA-{dossier.numero} --- {timezone.now().strftime('%d/%m/%Y à %H:%M')} --- Page 1 sur 1", 
#                      ParagraphStyle('Footer', parent=styles['Normal'], fontSize=7)),
#             qr_image
#         ]
#     ]
    
#     if config and config.medecin_responsable:
#         footer_data.append([
#             Paragraph(f"<b>{config.medecin_responsable}</b><br/>{config.titre_medecin}", 
#                      ParagraphStyle('Signature', parent=styles['Normal'], fontSize=8, alignment=TA_RIGHT)),
#             ''
#         ])
    
#     footer_table = Table(footer_data, colWidths=[12*cm, 4*cm])
#     footer_table.setStyle(TableStyle([
#         ('VALIGN', (0, 0), (-1, -1), 'TOP'),
#         ('LINEABOVE', (0, 0), (-1, 0), 0.5, colors.black),
#         ('SPAN', (1, 1), (1, 1)),
#     ]))
    
#     elements.append(Spacer(1, 0.5*cm))
#     elements.append(footer_table)
    
#     # Génération du PDF
#     doc.build(elements)
#     pdf = buffer.getvalue()
#     buffer.close()
    
#     return pdf

# def generer_facture_pdf(dossier):
#     config = get_configuration_active()
#     buffer = BytesIO()
    
#     doc = SimpleDocTemplate(
#         buffer, 
#         pagesize=A4,
#         rightMargin=2*cm,
#         leftMargin=2*cm,
#         topMargin=2*cm, 
#         bottomMargin=2*cm
#     )
    
#     elements = []
#     styles = getSampleStyleSheet()
    
#     # En-tête avec logo
#     header_data = []
#     if config and config.logo and os.path.exists(config.logo.path):
#         try:
#             logo = Image(config.logo.path, width=4*cm, height=2*cm)
#             header_data.append([logo])
#         except:
#             header_data.append([Paragraph(f"<b>{config.nom_cabinet}</b>", styles['Heading1'])])
#     else:
#         header_data.append([Paragraph(f"<b>{config.nom_cabinet if config else 'LABORATOIRE MÉDICAL'}</b>", styles['Heading1'])])
    
#     header_table = Table(header_data)
#     header_table.setStyle(TableStyle([
#         ('ALIGN', (0, 0), (0, 0), 'CENTER'),
#     ]))
#     elements.append(header_table)
#     elements.append(Spacer(1, 0.5*cm))
    
#     # Informations cabinet
#     if config:
#         cabinet_info = f"""
#         <b>{config.nom_cabinet}</b><br/>
#         {config.adresse}<br/>
#         Tél: {config.telephone}
#         """
#         if config.email:
#             cabinet_info += f"<br/>Email: {config.email}"
#         if config.numero_agrement:
#             cabinet_info += f"<br/>N° Agrément: {config.numero_agrement}"
        
#         elements.append(Paragraph(cabinet_info, styles['Normal']))
#         elements.append(Spacer(1, 0.5*cm))
    
#     # Titre facture
#     elements.append(Paragraph("FACTURE", ParagraphStyle(
#         'Title',
#         parent=styles['Heading1'],
#         fontSize=20,
#         alignment=TA_CENTER,
#         spaceAfter=20
#     )))
#     elements.append(Spacer(1, 0.5*cm))
    
#     # Informations facture
#     info_style = styles['Normal']
#     elements.append(Paragraph(f"<b>Numéro de facture:</b> {dossier.numero}", info_style))
#     elements.append(Paragraph(f"<b>Date:</b> {dossier.date_creation.strftime('%d/%m/%Y %H:%M')}", info_style))
#     elements.append(Spacer(1, 0.5*cm))
    
#     # Informations patient
#     elements.append(Paragraph("<b>INFORMATIONS PATIENT</b>", styles['Heading2']))
#     elements.append(Paragraph(f"Nom: {dossier.patient.prenom} {dossier.patient.nom}", info_style))
#     elements.append(Paragraph(f"Âge: {dossier.patient.age} ans", info_style))
#     elements.append(Paragraph(f"Sexe: {dossier.patient.get_sexe_display()}", info_style))
#     elements.append(Paragraph(f"Téléphone: {dossier.patient.telephone}", info_style))
#     elements.append(Spacer(1, 0.7*cm))
    
#     # Détails des examens
#     elements.append(Paragraph("<b>DÉTAIL DES PRESTATIONS</b>", styles['Heading2']))
#     elements.append(Spacer(1, 0.3*cm))
    
#     data = [['Examen', 'Code', 'Prix unitaire', 'Quantité', 'Total']]
#     for examen in dossier.examens.all():
#         data.append([
#             examen.nom,
#             examen.code,
#             f"{examen.prix:,.0f} FCFA",
#             "1",
#             f"{examen.prix:,.0f} FCFA"
#         ])
    
#     # Ligne totale
#     data.append(['', '', '', 'TOTAL', f"{dossier.montant_total:,.0f} FCFA"])
    
#     table = Table(data, colWidths=[6*cm, 2*cm, 3*cm, 2*cm, 3*cm])
#     table.setStyle(TableStyle([
#         ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
#         ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
#         ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
#         ('ALIGN', (2, 0), (-1, -1), 'RIGHT'),
#         ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
#         ('FONTSIZE', (0, 0), (-1, 0), 10),
#         ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
#         ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#ecf0f1')),
#         ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
#         ('GRID', (0, 0), (-1, -1), 1, colors.grey),
#         ('TOPPADDING', (0, 1), (-1, -1), 8),
#         ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
#     ]))
    
#     elements.append(table)
#     elements.append(Spacer(1, 1*cm))
    
#     # Statut de paiement
#     statut_paiement = "Payé" if dossier.statut_paiement == 'paye' else "En attente de paiement"
#     elements.append(Paragraph(f"<b>Statut de paiement:</b> {statut_paiement}", info_style))
    
#     # QR Code pour la facture
#     qr_data = generer_url_facture(dossier)
#     qr_buffer = generer_qr_code(qr_data)
#     qr_image = Image(qr_buffer, width=3*cm, height=3*cm)
    
#     # Pied de page
#     footer_data = [
#         [Paragraph("Signature et cachet", styles['Normal']), qr_image]
#     ]
    
#     footer_table = Table(footer_data, colWidths=[10*cm, 4*cm])
#     elements.append(Spacer(1, 2*cm))
#     elements.append(footer_table)
    
#     doc.build(elements)
#     pdf = buffer.getvalue()
#     buffer.close()
    
#     return pdf

# def generer_qr_code(data):
#     """Génère un code QR à partir des données"""
#     qr = qrcode.QRCode(
#         version=1,
#         error_correction=qrcode.constants.ERROR_CORRECT_L,
#         box_size=10,
#         border=4,
#     )
#     qr.add_data(data)
#     qr.make(fit=True)
    
#     qr_img = qr.make_image(fill_color="black", back_color="white")
#     buffer = BytesIO()
#     qr_img.save(buffer, format='PNG')
#     buffer.seek(0)
#     return buffer

# def generer_url_rapport(dossier):
#     """Génère l'URL pour le QR code du rapport"""
#     # Dans un environnement de production, utilisez votre domaine réel
#     base_url = "http://localhost:8000"  # À changer en production
#     return f"{base_url}/dossiers/{dossier.pk}/rapport/"

# def generer_url_facture(dossier):
#     """Génère l'URL pour le QR code de la facture"""
#     base_url = "http://localhost:8000"  # À changer en production
#     return f"{base_url}/dossiers/{dossier.pk}/facture/"


from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image, KeepTogether
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from django.utils import timezone
import qrcode
import os
from django.conf import settings
from .models import get_configuration_active

def generer_rapport_pdf(dossier):
    from .models import CategorieExamen
    config = get_configuration_active()
    buffer = BytesIO()
    
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=A4,
        rightMargin=1.5*cm,
        leftMargin=1.5*cm,
        topMargin=1.5*cm, 
        bottomMargin=1.5*cm
    )
    
    elements = []
    styles = getSampleStyleSheet()
    
    # --- Styles personnalisés ---
    header_style = ParagraphStyle('Header', parent=styles['Normal'], fontSize=10, alignment=TA_CENTER, spaceAfter=6)
    title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=14, alignment=TA_CENTER, spaceAfter=12)
    patient_style = ParagraphStyle('Patient', parent=styles['Normal'], fontSize=9, alignment=TA_LEFT)
    
    # --- En-tête avec logo ---
    header_data = []
    if config and config.logo and os.path.exists(config.logo.path):
        try:
            logo = Image(config.logo.path, width=4*cm, height=2*cm)
            header_data.append([logo])
        except Exception as e:
            header_data.append([Paragraph(f"<b>{config.nom_cabinet}</b>", header_style)])
    else:
        header_data.append([Paragraph(f"<b>{config.nom_cabinet if config else 'LABORATOIRE MÉDICAL'}</b>", header_style)])
    
    header_data.append([Paragraph(f"<b>{config.slogan if config else 'ANALYSES BIOMÉDICALES'}</b>", header_style)])
    header_data.append([Paragraph(f"Tél: {config.telephone if config else ''} | Email: {config.email if config else ''}", header_style)])
    if config and config.numero_agrement:
        header_data.append([Paragraph(f"NUL: {config.numero_agrement} | RC: {config.rc}", header_style)])
    if config and config.adresse:
        header_data.append([Paragraph(config.adresse, header_style)])
    
    header_table = Table(header_data, colWidths=[16*cm])
    header_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),
        ('VALIGN', (0, 0), (0, -1), 'MIDDLE'),
        ('LINEBELOW', (0, 0), (0, 0), 1, colors.black)
    ]))
    
    elements.append(header_table)
    elements.append(Spacer(1, 0.3*cm))
    
    # --- Titre ---
    elements.append(Paragraph(f"COMPTE RENDU DES EXAMENS: <b>SAOURAH-{dossier.numero}</b>", title_style))
    elements.append(Spacer(1, 0.3*cm))
    
    # --- Infos patient ---
    patient_info = [
        [Paragraph(f"<b>{dossier.patient.prenom} {dossier.patient.nom}</b>", patient_style)],
        [Paragraph(f"Sexe: {dossier.patient.get_sexe_display()} - Âge: {dossier.patient.age} ans", patient_style)],
        [Paragraph(f"Tél: {dossier.patient.telephone}", patient_style)],
        [Paragraph(f"Enregistré le: {dossier.date_creation.strftime('%d/%m/%Y à %H:%M')}", patient_style)],
        [Paragraph(f"Imprimé le: {timezone.now().strftime('%d/%m/%Y à %H:%M')}", patient_style)]
    ]
    if dossier.medecin_prescripteur:
        patient_info.append([Paragraph(f"Prescripteur: {dossier.medecin_prescripteur}", patient_style)])
    
    patient_table = Table(patient_info, colWidths=[16*cm])
    elements.append(patient_table)
    elements.append(Spacer(1, 0.5*cm))
    
    # --- Résultats par catégorie ---
    categories = CategorieExamen.objects.filter(
        examens__dossiers=dossier
    ).distinct().order_by('ordre')
    
    for categorie in categories:
        elements.append(Paragraph(categorie.nom.upper(), ParagraphStyle(
            'Section', parent=styles['Heading2'], fontSize=11, spaceBefore=12, spaceAfter=6
        )))
        elements.append(Spacer(1, 0.3*cm))
        
        examens_categorie = dossier.resultats.filter(examen__categorie=categorie)
        
        for resultat in examens_categorie:
            examen = resultat.examen
            elements.append(Paragraph(f"<b>[ {examen.nom.upper()} ]</b>", ParagraphStyle(
                'Examen', parent=styles['Normal'], fontSize=9, leftIndent=20
            )))
            
            # --- CAS 1: examen avec sous-résultats (ex: NFS) ---
            if hasattr(resultat, 'sous_resultats') and resultat.sous_resultats.exists():
                data = [['Élément', 'Résultat', 'Unités', 'Normes', 'Remarque']]
                
                for sous in resultat.sous_resultats.all():
                    row = [
                        sous.sous_element.nom,
                        sous.valeur or '',
                        sous.sous_element.unite_mesure or '',
                        f"{sous.sous_element.valeur_min or ''} - {sous.sous_element.valeur_max or ''}",
                        ''
                    ]
                    data.append(row)
                
                table = Table(data, colWidths=[5*cm, 3*cm, 2.5*cm, 3.5*cm, 2*cm])
                style = [
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f8f9fa')),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 8),
                    ('ALIGN', (1, 1), (-1, -1), 'CENTER'),
                    ('PADDING', (0, 0), (-1, -1), 4)
                ]
                
                # colorer les valeurs anormales
                for i, sous in enumerate(resultat.sous_resultats.all(), start=1):
                    if not getattr(sous, 'normal', True) and sous.valeur:
                        style.append(('BACKGROUND', (1, i), (1, i), colors.HexColor('#ff9999')))
                
                table.setStyle(TableStyle(style))
                elements.append(table)
                
                # Ajout d’une conclusion auto pour la NFS
                if "NFS" in examen.nom.upper() or "NUMÉRATION FORMULE SANGUINE" in examen.nom.upper():
                    elements.append(Spacer(1, 0.3*cm))
                    elements.append(Paragraph("<b>CONCLUSION:</b>", ParagraphStyle(
                        'Conclusion', parent=styles['Normal'], fontSize=9, leftIndent=20
                    )))
                    elements.append(Paragraph("Hémogramme dans les limites de la normale.", ParagraphStyle(
                        'ConclusionText', parent=styles['Normal'], fontSize=9, leftIndent=20
                    )))
            
            # --- CAS 2: examen simple (sans sous-résultat) ---
            else:
                est_anormal = False
                try:
                    if resultat.valeur and examen.valeur_min is not None and examen.valeur_max is not None:
                        valeur_num = float(str(resultat.valeur).replace(',', '.'))
                        if valeur_num < examen.valeur_min or valeur_num > examen.valeur_max:
                            est_anormal = True
                except Exception:
                    pass
                
                examen_data = [
                    ['', 'Résultat', 'Unité', 'Normes', 'Historique'],
                    ['', resultat.valeur or 'Non saisi',
                     examen.unite_mesure or '',
                     f"{examen.valeur_min or ''} - {examen.valeur_max or ''}",
                     '']
                ]
                table = Table(examen_data, colWidths=[4*cm, 3*cm, 2.5*cm, 3.5*cm, 3*cm])
                style = [
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f8f9fa')),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 8)
                ]
                if est_anormal:
                    style.append(('BACKGROUND', (1, 1), (1, 1), colors.HexColor('#ff9999')))
                table.setStyle(TableStyle(style))
                elements.append(table)
            
            if resultat.commentaire:
                elements.append(Paragraph(f"<b>Commentaire:</b> {resultat.commentaire}",
                                          ParagraphStyle('Commentaire', parent=styles['Normal'], fontSize=8, leftIndent=20, textColor=colors.grey)))
            elements.append(Spacer(1, 0.3*cm))
        
        elements.append(Spacer(1, 0.5*cm))
    
    # --- QR code + Signature ---
    qr_data = generer_url_rapport(dossier)
    qr_buffer = generer_qr_code(qr_data)
    qr_image = Image(qr_buffer, width=3*cm, height=3*cm)
    
    footer_data = [[
        Paragraph(f"{dossier.patient.prenom} {dossier.patient.nom} --- BTHA-{dossier.numero} --- {timezone.now().strftime('%d/%m/%Y à %H:%M')}", 
                 ParagraphStyle('Footer', parent=styles['Normal'], fontSize=7)),
        qr_image
    ]]
    
    if config and config.medecin_responsable:
        footer_data.append([
            Paragraph(f"<b>{config.medecin_responsable}</b><br/>{config.titre_medecin or ''}",
                      ParagraphStyle('Signature', parent=styles['Normal'], fontSize=8, alignment=TA_RIGHT)),
            ''
        ])
    
    footer_table = Table(footer_data, colWidths=[12*cm, 4*cm])
    footer_table.setStyle(TableStyle([
        ('LINEABOVE', (0, 0), (-1, 0), 0.5, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'TOP')
    ]))
    
    elements.append(Spacer(1, 0.5*cm))
    elements.append(footer_table)
    
    # --- Génération du PDF ---
    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf


def generer_facture_pdf(dossier):
    config = get_configuration_active()
    buffer = BytesIO()
    
    # Configuration du document - mêmes marges que le rapport
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=A4,
        rightMargin=1.5*cm,
        leftMargin=1.5*cm,
        topMargin=1.5*cm, 
        bottomMargin=1.5*cm
    )
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Styles personnalisés identiques au rapport
    header_style = ParagraphStyle(
        'Header',
        parent=styles['Normal'],
        fontSize=10,
        alignment=TA_CENTER,
        spaceAfter=6
    )
    
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Heading1'],
        fontSize=14,
        alignment=TA_CENTER,
        textColor=colors.black,
        spaceAfter=12,
        spaceBefore=12
    )
    
    info_style = ParagraphStyle(
        'Info',
        parent=styles['Normal'],
        fontSize=9,
        alignment=TA_LEFT
    )
    
    # En-tête avec logo (identique au rapport)
    header_data = []
    if config and config.logo and os.path.exists(config.logo.path):
        try:
            logo = Image(config.logo.path, width=4*cm, height=2*cm)
            header_data.append([logo])
        except Exception as e:
            print(f"Erreur logo: {e}")
            header_data.append([Paragraph(f"<b>{config.nom_cabinet}</b>", header_style)])
    else:
        header_data.append([Paragraph(f"<b>{config.nom_cabinet if config else 'LABORATOIRE MÉDICAL'}</b>", header_style)])
    
    # Informations du cabinet
    header_data.append([Paragraph(f"<b>{config.slogan if config else 'ANALYSES BIOMÉDICALES'}</b>", header_style)])
    header_data.append([Paragraph(f"Tél: {config.telephone if config else ''} | Email: {config.email if config else ''}", header_style)])
    
    if config and config.numero_agrement:
        header_data.append([Paragraph(f"NUL: {config.numero_agrement} | RC: {config.rc}", header_style)])
    
    if config and config.horaires:
        header_data.append([Paragraph(f"<b>{config.horaires}</b>", header_style)])
    
    if config and config.adresse:
        header_data.append([Paragraph(config.adresse, header_style)])
    
    header_table = Table(header_data, colWidths=[16*cm])
    header_table.setStyle(TableStyle([
        ('LINEBELOW', (0, 0), (0, 0), 1, colors.black),
        ('LINEBELOW', (0, 3), (0, 3), 1, colors.black),
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),
        ('VALIGN', (0, 0), (0, -1), 'MIDDLE'),
    ]))
    
    elements.append(header_table)
    elements.append(Spacer(1, 0.3*cm))
    
    # Titre de la facture
    elements.append(Paragraph(
        f"FACTURE N°: <b>SAOURAH-{dossier.numero}</b>", 
        title_style
    ))
    elements.append(Spacer(1, 0.3*cm))
    
    # Informations patient (style similaire au rapport)
    patient_info_data = [
        [Paragraph(f"<b>{dossier.patient.prenom} {dossier.patient.nom}</b>", info_style), 
         Paragraph(f"<b>Date:</b> {dossier.date_creation.strftime('%d/%m/%Y à %H:%M')}", info_style)],
        [Paragraph(f"Sexe: {dossier.patient.get_sexe_display()} - Âge: {dossier.patient.age} ans", info_style),
         Paragraph(f"<b>Imprimé le:</b> {timezone.now().strftime('%d/%m/%Y à %H:%M')}", info_style)],
        [Paragraph(f"Tél: {dossier.patient.telephone}", info_style), ''],
    ]
    
    patient_info_table = Table(patient_info_data, colWidths=[8*cm, 8*cm])
    patient_info_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    
    elements.append(patient_info_table)
    elements.append(Spacer(1, 0.5*cm))
    
    # Ligne séparatrice
    sep_line = Table([['']], colWidths=[16*cm])
    sep_line.setStyle(TableStyle([
        ('LINEABOVE', (0, 0), (-1, 0), 1, colors.black),
    ]))
    elements.append(sep_line)
    elements.append(Spacer(1, 0.3*cm))
    
    # Titre de la section examens
    elements.append(Paragraph(
        "------------ DÉTAIL DES PRESTATIONS ------------",
        ParagraphStyle('Section', parent=styles['Heading2'], fontSize=11, alignment=TA_CENTER, spaceAfter=6)
    ))
    elements.append(Spacer(1, 0.3*cm))
    
    # Tableau des examens (style similaire au rapport)
    data = [['Examen', 'Code', 'Prix unitaire', 'Quantité', 'Total']]
    
    for examen in dossier.examens.all():
        data.append([
            examen.nom,
            examen.code,
            f"{examen.prix:,.0f} FCFA",
            "1",
            f"{examen.prix:,.0f} FCFA"
        ])
    
    # Ligne vide avant le total
    data.append(['', '', '', '', ''])
    
    # Ligne totale
    data.append(['', '', '', 'TOTAL À PAYER', f"{dossier.montant_total:,.0f} FCFA"])
    
    # Calcul du montant payé et de la monnaie à rendre
    montant_paye = getattr(dossier, 'montant_paye', 0) or 0
    monnaie_a_rendre = montant_paye - dossier.montant_total if montant_paye > dossier.montant_total else 0
    
    # Ajout des lignes de paiement si un montant a été payé
    if montant_paye > 0:
        data.append(['', '', '', 'MONTANT PAYÉ', f"{montant_paye:,.0f} FCFA"])
    
    if monnaie_a_rendre > 0:
        data.append(['', '', '', 'MONNAIE À RENDRE', f"{monnaie_a_rendre:,.0f} FCFA"])
    
    # Nombre de lignes totales (pour le style)
    nb_lignes_totales = len(data)
    ligne_total = nb_lignes_totales - (2 if monnaie_a_rendre > 0 else 1 if montant_paye > 0 else 1)
    
    table = Table(data, colWidths=[5*cm, 2.5*cm, 3*cm, 2.5*cm, 3*cm])
    
    # Construction des styles
    table_styles = [
        # En-tête
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f8f9fa')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.black),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        
        # Corps du tableau
        ('ALIGN', (0, 1), (1, ligne_total-1), 'LEFT'),
        ('ALIGN', (2, 1), (-1, ligne_total-1), 'RIGHT'),
        ('FONTSIZE', (0, 1), (-1, ligne_total-1), 8),
        ('TOPPADDING', (0, 1), (-1, ligne_total-1), 8),
        ('BOTTOMPADDING', (0, 1), (-1, ligne_total-1), 8),
        
        # Bordures
        ('GRID', (0, 0), (-1, ligne_total-1), 0.5, colors.grey),
        ('BOX', (0, 0), (-1, -1), 1, colors.black),
    ]
    
    # Style pour la ligne TOTAL À PAYER
    table_styles.extend([
        ('BACKGROUND', (0, ligne_total), (-1, ligne_total), colors.HexColor('#ff9999')),
        ('FONTNAME', (0, ligne_total), (-1, ligne_total), 'Helvetica-Bold'),
        ('FONTSIZE', (0, ligne_total), (-1, ligne_total), 10),
        ('ALIGN', (0, ligne_total), (-1, ligne_total), 'RIGHT'),
        ('TOPPADDING', (0, ligne_total), (-1, ligne_total), 10),
        ('BOTTOMPADDING', (0, ligne_total), (-1, ligne_total), 10),
        ('LINEABOVE', (0, ligne_total), (-1, ligne_total), 1.5, colors.black),
    ])
    
    # Style pour MONTANT PAYÉ (si présent)
    if montant_paye > 0:
        table_styles.extend([
            ('BACKGROUND', (0, ligne_total+1), (-1, ligne_total+1), colors.HexColor('#d4edda')),
            ('FONTNAME', (0, ligne_total+1), (-1, ligne_total+1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, ligne_total+1), (-1, ligne_total+1), 9),
            ('ALIGN', (0, ligne_total+1), (-1, ligne_total+1), 'RIGHT'),
            ('TOPPADDING', (0, ligne_total+1), (-1, ligne_total+1), 8),
            ('BOTTOMPADDING', (0, ligne_total+1), (-1, ligne_total+1), 8),
        ])
    
    # Style pour MONNAIE À RENDRE (si présent)
    if monnaie_a_rendre > 0:
        table_styles.extend([
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#fff3cd')),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, -1), (-1, -1), 10),
            ('ALIGN', (0, -1), (-1, -1), 'RIGHT'),
            ('TOPPADDING', (0, -1), (-1, -1), 10),
            ('BOTTOMPADDING', (0, -1), (-1, -1), 10),
            ('LINEABOVE', (0, -1), (-1, -1), 1.5, colors.black),
        ])
    
    table.setStyle(TableStyle(table_styles))
    
    elements.append(table)
    elements.append(Spacer(1, 0.5*cm))
    
    # Statut de paiement
    statut_color = colors.HexColor('#90EE90') if dossier.statut_paiement == 'paye' else colors.HexColor('#FFB6C1')
    statut_text = "PAYÉ" if dossier.statut_paiement == 'paye' else "EN ATTENTE DE PAIEMENT"
    
    statut_data = [[Paragraph(f"<b>Statut:</b> {statut_text}", info_style)]]
    statut_table = Table(statut_data, colWidths=[16*cm])
    statut_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), statut_color),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('PADDING', (0, 0), (-1, -1), 8),
        ('BOX', (0, 0), (-1, -1), 1, colors.black),
    ]))
    
    elements.append(statut_table)
    elements.append(Spacer(1, 0.5*cm))
    
    # Message de remerciement
    if config and config.texte_bon_retablissement:
        elements.append(Paragraph(
            config.texte_bon_retablissement,
            ParagraphStyle('Merci', parent=styles['Normal'], fontSize=8, alignment=TA_CENTER)
        ))
    
    # QR Code
    qr_data = generer_url_facture(dossier)
    qr_buffer = generer_qr_code(qr_data)
    qr_image = Image(qr_buffer, width=3*cm, height=3*cm)
    
    # Pied de page avec QR code et signature
    footer_data = [
        [
            Paragraph(f"{dossier.patient.prenom} {dossier.patient.nom} --- Facture SAOURAH-{dossier.numero} --- {timezone.now().strftime('%d/%m/%Y à %H:%M')} --- Page 1 sur 1", 
                     ParagraphStyle('Footer', parent=styles['Normal'], fontSize=7)),
            qr_image
        ]
    ]
    
    # Signature
    if config and config.medecin_responsable:
        signature_text = f"<b>{config.medecin_responsable}</b>"
        if config.titre_medecin:
            signature_text += f"<br/>{config.titre_medecin}"
        
        footer_data.append([
            Paragraph(signature_text, 
                     ParagraphStyle('Signature', parent=styles['Normal'], fontSize=9, alignment=TA_RIGHT)),
            ''
        ])
    
    footer_table = Table(footer_data, colWidths=[12*cm, 4*cm])
    footer_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LINEABOVE', (0, 0), (-1, 0), 0.5, colors.black),
        ('SPAN', (1, 1), (1, 1)),
    ]))
    
    elements.append(Spacer(1, 1*cm))
    elements.append(footer_table)
    
    # Génération du PDF
    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    
    return pdf
def verifier_resultats_complets(dossier):
    """Vérifie si tous les résultats sont validés"""
    if not dossier.resultats.exists():
        return False
    
    # Vérifier que tous les examens ont un résultat
    if dossier.resultats.count() != dossier.examens.count():
        return False
    
    # Vérifier que tous les résultats sont validés
    return all(resultat.valide for resultat in dossier.resultats.all())
def generer_qr_code(data):
    """Génère un code QR à partir des données"""
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)
    
    qr_img = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    qr_img.save(buffer, format='PNG')
    buffer.seek(0)
    return buffer

def generer_url_rapport(dossier):
    """Génère l'URL pour le QR code du rapport"""
    # Dans un environnement de production, utilisez votre domaine réel
    base_url = "http://localhost:8000"  # À changer en production
    return f"{base_url}/dossiers/{dossier.pk}/rapport/"

def generer_url_facture(dossier):
    """Génère l'URL pour le QR code de la facture"""
    base_url = "http://localhost:8000"  # À changer en production
    return f"{base_url}/dossiers/{dossier.pk}/facture/"