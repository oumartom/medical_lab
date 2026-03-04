from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm, mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from django.utils import timezone
import qrcode
import os
from django.conf import settings
from .models import get_configuration_active
import pytz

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
    
    # Fuseau horaire local
    local_tz = pytz.timezone('Africa/Ndjamena')
    now_local = timezone.now().astimezone(local_tz)
    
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
        [Paragraph(f"Enregistré le: {dossier.date_creation.astimezone(local_tz).strftime('%d/%m/%Y à %H:%M')}", patient_style)],
        [Paragraph(f"Imprimé le: {now_local.strftime('%d/%m/%Y à %H:%M')}", patient_style)]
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
        categorie_style = ParagraphStyle(
            'Section', 
            parent=styles['Heading2'], 
            fontSize=12, 
            spaceBefore=12, 
            spaceAfter=8,
            alignment=TA_CENTER,
            textColor=colors.HexColor('#2c3e50'),
            fontName='Helvetica-Bold'
        )
        elements.append(Paragraph(f"━━━━━ {categorie.nom.upper()} ━━━━━", categorie_style))
        elements.append(Spacer(1, 0.3*cm))
        
        examens_categorie = dossier.resultats.filter(examen__categorie=categorie)
        
        data = [['Examen', 'Résultat', 'Unités', 'Normes', 'Remarques']]
        
        for resultat in examens_categorie:
            examen = resultat.examen
            
            # --- CAS 1: examen avec sous-résultats ---
            if hasattr(resultat, 'sous_resultats') and resultat.sous_resultats.exists():
                for sous in resultat.sous_resultats.all():
                    remarque = ''
                    valeur_resultat = str(sous.valeur) if sous.valeur else ''
                    
                    if sous.valeur:
                        try:
                            valeur_num = float(str(sous.valeur).replace(',', '.'))
                            if sous.sous_element.valeur_min is not None and sous.sous_element.valeur_max is not None:
                                if valeur_num < sous.sous_element.valeur_min:
                                    remarque = 'LOW'
                                elif valeur_num > sous.sous_element.valeur_max:
                                    remarque = 'HIGH'
                                else:
                                    remarque = 'NORMAL'
                        except:
                            pass
                    
                    normes = ''
                    if sous.sous_element.valeur_min is not None or sous.sous_element.valeur_max is not None:
                        min_val = str(sous.sous_element.valeur_min) if sous.sous_element.valeur_min is not None else ''
                        max_val = str(sous.sous_element.valeur_max) if sous.sous_element.valeur_max is not None else ''
                        if min_val or max_val:
                            normes = f"{min_val} - {max_val}"
                    
                    row = [
                        sous.sous_element.nom,
                        valeur_resultat,
                        sous.sous_element.unite_mesure or '',
                        normes,
                        remarque
                    ]
                    data.append(row)
            
            # --- CAS 2: examen simple ---
            else:
                remarque = ''
                valeur_resultat = str(resultat.valeur).strip() if resultat.valeur else ''
                
                # Pour sérologie
                if categorie.nom.upper() in ['SÉROLOGIE', 'SEROLOGIE', 'IMMUNOLOGIE', 'IMMUNO-SÉROLOGIE', 'SEROLOGIES']:
                    if resultat.valeur:
                        valeur_lower = str(resultat.valeur).lower().strip()
                        if 'positif' in valeur_lower or 'positive' in valeur_lower:
                            remarque = 'POSITIF'
                        elif 'negatif' in valeur_lower or 'negative' in valeur_lower or 'négatif' in valeur_lower or 'négative' in valeur_lower:
                            remarque = 'NÉGATIF'
                        elif valeur_lower in ['+', '++', '+++']:
                            remarque = 'POSITIF'
                        elif valeur_lower == '-':
                            remarque = 'NÉGATIF'
                        else:
                            try:
                                valeur_num = float(valeur_lower.replace(',', '.'))
                                if examen.valeur_min is not None and examen.valeur_max is not None:
                                    if valeur_num < examen.valeur_min:
                                        remarque = 'POSITIF'
                                    elif valeur_num > examen.valeur_max:
                                        remarque = 'POSITIF'
                                    else:
                                        remarque = 'NÉGATIF'
                            except:
                                if any(word in valeur_lower for word in ['non', 'absent', 'aucun']):
                                    remarque = 'NÉGATIF'
                                elif any(word in valeur_lower for word in ['présent', 'present', 'détecté', 'detecte']):
                                    remarque = 'POSITIF'
                
                # Pour biochimie et autres
                else:
                    if resultat.valeur:
                        try:
                            valeur_num = float(str(resultat.valeur).replace(',', '.'))
                            if examen.valeur_min is not None and examen.valeur_max is not None:
                                if valeur_num < examen.valeur_min:
                                    remarque = 'LOW'
                                elif valeur_num > examen.valeur_max:
                                    remarque = 'HIGH'
                                else:
                                    remarque = 'NORMAL'
                        except ValueError:
                            pass
                
                normes = ''
                if examen.valeur_min is not None or examen.valeur_max is not None:
                    min_val = str(examen.valeur_min) if examen.valeur_min is not None else ''
                    max_val = str(examen.valeur_max) if examen.valeur_max is not None else ''
                    if min_val or max_val:
                        normes = f"{min_val} - {max_val}"
                
                examen_row = [
                    examen.nom,
                    valeur_resultat,
                    examen.unite_mesure or '',
                    normes,
                    remarque
                ]
                data.append(examen_row)
         
        # Créer le tableau
        table = Table(data, colWidths=[5*cm, 3*cm, 2.5*cm, 3*cm, 2.5*cm])
        style = [
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('ALIGN', (1, 1), (-1, -1), 'CENTER'),
            ('ALIGN', (0, 1), (0, -1), 'LEFT'),
            ('PADDING', (0, 0), (-1, -1), 6),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')
        ]
        
        for i in range(1, len(data)):
            style.append(('FONTNAME', (1, i), (1, i), 'Helvetica-Bold'))
            remarque = data[i][4]
            if remarque in ['LOW', 'HIGH', 'POSITIF']:
                style.append(('BACKGROUND', (1, i), (1, i), colors.HexColor('#ffcccc')))
                style.append(('TEXTCOLOR', (4, i), (4, i), colors.red))
                style.append(('FONTNAME', (4, i), (4, i), 'Helvetica-Bold'))
            elif remarque in ['NORMAL', 'NÉGATIF']:
                style.append(('TEXTCOLOR', (4, i), (4, i), colors.green))
                style.append(('FONTNAME', (4, i), (4, i), 'Helvetica-Bold'))
        
        table.setStyle(TableStyle(style))
        elements.append(table)
        elements.append(Spacer(1, 0.5*cm))
    
    # --- CONCLUSION MÉDICALE PERSONNALISÉE ---
    if hasattr(dossier, 'conclusion_medicale') and dossier.conclusion_medicale and dossier.conclusion_medicale.strip():
        elements.append(Spacer(1, 0.3*cm))
        
        conclusion_titre_style = ParagraphStyle(
            'ConclusionTitre',
            parent=styles['Heading3'],
            fontSize=11,
            alignment=TA_LEFT,
            textColor=colors.HexColor('#2c3e50'),
            fontName='Helvetica-Bold',
            spaceAfter=8,
            leftIndent=10
        )
        
        conclusion_texte_style = ParagraphStyle(
            'ConclusionTexte',
            parent=styles['Normal'],
            fontSize=10,
            alignment=TA_JUSTIFY,
            textColor=colors.HexColor('#34495e'),
            leftIndent=15,
            rightIndent=15,
            spaceAfter=12,
            leading=14
        )
        
        elements.append(Paragraph("<b>CONCLUSION ET RECOMMANDATIONS DU MÉDECIN :</b>", conclusion_titre_style))
        elements.append(Paragraph(dossier.conclusion_medicale, conclusion_texte_style))
    
    # --- QR code + Signature ---
    qr_data = generer_url_rapport(dossier)
    qr_buffer = generer_qr_code(qr_data)
    qr_image = Image(qr_buffer, width=3*cm, height=3*cm)
    
    footer_data = [[
        Paragraph(f"{dossier.patient.prenom} {dossier.patient.nom} --- SAOURAH-{dossier.numero} --- {now_local.strftime('%d/%m/%Y à %H:%M')}", 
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
    
    # Message de rétablissement en bas de page (petite police)
    elements.append(Spacer(1, 0.3*cm))
    souhait_style = ParagraphStyle(
        'Souhait',
        parent=styles['Normal'],
        fontSize=8,
        alignment=TA_CENTER,
        textColor=colors.HexColor('#7f8c8d'),
        fontName='Helvetica-Oblique'
    )
    elements.append(Paragraph("L'équipe du Laboratoire Saourah vous souhaite un bon rétablissement.", souhait_style))
    
    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf


def generer_facture_pdf(dossier):
    config = get_configuration_active()
    buffer = BytesIO()
    # Fuseau horaire pour N'Djamena
    tchad_tz = pytz.timezone('Africa/Ndjamena')
    maintenant = timezone.now().astimezone(tchad_tz)  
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
    
    header_style = ParagraphStyle('Header', parent=styles['Normal'], fontSize=10, alignment=TA_CENTER, spaceAfter=6)
    title_style = ParagraphStyle('Title', parent=styles['Heading1'], fontSize=14, alignment=TA_CENTER, textColor=colors.black, spaceAfter=12, spaceBefore=12)
    info_style = ParagraphStyle('Info', parent=styles['Normal'], fontSize=9, alignment=TA_LEFT)
    
    # En-tête avec logo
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
    
    # Titre
    elements.append(Paragraph(f"FACTURE N°: <b>SAOURAH-{dossier.numero}</b>", title_style))
    elements.append(Spacer(1, 0.3*cm))
    
    # Infos patient
    patient_info_data = [
        [Paragraph(f"<b>{dossier.patient.prenom} {dossier.patient.nom}</b>", info_style), 
         Paragraph(f"<b>Date:</b> {dossier.date_creation.strftime('%d/%m/%Y à %H:%M')}", info_style)],
        [Paragraph(f"Sexe: {dossier.patient.get_sexe_display()} - Âge: {dossier.patient.age} ans", info_style),
         Paragraph(f"<b>Imprimé le:</b> {maintenant.strftime('%d/%m/%Y à %H:%M')}", info_style)],
        [Paragraph(f"Tél: {dossier.patient.telephone}", info_style), ''],
    ]
    
    patient_info_table = Table(patient_info_data, colWidths=[8*cm, 8*cm])
    patient_info_table.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP')]))
    
    elements.append(patient_info_table)
    elements.append(Spacer(1, 0.5*cm))
    
    sep_line = Table([['']], colWidths=[16*cm])
    sep_line.setStyle(TableStyle([('LINEABOVE', (0, 0), (-1, 0), 1, colors.black)]))
    elements.append(sep_line)
    elements.append(Spacer(1, 0.3*cm))
    
    elements.append(Paragraph("------------ DÉTAIL DES PRESTATIONS ------------",
        ParagraphStyle('Section', parent=styles['Heading2'], fontSize=11, alignment=TA_CENTER, spaceAfter=6)))
    elements.append(Spacer(1, 0.3*cm))
    
    # Tableau des examens
    data = [['Examen', 'Code', 'Prix unitaire', 'Quantité', 'Total']]
    
    for examen in dossier.examens.all():
        data.append([
            examen.nom,
            examen.code,
            f"{examen.prix:,.0f} FCFA",
            "1",
            f"{examen.prix:,.0f} FCFA"
        ])
    
    # Ligne totale (SANS ligne vide avant)
    data.append(['', '', '', 'TOTAL À PAYER', f"{dossier.montant_total:,.0f} FCFA"])
    
    montant_paye = getattr(dossier, 'montant_paye', 0) or 0
    monnaie_a_rendre = montant_paye - dossier.montant_total if montant_paye > dossier.montant_total else 0
    
    if montant_paye > 0:
        data.append(['', '', '', 'MONTANT PAYÉ', f"{montant_paye:,.0f} FCFA"])
    
    if monnaie_a_rendre > 0:
        data.append(['', '', '', 'MONNAIE À RENDRE', f"{monnaie_a_rendre:,.0f} FCFA"])
    
    nb_lignes_totales = len(data)
    ligne_total = nb_lignes_totales - (2 if monnaie_a_rendre > 0 else 1 if montant_paye > 0 else 1)
    
    table = Table(data, colWidths=[5*cm, 2.5*cm, 3*cm, 2.5*cm, 3*cm])
    
    table_styles = [
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
        ('ALIGN', (0, 1), (1, ligne_total-1), 'LEFT'),
        ('ALIGN', (2, 1), (-1, ligne_total-1), 'RIGHT'),
        ('FONTSIZE', (0, 1), (-1, ligne_total-1), 8),
        ('TOPPADDING', (0, 1), (-1, ligne_total-1), 8),
        ('BOTTOMPADDING', (0, 1), (-1, ligne_total-1), 8),
        ('GRID', (0, 0), (-1, ligne_total-1), 0.5, colors.grey),
        ('BOX', (0, 0), (-1, -1), 1, colors.black),
    ]
    
    table_styles.extend([
        ('BACKGROUND', (0, ligne_total), (-1, ligne_total), colors.HexColor('#e74c3c')),
        ('TEXTCOLOR', (0, ligne_total), (-1, ligne_total), colors.white),
        ('FONTNAME', (0, ligne_total), (-1, ligne_total), 'Helvetica-Bold'),
        ('FONTSIZE', (0, ligne_total), (-1, ligne_total), 10),
        ('ALIGN', (0, ligne_total), (-1, ligne_total), 'RIGHT'),
        ('TOPPADDING', (0, ligne_total), (-1, ligne_total), 10),
        ('BOTTOMPADDING', (0, ligne_total), (-1, ligne_total), 10),
        ('LINEABOVE', (0, ligne_total), (-1, ligne_total), 1.5, colors.black),
    ])
    
    if montant_paye > 0:
        table_styles.extend([
            ('BACKGROUND', (0, ligne_total+1), (-1, ligne_total+1), colors.HexColor('#2ecc71')),
            ('TEXTCOLOR', (0, ligne_total+1), (-1, ligne_total+1), colors.white),
            ('FONTNAME', (0, ligne_total+1), (-1, ligne_total+1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, ligne_total+1), (-1, ligne_total+1), 9),
            ('ALIGN', (0, ligne_total+1), (-1, ligne_total+1), 'RIGHT'),
            ('TOPPADDING', (0, ligne_total+1), (-1, ligne_total+1), 8),
            ('BOTTOMPADDING', (0, ligne_total+1), (-1, ligne_total+1), 8),
        ])
    
    if monnaie_a_rendre > 0:
        table_styles.extend([
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#f39c12')),
            ('TEXTCOLOR', (0, -1), (-1, -1), colors.white),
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
    
    # Message de remerciement (SANS STATUT)
    if config and config.texte_bon_retablissement:
        elements.append(Paragraph(config.texte_bon_retablissement,
            ParagraphStyle('Merci', parent=styles['Normal'], fontSize=9, alignment=TA_CENTER, 
                          textColor=colors.HexColor('#2c3e50'), spaceAfter=10)))
    
    # QR Code et signature
    qr_data = generer_url_facture(dossier)
    qr_buffer = generer_qr_code(qr_data)
    qr_image = Image(qr_buffer, width=3*cm, height=3*cm)
    
    footer_data = [[
        Paragraph(f"{dossier.patient.prenom} {dossier.patient.nom} --- Facture SAOURAH-{dossier.numero} --- {maintenant.strftime('%d/%m/%Y à %H:%M')}", 
                 ParagraphStyle('Footer', parent=styles['Normal'], fontSize=7)),
        qr_image
    ]]
    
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
    
    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf


def verifier_resultats_complets(dossier):
    """Vérifie si tous les résultats sont validés"""
    if not dossier.resultats.exists():
        return False
    
    if dossier.resultats.count() != dossier.examens.count():
        return False
    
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
    base_url = "http://localhost:8000"
    return f"{base_url}/dossiers/{dossier.pk}/rapport/"


def generer_url_facture(dossier):
    """Génère l'URL pour le QR code de la facture"""
    base_url = "http://localhost:8000"
    return f"{base_url}/dossiers/{dossier.pk}/facture/"




