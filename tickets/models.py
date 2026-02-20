# tickets/models.py
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

class Utilisateur(AbstractUser):
    ROLE_CHOICES = (
        ('demandeur', 'Employé/Étudiant'),
        ('technicien', 'Technicien'),
        ('admin', 'Administrateur'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='demandeur')
    telephone = models.CharField(max_length=15, blank=True)
    departement = models.CharField(max_length=100, blank=True)
    
    def __str__(self):
        return f"{self.username} - {self.get_role_display()}"

class Categorie(models.Model):
    nom = models.CharField(max_length=50)
    description = models.TextField(blank=True)
    
    def __str__(self):
        return self.nom
    
    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"

class Ticket(models.Model):
    PRIORITE_CHOICES = (
        ('faible', 'Faible'),
        ('moyenne', 'Moyenne'),
        ('elevee', 'Élevée'),
    )
    
    STATUT_CHOICES = (
        ('en_attente', 'En attente'),
        ('en_cours', 'En cours'),
        ('resolu', 'Résolu'),
        ('ferme', 'Fermé'),
    )
    
    TYPE_PROBLEME_CHOICES = (
        ('materiel', 'Matériel'),
        ('logiciel', 'Logiciel'),
        ('reseau', 'Réseau'),
        ('autre', 'Autre'),
    )
    
    titre = models.CharField(max_length=200)
    description = models.TextField()
    type_probleme = models.CharField(max_length=20, choices=TYPE_PROBLEME_CHOICES)
    priorite = models.CharField(max_length=20, choices=PRIORITE_CHOICES, default='moyenne')
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    date_resolution = models.DateTimeField(null=True, blank=True)
    
    createur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='tickets_crees')
    technicien = models.ForeignKey(Utilisateur, on_delete=models.SET_NULL, null=True, blank=True, related_name='tickets_assignes')
    categorie = models.ForeignKey(Categorie, on_delete=models.SET_NULL, null=True, blank=True)
    
    def __str__(self):
        return f"#{self.id} - {self.titre}"
    
    class Meta:
        ordering = ['-date_creation']

class Commentaire(models.Model):
    ticket = models.ForeignKey(Ticket, on_delete=models.CASCADE, related_name='commentaires')
    auteur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE)
    contenu = models.TextField()
    date_creation = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"Commentaire de {self.auteur.username} sur #{self.ticket.id}"

class Notification(models.Model):
    utilisateur = models.ForeignKey(Utilisateur, on_delete=models.CASCADE, related_name='notifications')
    message = models.CharField(max_length=255)
    lu = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True)
    lien = models.CharField(max_length=200, blank=True)
    
    class Meta:
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"Notification pour {self.utilisateur.username}: {self.message[:50]}"