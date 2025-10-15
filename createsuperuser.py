#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'medical_lab.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import UserProfile

if not User.objects.filter(username='admin').exists():
    admin = User.objects.create_superuser(
        username='admin',
        email='admin@cabinet.com',
        password='admin123',
        first_name='Admin',
        last_name='Cabinet'
    )
    UserProfile.objects.create(user=admin, role='admin', telephone='0000000000')
    print("Superutilisateur créé: admin / admin123")
else:
    print("Superutilisateur déjà existant")

if not User.objects.filter(username='caissier').exists():
    caissier = User.objects.create_user(
        username='caissier',
        email='caissier@cabinet.com',
        password='caissier123',
        first_name='Caissier',
        last_name='Test'
    )
    UserProfile.objects.create(user=caissier, role='caissier', telephone='1111111111')
    print("Caissier créé: caissier / caissier123")

if not User.objects.filter(username='laborantin').exists():
    laborantin = User.objects.create_user(
        username='laborantin',
        email='laborantin@cabinet.com',
        password='laborantin123',
        first_name='Laborantin',
        last_name='Test'
    )
    UserProfile.objects.create(user=laborantin, role='laborantin', telephone='2222222222')
    print("Laborantin créé: laborantin / laborantin123")
