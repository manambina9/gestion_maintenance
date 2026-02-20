# tickets/urls.py
from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # URLs d'authentification
    path('', views.tableau_de_bord, name='tableau_de_bord'),
    path('login/', auth_views.LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('inscription/', views.inscription, name='inscription'),  # <-- Vérifiez que cette ligne est présente
    path('profil/', views.profil, name='profil'),
    
    # URLs des tickets
    path('tickets/', views.liste_tickets, name='liste_tickets'),
    path('tickets/creer/', views.creer_ticket, name='creer_ticket'),
    path('tickets/<int:ticket_id>/', views.detail_ticket, name='detail_ticket'),
    path('tickets/<int:ticket_id>/modifier/', views.modifier_ticket, name='modifier_ticket'),
    path('tickets/<int:ticket_id>/statut/', views.changer_statut_ticket, name='changer_statut_ticket'),
    path('tickets/<int:ticket_id>/assigner/', views.assigner_technicien, name='assigner_technicien'),
    
    # URLs des notifications
    path('notifications/', views.notifications, name='notifications'),
]