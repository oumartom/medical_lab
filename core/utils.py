from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from django.utils import timezone

def generer_facture_pdf(dossier):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
    
    elements = []
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    elements.append(Paragraph("FACTURE", title_style))
    elements.append(Spacer(1, 0.5*cm))
    
    info_style = styles['Normal']
    elements.append(Paragraph(f"<b>Numéro de facture:</b> {dossier.numero}", info_style))
    elements.append(Paragraph(f"<b>Date:</b> {dossier.date_creation.strftime('%d/%m/%Y %H:%M')}", info_style))
    elements.append(Spacer(1, 0.5*cm))
    
    elements.append(Paragraph("<b>INFORMATIONS PATIENT</b>", styles['Heading2']))
    elements.append(Paragraph(f"Nom: {dossier.patient.nom} {dossier.patient.prenom}", info_style))
    elements.append(Paragraph(f"Âge: {dossier.patient.age} ans", info_style))
    elements.append(Paragraph(f"Sexe: {dossier.patient.get_sexe_display()}", info_style))
    elements.append(Paragraph(f"Téléphone: {dossier.patient.telephone}", info_style))
    elements.append(Spacer(1, 0.7*cm))
    
    elements.append(Paragraph("<b>EXAMENS DEMANDÉS</b>", styles['Heading2']))
    elements.append(Spacer(1, 0.3*cm))
    
    data = [['Code', 'Examen', 'Prix (FCFA)']]
    
    for examen in dossier.examens.all():
        data.append([
            examen.code,
            examen.nom,
            f"{examen.prix:,.0f}".replace(',', ' ')
        ])
    
    data.append(['', 'TOTAL', f"{dossier.montant_total:,.0f}".replace(',', ' ')])
    
    table = Table(data, colWidths=[3*cm, 10*cm, 4*cm])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('ALIGN', (2, 0), (2, -1), 'RIGHT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#ecf0f1')),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
        ('TOPPADDING', (0, 1), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
    ]))
    
    elements.append(table)
    elements.append(Spacer(1, 1*cm))
    
    statut_paiement = "Payé" if dossier.statut_paiement == 'paye' else "En attente de paiement"
    elements.append(Paragraph(f"<b>Statut:</b> {statut_paiement}", info_style))
    
    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf

def generer_rapport_pdf(dossier):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=2*cm, leftMargin=2*cm, topMargin=2*cm, bottomMargin=2*cm)
    
    elements = []
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=30,
        alignment=TA_CENTER
    )
    
    elements.append(Paragraph("RAPPORT D'ANALYSES MÉDICALES", title_style))
    elements.append(Spacer(1, 0.5*cm))
    
    info_style = styles['Normal']
    elements.append(Paragraph(f"<b>Numéro de dossier:</b> {dossier.numero}", info_style))
    elements.append(Paragraph(f"<b>Date:</b> {timezone.now().strftime('%d/%m/%Y %H:%M')}", info_style))
    elements.append(Spacer(1, 0.5*cm))
    
    elements.append(Paragraph("<b>INFORMATIONS PATIENT</b>", styles['Heading2']))
    elements.append(Paragraph(f"Nom: {dossier.patient.nom} {dossier.patient.prenom}", info_style))
    elements.append(Paragraph(f"Âge: {dossier.patient.age} ans", info_style))
    elements.append(Paragraph(f"Sexe: {dossier.patient.get_sexe_display()}", info_style))
    elements.append(Spacer(1, 0.7*cm))
    
    elements.append(Paragraph("<b>RÉSULTATS DES ANALYSES</b>", styles['Heading2']))
    elements.append(Spacer(1, 0.3*cm))
    
    for resultat in dossier.resultats.all():
        elements.append(Paragraph(f"<b>{resultat.examen.nom} ({resultat.examen.code})</b>", styles['Heading3']))
        elements.append(Paragraph(f"Résultat: {resultat.valeur}", info_style))
        if resultat.commentaire:
            elements.append(Paragraph(f"Commentaire: {resultat.commentaire}", info_style))
        if resultat.valide:
            elements.append(Paragraph(f"Validé par: {resultat.valide_par.get_full_name()} le {resultat.date_validation.strftime('%d/%m/%Y %H:%M')}", info_style))
        elements.append(Spacer(1, 0.5*cm))
    
    doc.build(elements)
    pdf = buffer.getvalue()
    buffer.close()
    return pdf
