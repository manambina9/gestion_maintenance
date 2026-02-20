# tickets/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth import get_user_model
from django.contrib import messages
from django.db.models import Q, Count
from django.utils import timezone
from .models import Ticket, Commentaire, Notification, Categorie
from .forms import TicketForm, CommentaireForm, InscriptionForm, UserProfileForm

Utilisateur = get_user_model()

@login_required
def tableau_de_bord(request):
    user = request.user
    
    if user.role == 'admin':
        tickets = Ticket.objects.all()
        stats = {
            'total': tickets.count(),
            'en_attente': tickets.filter(statut='en_attente').count(),
            'en_cours': tickets.filter(statut='en_cours').count(),
            'resolu': tickets.filter(statut='resolu').count(),
        }
        tickets_recents = tickets.order_by('-date_creation')[:10]
        
    elif user.role == 'technicien':
        tickets = Ticket.objects.filter(
            Q(technicien=user) | Q(statut='en_attente')
        ).distinct()
        stats = {
            'assignes': Ticket.objects.filter(technicien=user).count(),
            'en_cours': Ticket.objects.filter(technicien=user, statut='en_cours').count(),
            'resolus': Ticket.objects.filter(technicien=user, statut='resolu').count(),
        }
        tickets_recents = tickets.order_by('-date_creation')[:10]
        
    else:  # demandeur
        tickets = Ticket.objects.filter(createur=user)
        stats = {
            'total': tickets.count(),
            'en_cours': tickets.filter(statut__in=['en_attente', 'en_cours']).count(),
            'resolus': tickets.filter(statut='resolu').count(),
        }
        tickets_recents = tickets.order_by('-date_creation')[:10]
    
    notifications = Notification.objects.filter(utilisateur=user, lu=False)
    
    context = {
        'tickets_recents': tickets_recents,
        'stats': stats,
        'notifications': notifications,
    }
    return render(request, 'tickets/tableau_de_bord.html', context)

@login_required
def liste_tickets(request):
    user = request.user
    statut = request.GET.get('statut', '')
    priorite = request.GET.get('priorite', '')
    recherche = request.GET.get('recherche', '')
    
    if user.role == 'admin':
        tickets = Ticket.objects.all()
    elif user.role == 'technicien':
        tickets = Ticket.objects.filter(
            Q(technicien=user) | Q(statut='en_attente')
        ).distinct()
    else:
        tickets = Ticket.objects.filter(createur=user)
    
    if statut:
        tickets = tickets.filter(statut=statut)
    if priorite:
        tickets = tickets.filter(priorite=priorite)
    if recherche:
        tickets = tickets.filter(
            Q(titre__icontains=recherche) | 
            Q(description__icontains=recherche)
        )
    
    tickets = tickets.order_by('-date_creation')
    
    context = {
        'tickets': tickets,
        'statut_actuel': statut,
        'priorite_actuelle': priorite,
        'recherche': recherche,
    }
    return render(request, 'tickets/liste_tickets.html', context)

@login_required
def detail_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    
    # Vérification des permissions
    if not (request.user.role == 'admin' or 
            request.user == ticket.createur or 
            request.user == ticket.technicien):
        messages.error(request, "Vous n'avez pas accès à ce ticket.")
        return redirect('tableau_de_bord')
    
    if request.method == 'POST':
        form = CommentaireForm(request.POST)
        if form.is_valid():
            commentaire = form.save(commit=False)
            commentaire.ticket = ticket
            commentaire.auteur = request.user
            commentaire.save()
            
            # Notification
            if request.user != ticket.createur:
                Notification.objects.create(
                    utilisateur=ticket.createur,
                    message=f"Nouveau commentaire sur votre ticket #{ticket.id}",
                    lien=f"/tickets/{ticket.id}/"
                )
            
            messages.success(request, "Commentaire ajouté avec succès.")
            return redirect('detail_ticket', ticket_id=ticket.id)
    else:
        form = CommentaireForm()
    
    context = {
        'ticket': ticket,
        'form': form,
        'commentaires': ticket.commentaires.all(),
    }
    return render(request, 'tickets/detail_ticket.html', context)

@login_required
def creer_ticket(request):
    if request.method == 'POST':
        form = TicketForm(request.POST)
        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.createur = request.user
            ticket.save()
            
            # Notification aux admins et techniciens
            admins_techs = Utilisateur.objects.filter(
                role__in=['admin', 'technicien']
            )
            for user in admins_techs:
                Notification.objects.create(
                    utilisateur=user,
                    message=f"Nouveau ticket #{ticket.id} créé par {request.user.username}",
                    lien=f"/tickets/{ticket.id}/"
                )
            
            messages.success(request, "Ticket créé avec succès.")
            return redirect('detail_ticket', ticket_id=ticket.id)
    else:
        form = TicketForm()
    
    return render(request, 'tickets/creer_ticket.html', {'form': form})

@login_required
def modifier_ticket(request, ticket_id):
    ticket = get_object_or_404(Ticket, id=ticket_id)
    
    if not (request.user.role == 'admin' or request.user == ticket.createur):
        messages.error(request, "Vous n'êtes pas autorisé à modifier ce ticket.")
        return redirect('detail_ticket', ticket_id=ticket.id)
    
    if request.method == 'POST':
        form = TicketForm(request.POST, instance=ticket)
        if form.is_valid():
            form.save()
            messages.success(request, "Ticket modifié avec succès.")
            return redirect('detail_ticket', ticket_id=ticket.id)
    else:
        form = TicketForm(instance=ticket)
    
    return render(request, 'tickets/modifier_ticket.html', {'form': form, 'ticket': ticket})

@login_required
def changer_statut_ticket(request, ticket_id):
    if request.method == 'POST':
        ticket = get_object_or_404(Ticket, id=ticket_id)
        nouveau_statut = request.POST.get('statut')
        
        if request.user.role in ['admin', 'technicien']:
            ticket.statut = nouveau_statut
            if nouveau_statut == 'resolu':
                ticket.date_resolution = timezone.now()
            ticket.save()
            
            # Notification au créateur
            Notification.objects.create(
                utilisateur=ticket.createur,
                message=f"Votre ticket #{ticket.id} a changé de statut : {ticket.get_statut_display()}",
                lien=f"/tickets/{ticket.id}/"
            )
            
            messages.success(request, "Statut mis à jour avec succès.")
        
    return redirect('detail_ticket', ticket_id=ticket.id)

@login_required
def assigner_technicien(request, ticket_id):
    if request.user.role != 'admin':
        messages.error(request, "Action non autorisée.")
        return redirect('detail_ticket', ticket_id=ticket_id)
    
    ticket = get_object_or_404(Ticket, id=ticket_id)
    techniciens = Utilisateur.objects.filter(role='technicien')
    
    if request.method == 'POST':
        technicien_id = request.POST.get('technicien')
        if technicien_id:
            technicien = get_object_or_404(Utilisateur, id=technicien_id)
            ticket.technicien = technicien
            ticket.save()
            
            # Notification au technicien
            Notification.objects.create(
                utilisateur=technicien,
                message=f"Ticket #{ticket.id} assigné",
                lien=f"/tickets/{ticket.id}/"
            )
            
            messages.success(request, f"Ticket assigné à {technicien.username}")
            return redirect('detail_ticket', ticket_id=ticket.id)
    
    context = {
        'ticket': ticket,
        'techniciens': techniciens,
    }
    return render(request, 'tickets/assigner_technicien.html', context)

def inscription(request):
    """Vue d'inscription"""
    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Inscription réussie ! Bienvenue !")
            return redirect('tableau_de_bord')
    else:
        form = InscriptionForm()
    
    return render(request, 'registration/inscription.html', {'form': form})
    if request.method == 'POST':
        form = InscriptionForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Inscription réussie !")
            return redirect('tableau_de_bord')
    else:
        form = InscriptionForm()
    
    return render(request, 'registration/inscription.html', {'form': form})

@login_required
def profil(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Profil mis à jour avec succès.")
            return redirect('profil')
    else:
        form = UserProfileForm(instance=request.user)
    
    return render(request, 'tickets/profil.html', {'form': form})

@login_required
def notifications(request):
    notifs = Notification.objects.filter(utilisateur=request.user)
    
    if request.method == 'POST':
        notif_id = request.POST.get('notif_id')
        if notif_id:
            notification = get_object_or_404(Notification, id=notif_id, utilisateur=request.user)
            notification.lu = True
            notification.save()
        else:
            # Marquer toutes comme lues
            notifs.update(lu=True)
        
        return redirect('notifications')
    
    return render(request, 'tickets/notifications.html', {'notifications': notifs})