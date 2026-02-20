# tickets/management/commands/init_data.py
from django.core.management.base import BaseCommand
from tickets.models import Categorie, Utilisateur
from django.contrib.auth.hashers import make_password

class Command(BaseCommand):
    help = 'Initialise les données de base'

    def handle(self, *args, **kwargs):
        # Création des catégories
        categories = [
            {'nom': 'Matériel', 'description': 'Problèmes liés au matériel informatique (ordinateur, imprimante, etc.)'},
            {'nom': 'Logiciel', 'description': 'Problèmes liés aux logiciels et applications'},
            {'nom': 'Réseau', 'description': 'Problèmes de connexion réseau ou internet'},
            {'nom': 'Sécurité', 'description': 'Problèmes de sécurité, antivirus, accès'},
            {'nom': 'Compte utilisateur', 'description': 'Problèmes de compte, mot de passe, droits'},
        ]
        
        for cat in categories:
            Categorie.objects.get_or_create(
                nom=cat['nom'],
                defaults={'description': cat['description']}
            )
        
        self.stdout.write(self.style.SUCCESS('Catégories créées avec succès'))
        
        # Création d'un super admin
        if not Utilisateur.objects.filter(username='admin').exists():
            admin = Utilisateur.objects.create_superuser(
                username='admin',
                email='admin@example.com',
                password='admin123',
                role='admin',
                first_name='Admin',
                last_name='System'
            )
            self.stdout.write(self.style.SUCCESS('Admin créé avec succès'))