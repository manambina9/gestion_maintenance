from django.test import TestCase

# tickets/tests.py
from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.urls import reverse
from .models import Ticket, Categorie, Commentaire

User = get_user_model()

class TicketModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            email='test@example.com'
        )
        self.categorie = Categorie.objects.create(
            nom='Test Cat',
            description='Test Description'
        )
        
    def test_creation_ticket(self):
        ticket = Ticket.objects.create(
            titre='Test Ticket',
            description='Test Description',
            type_probleme='materiel',
            priorite='moyenne',
            createur=self.user,
            categorie=self.categorie
        )
        
        self.assertEqual(ticket.titre, 'Test Ticket')
        self.assertEqual(ticket.statut, 'en_attente')
        self.assertEqual(str(ticket), f"#{ticket.id} - Test Ticket")

class TicketViewTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            password='testpass123',
            email='test@example.com'
        )
        self.admin = User.objects.create_superuser(
            username='admin',
            password='admin123',
            email='admin@example.com',
            role='admin'
        )
        
    def test_acces_tableau_bord_non_authentifie(self):
        response = self.client.get(reverse('tableau_de_bord'))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('tableau_de_bord')}")
    
    def test_acces_tableau_bord_authentifie(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.get(reverse('tableau_de_bord'))
        self.assertEqual(response.status_code, 200)
    
    def test_creation_ticket(self):
        self.client.login(username='testuser', password='testpass123')
        response = self.client.post(reverse('creer_ticket'), {
            'titre': 'Ticket de test',
            'description': 'Description test',
            'type_probleme': 'materiel',
            'priorite': 'moyenne'
        })
        self.assertEqual(response.status_code, 302)  # Redirection après création
        self.assertEqual(Ticket.objects.count(), 1)