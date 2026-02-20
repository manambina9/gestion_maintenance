# tickets/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Utilisateur, Ticket, Commentaire, Categorie, Notification

class UtilisateurAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_superuser')
    fieldsets = UserAdmin.fieldsets + (
        ('Informations supplémentaires', {
            'fields': ('role', 'telephone', 'departement')
        }),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Informations supplémentaires', {
            'fields': ('role', 'telephone', 'departement')
        }),
    )

class TicketAdmin(admin.ModelAdmin):
    list_display = ('id', 'titre', 'createur', 'technicien', 'type_probleme', 'priorite', 'statut', 'date_creation')
    list_filter = ('statut', 'priorite', 'type_probleme', 'date_creation')
    search_fields = ('titre', 'description')
    date_hierarchy = 'date_creation'
    raw_id_fields = ('createur', 'technicien')
    list_per_page = 20

class CommentaireAdmin(admin.ModelAdmin):
    list_display = ('ticket', 'auteur', 'date_creation')
    list_filter = ('date_creation',)
    search_fields = ('contenu',)
    raw_id_fields = ('ticket', 'auteur')

class CategorieAdmin(admin.ModelAdmin):
    list_display = ('nom', 'description')
    search_fields = ('nom',)

class NotificationAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'message', 'lu', 'date_creation')
    list_filter = ('lu', 'date_creation')
    search_fields = ('message',)
    raw_id_fields = ('utilisateur',)

# Enregistrement des modèles
admin.site.register(Utilisateur, UtilisateurAdmin)
admin.site.register(Ticket, TicketAdmin)
admin.site.register(Commentaire, CommentaireAdmin)
admin.site.register(Categorie, CategorieAdmin)
admin.site.register(Notification, NotificationAdmin)