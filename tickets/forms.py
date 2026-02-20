# tickets/forms.py
from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Ticket, Commentaire, Utilisateur, Categorie  

class TicketForm(forms.ModelForm):
    class Meta:
        model = Ticket
        fields = ['titre', 'description', 'type_probleme', 'priorite', 'categorie']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 4}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['categorie'].queryset = Categorie.objects.all()
        self.fields['categorie'].required = False

class CommentaireForm(forms.ModelForm):
    class Meta:
        model = Commentaire
        fields = ['contenu']
        widgets = {
            'contenu': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Votre commentaire...'}),
        }
        labels = {
            'contenu': '',
        }

class InscriptionForm(UserCreationForm):
    """Formulaire d'inscription"""
    email = forms.EmailField(required=True, label="Email")
    telephone = forms.CharField(max_length=15, required=False, label="Téléphone")
    departement = forms.CharField(max_length=100, required=False, label="Département")
    
    class Meta:
        model = Utilisateur
        fields = ['username', 'email', 'first_name', 'last_name', 
                 'telephone', 'departement', 'password1', 'password2']
        labels = {
            'username': "Nom d'utilisateur",
            'first_name': "Prénom",
            'last_name': "Nom",
        }
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.role = 'demandeur'  # Par défaut
        if commit:
            user.save()
        return user
class UserProfileForm(forms.ModelForm):
    class Meta:
        model = Utilisateur
        fields = ['first_name', 'last_name', 'email', 'telephone', 'departement']