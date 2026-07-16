from django.shortcuts import render, redirect
from django.contrib import messages
from .models import *
from django.db.models import Q , Count, Avg, F
from django.db.models.functions import Coalesce , ExtractWeekDay ,ExtractHour
import csv
from django.http import HttpResponse
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
import os
from django.db.models import Sum
from django.utils import timezone
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
from reportlab.platypus import Image
from openpyxl import Workbook
from openpyxl.utils import get_column_letter
from openpyxl.chart import BarChart, Reference
from openpyxl.styles import Font, Alignment, PatternFill
# from reportlab.pdfgen import canvas
# from django.db.models import OuterRef, Exists
# from django.core.mail import send_mail
# from django.db.models import Prefetch
from django.http import JsonResponse
import json
import random
from django.core.mail import send_mail

from itertools import combinations
# from django.views.decorators.csrf import csrf_exempt
# Create your views here.

from django.shortcuts import render
from .models import restaurants

def recherche(request):
    ville = request.GET.get('ville', '').strip()
    resto = request.GET.get('resto', '').strip()

    resultats = restaurants.objects.all()

    # 🔍 filtre par ville
    if ville:
        resultats = resultats.filter(adresse__icontains=ville)

    # 🔍 filtre par nom du restaurant
    if resto:
        resultats = resultats.filter(nom__icontains=resto)

    context = {
        'resultats': resultats,
        'ville': ville,
        'resto': resto
    }

    return render(request, 'recherche.html', context)

def suggestion(request):
    query = request.GET.get('q', '').strip()
    type_recherche = request.GET.get('type', '')

    if not query:
        return JsonResponse([], safe=False)

    try:
        if type_recherche == 'ville':
            data = list(
                restaurants.objects.filter(
                    adresse__icontains=query
                ).values_list('adresse', flat=True).distinct()
            )

        elif type_recherche == 'resto':
            data = list(
                restaurants.objects.filter(
                    nom__icontains=query
                ).values_list('nom', flat=True).distinct()
            )

        else:
            data = []

        return JsonResponse(data, safe=False)

    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

def attribuer_tables(resto, date, heure_d, heure_f, nbr_personne):

    # 🔥 1. Toutes les tables du resto
    tables = Tables.objects.filter(resto=resto)

    # 🔥 2. Tables occupées sur le créneau
    tables_occupees = Tables.objects.filter(
        resto=resto,
        reservations__date=date,
        reservations__statut="Acceptée"
    ).filter(
        Q(reservations__heure_d__lt=heure_f) &
        Q(reservations__heure_f__gt=heure_d)
    ).distinct()

    # 🔥 3. Tables libres triées (PETIT → GRAND)
    tables_libres = list(
        tables.exclude(id__in=tables_occupees)
              .order_by('capacite')
    )

    # 🔥 4. CAS 1 : trouver UNE table parfaite (≥ nbr_personne)
    for table in tables_libres:
        if table.capacite >= nbr_personne:
            return [table]   # ✅ meilleur choix direct

    # 🔥 5. CAS 2 : combiner plusieurs tables (greedy optimisé)
    selection = []
    total = 0

    for table in tables_libres:
        selection.append(table)
        total += table.capacite

        if total >= nbr_personne:
            return selection

    # ❌ aucune solution
    return None


# @csrf_exempt  # 🔥 temporaire (à enlever en prod
def save_position(request, id):
    if request.method == "POST":
        try:
            if not request.body:
                return JsonResponse({
                    "status": "error",
                    "message": "Body vide"
                })

            data = json.loads(request.body)

            x = data.get("x")
            y = data.get("y")

            table = Tables.objects.get(id=id)
            table.position_x = x
            table.position_y = y
            table.save()

            return JsonResponse({
                "status": "success",
                "id": table.id,
                "x": table.position_x,
                "y": table.position_y
            })

        except Tables.DoesNotExist:
            return JsonResponse({
                "status": "error",
                "message": "Table introuvable"
            })

        except Exception as e:
            return JsonResponse({
                "status": "error",
                "message": str(e)
            })

    return JsonResponse({"status": "invalid request"})

def send_rappel_email(reservation):

    html_content = f"""
    <div style="font-family:Arial; max-width:600px; margin:auto; background:white; padding:25px; border-radius:16px; box-shadow:0 10px 25px rgba(0,0,0,0.1);">

        <h2 style="color:#f39c12;">⏰ Votre réservation arrive !</h2>

        <p>Bonjour {reservation.user.nom},</p>

        <p>Votre réservation commence bientôt :</p>

        <div style="background:#fff8e1; padding:15px; border-radius:10px;">
            <p>🏨 {reservation.resto.nom}</p>
            <p>📅 {reservation.date}</p>
            <p>⏰ {reservation.heure_d}</p>
        </div>

        <p style="margin-top:20px;">Merci d’arriver à l’heure 😊</p>

    </div>
    """

    email = EmailMultiAlternatives(
        "⏰ Rappel réservation",
        "",
        settings.EMAIL_HOST_USER,
        [reservation.user.email]
    )

    email.attach_alternative(html_content, "text/html")

    try:
        email.send()
    except:
        pass


def send_reservation_email(reservation):

    subject = "🍽 Réservation confirmée - " + reservation.resto.nom

    html_content = f"""
    <html>
    <body style="margin:0; padding:0; background:#f5f7fa; font-family:Arial, sans-serif;">

    <div style="max-width:600px; margin:30px auto; background:white; border-radius:16px; overflow:hidden; box-shadow:0 15px 40px rgba(0,0,0,0.08);">

        <!-- HEADER -->
        <div style="background:linear-gradient(135deg,#00665a,#00a896); padding:25px; text-align:center; color:white;">
            <h2 style="margin:0;">🍽 Réservation Envoyez avec success</h2>
            <p style="margin:5px 0 0;">Merci pour votre confiance</p>
        </div>

        <!-- CONTENT -->
        <div style="padding:25px;">

            <h3 style="margin-top:0;">Bonjour {reservation.user.nom} 👋</h3>

            <p>Votre réservation a bien été enregistrée. Voici les détails :</p>

            <!-- CARD -->
            <div style="background:#f9fafc; border-radius:12px; padding:15px; margin-top:15px;">

                <p><strong>🏨 Restaurant :</strong> {reservation.resto.nom}</p>
                <p><strong>📍 Adresse :</strong> {reservation.resto.adresse}</p>
                <p><strong>📅 Date :</strong> {reservation.date}</p>
                <p><strong>⏰ Heure de début :</strong> {reservation.heure_d}</p>
                <p><strong>⏰ Heure de fin :</strong> {reservation.heure_f}</p>
                <p><strong>👥 Personnes :</strong> {reservation.nbr_personne}</p>
                <p><strong>👉 statut :</strong> {reservation.statut}</p>

            </div>

            <!-- INFOS -->
            <div style="margin-top:20px;">
                <p>👉 Merci d’arriver <strong>10 minutes avant</strong>.</p>
                <p>👉 En cas d’empêchement, pensez à annuler votre réservation.</p>
            </div>

            <!-- BUTTON -->
            <div style="text-align:center; margin-top:25px;">
                <a href="#" style="background:#00665a; color:white; padding:12px 20px; border-radius:8px; text-decoration:none; font-weight:600;">
                    Voir ma réservation
                </a>
            </div>

        </div>

        <!-- FOOTER -->
        <div style="background:#f1f3f5; padding:15px; text-align:center; font-size:12px; color:#666;">
            ©  2026 FOOD WARD • Tous droits réservés
        </div>

    </div>

    </body>
    </html>
    """

    email = EmailMultiAlternatives(
        subject,
        "",
        settings.EMAIL_HOST_USER,
        [reservation.user.email, reservation.resto.email]
    )

    email.attach_alternative(html_content, "text/html")

    try:
        email.send()
    except Exception as e:
        print("Erreur email:", e)

def service_worker(request):
    file_path = os.path.join(settings.BASE_DIR, 'static/js/serviceworker.js')
    with open(file_path, 'r') as f:
        return HttpResponse(f.read(), content_type='application/javascript')
    
    
def get_status_resto(horaires_dict):

    now = timezone.localtime()
    current_time = now.time()

    jour_map = {
        "monday": "lundi",
        "tuesday": "mardi",
        "wednesday": "mercredi",
        "thursday": "jeudi",
        "friday": "vendredi",
        "saturday": "samedi",
        "sunday": "dimanche"
    }

    jour_en = now.strftime("%A").lower()
    jour = jour_map[jour_en]

    h = horaires_dict.get(jour)

    if not h or not h.ouvert:
        return {"status": "ferme", "message": "Fermé aujourd’hui"}

    # 🔥 LISTE DES CRENEAUX
    plages = []

    if h.ouverture_matin and h.fermeture_matin:
        plages.append((h.ouverture_matin, h.fermeture_matin))

    if h.ouverture_soir and h.fermeture_soir:
        plages.append((h.ouverture_soir, h.fermeture_soir))

    # ✅ Vérifie si ouvert
    for debut, fin in plages:
        if debut <= current_time <= fin:
            return {"status": "ouvert", "message": "Ouvert maintenant"}

    # 🔥 Cherche prochaine ouverture
    prochaine_ouverture = None

    for debut, fin in plages:
        if current_time < debut:
            prochaine_ouverture = debut
            break

    if prochaine_ouverture:
        now_dt = datetime.combine(now.date(), current_time)
        open_dt = datetime.combine(now.date(), prochaine_ouverture)

        diff = open_dt - now_dt
        minutes = int(diff.total_seconds() / 60)

        if minutes < 60:
            return {
                "status": "ouvre_bientot",
                "message": f"Ouvre dans {minutes} min"
            }
        else:
            heures = minutes // 60
            return {
                "status": "ouvre_bientot",
                "message": f"Ouvre dans {heures}h"
            }

    return {"status": "ferme", "message": "Fermé pour aujourd’hui"}

def get_status_restaurant(horaires_dict):

    now = timezone.localtime()
    jour_actuel = now.strftime("%A").lower()

    mapping = {
        "monday": "lundi",
        "tuesday": "mardi",
        "wednesday": "mercredi",
        "thursday": "jeudi",
        "friday": "vendredi",
        "saturday": "samedi",
        "sunday": "dimanche"
    }

    jour_actuel = mapping.get(jour_actuel)
    h = horaires_dict.get(jour_actuel)

    if not h or not h.ouvert:
        return "ferme"

    current_time = now.time()

    # Matin
    if h.ouverture_matin and h.fermeture_matin:
        if h.ouverture_matin <= current_time <= h.fermeture_matin:
            return "ouvert"

    # Soir
    if h.ouverture_soir and h.fermeture_soir:
        if h.ouverture_soir <= current_time <= h.fermeture_soir:
            return "ouvert"

    return "ferme"

def accueil(request):
    mettre_a_jour_reservations()
    restos = restaurants.objects.all().annotate(
    total_reservations=Count('reservations', distinct=True),

    nbr_commentaires=Count('commentaires', distinct=True),

    moyenne_note=Avg(
        (F('commentaires__note_plat') +
         F('commentaires__note_ambiance') +
         F('commentaires__note_service')) / 3.0
    )
    ).annotate(
    moyenne_note=Coalesce('moyenne_note', 0.0)
    ).order_by( '-booste' , '-addition_moyen','id')
    
    restau = restaurants.objects.all().annotate(
    total_reservations=Count('reservations', distinct=True),

    nbr_commentaires=Count('commentaires', distinct=True),

    moyenne_note=Avg(
        (F('commentaires__note_plat') +
         F('commentaires__note_ambiance') +
         F('commentaires__note_service')) / 3.0
    )
    ).annotate(
    moyenne_note=Coalesce('moyenne_note', 0.0)
    ).order_by( '-id')
    
    rest = restaurants.objects.filter(Etat="actif").annotate(
    total_reservations=Count('reservations', distinct=True),

    nbr_commentaires=Count('commentaires', distinct=True),

    moyenne_note=Avg(
        (F('commentaires__note_plat') +
         F('commentaires__note_ambiance') +
         F('commentaires__note_service')) / 3.0
    )
    ).annotate(
    moyenne_note=Coalesce('moyenne_note', 0.0)
    ).order_by( 'booste' ,'-moyenne_note' , '-total_reservations', '-nbr_commentaires')
    
    # mettre_a_jour_reservations()
    if "user_id" not in request.session:
        context = {
        "restos": restos,
        "rest": rest,
        "restau": restau,
    }
        return render(request, "index.html", context)
    user = users.objects.get(id = request.session["user_id"])
    favori = favoris.objects.filter(user=user).values_list('resto_id', flat=True)
    
    
    
    context = {
        "user": user,
        "restos": restos,
        "favori": favori,
        "rest": rest,
        "restau": restau,
    }
    return render(request, "index.html", context) 

def connexionUser(request):
    return render(request, "form2.html") 

def presentationRestaurant(request, id):
    restoe = restaurants.objects.get(id=id)
    aujourdhui = timezone.now().date()
    nbr_reser = reservations.objects.filter(
    resto=restoe,
    date=aujourdhui
    ).count()
    
    horaires = Horaire.objects.filter(restaurant=restoe)

    data = {h.jour: h for h in horaires}
    
    status_data = get_status_resto(data)
    commentaires_resto = commentaires.objects.filter(resto=restoe).order_by('-date', '-heure').annotate(
        nbr_like=Count('like')
    )
    moyenne = commentaires.objects.filter(
        resto=restoe,   # optionnel : ignorer les commentaires signalés
    ).aggregate(
        plat=Avg('note_plat'),
        ambiance=Avg('note_ambiance'),
        service=Avg('note_service')
    )
    
    nbr_avis = commentaires_resto.count()
    if "status_r" in request.session:
        status = request.session.get("status_r")
        message = request.session.get("message_r")
        places_restantes = request.session.get("places_r")
    
    if 'user_id' in request.session:
        user = users.objects.get(id=request.session['user_id'])
        reserv = reservations.objects.filter(
        user=user,
        statut="Terminée",
        resto = restoe,
        )
        
    if 'user_id' in request.session and 'status_r' in request.session:
        context = { "restoe": restoe,
               "message": message,
               "status": status,
               "places_restantes": places_restantes,
               "user": user,
               "reserv":reserv,
               "nbr_avis": nbr_avis,
               "moyenne": moyenne,
               "nbr_reser": nbr_reser,
            "horaires": data,
            "jours": JOURS,
            "status_data": status_data,
               }
        
        
        
        request.session.pop("status_r", None)
        request.session.pop("message_r", None)
        request.session.pop("places_r", None)
    elif 'user_id' in request.session:   
        context = { "restoe": restoe,
               "user": user,
               "commentaires_resto": commentaires_resto,
               "reserv":reserv,
                "nbr_avis": nbr_avis,
                "moyenne": moyenne,
                "nbr_reser": nbr_reser,
            "horaires": data,
            "jours": JOURS,
            "status_data": status_data,
               }
    else: 
        context = { "restoe": restoe,
               "message": "",
               "commentaires_resto": commentaires_resto,
                "nbr_avis": nbr_avis,
                "moyenne": moyenne,
                "nbr_reser": nbr_reser,
            "horaires": data,
            "jours": JOURS,
            "status_data": status_data,
               }
    return render(request, "presantResto.html", context) 

def autreRestaurant(request):
    
    rest = restaurants.objects.all().annotate(
    total_reservations=Count('reservations', distinct=True),

    nbr_commentaires=Count('commentaires', distinct=True),

    moyenne_note=Avg(
        (F('commentaires__note_plat') +
         F('commentaires__note_ambiance') +
         F('commentaires__note_service')) / 3.0
    )
    ).annotate(
    moyenne_note=Coalesce('moyenne_note', 0.0)
    ).order_by( 'booste' ,'-moyenne_note' , '-total_reservations', '-nbr_commentaires')
    
    context = { "rest": rest,
                }
    return render(request, "autreResto.html", context) 

def InscriptionRestaurant(request):
    return render(request, "form1.html") 

def ConnexionRestaurant(request):
    return render(request, "form3.html") 

def menuRestaurant(request,id):
    resto = restaurants.objects.get(id = id)
    plat = plats.objects.filter(resto = resto)
    
    context = { 
                "plat": plat,
                "resto": resto,
                }
    return render(request, "menu.html", context) 

def top10(request):
    return render(request, "promo.html") 


# foncion affichage dashbord

    # user 
def borduser(request):
    mettre_a_jour_reservations()
    user = users.objects.get(id = request.session["user_id"])
    restos = restaurants.objects.all()
    favori = favoris.objects.filter(user=user ).values_list('resto_id', flat=True)
    reser = reservations.objects.filter(user=user ).order_by('-id')
    commentaire = commentaires.objects.filter(user=user ).order_by('-id').annotate( nbr_like=Count('like') , note=Avg(
        (F('note_plat') +
        F('note_ambiance') +
        F('note_service')) / 3.0
    ) )
    dernier_c = commentaires.objects.filter(user=user ).last()
    compt = 0  
    for resto in restos:
        if resto.id in favori:
            compt = 1
        else:
            compt = 0   

    selected_user = users.objects.get(role='administrateur')

    messages = Tchat.objects.filter(
        Q(envoyeur=user, recepteur=selected_user) |
        Q(envoyeur=selected_user, recepteur=user)
        ).order_by("date_envoi")
    context = {
        "user": user,
        "favori": favori,
        "total_favoris": favoris.objects.filter(user=user).count(),
        "total_reservations": reservations.objects.filter(user=user).count(),
        "restos": restos,
        "compt": compt,
        "commentaire": commentaire,
        "reser": reser,
        "messages": messages,
        "dernier_c": dernier_c
    }
    return render(request, "bordUser.html", context) 

    # admin 
    
def toggle_boost(request, id):

    resto_id = id
    resto = restaurants.objects.get(id=resto_id)
    demande = DemandeBoost.objects.filter(resto=resto).first()

    if resto.booste == 1:
        demande.statut = "Refusé"
        resto.booste = 0
    else:
        demande.statut = "Accepté"
        resto.booste = 1

    resto.save()
    demande.save()

    return redirect("bordAdmin")
def bordAdmin(request):
    if "user_id" not in request.session:
        return redirect("connexionUser")
    query = request.GET.get('q')

    usere = users.objects.all()
    demandes = DemandeBoost.objects.all()
    restos = restaurants.objects.all()
    comment = commentaires.objects.all().order_by('-date', '-heure').annotate(
    nbr_like=Count('like')
    )
    nbr_com = comment.count()
    query_resto = request.GET.get("q_resto")
    
    moyenne = commentaires.objects.all(
    ).aggregate(
        plat=Avg('note_plat'),
        ambiance=Avg('note_ambiance'),
        service=Avg('note_service')
    )
    
    
    all_users = users.objects.exclude(id=request.session.get("user_id"))
    user = users.objects.get(id=request.session.get("user_id"))

    selected_user_id = request.GET.get("user")
    selected_user = None
    messages = []

    if selected_user_id:
        selected_user = users.objects.get(id=selected_user_id)

        messages = Tchat.objects.filter(
            Q(envoyeur=user, recepteur=selected_user) |
            Q(envoyeur=selected_user, recepteur=user)
        ).order_by("date_envoi")

        # if request.method == "POST":
        #     contenu = request.POST.get("message")
        #     if contenu:
        #         Tchat.objects.create(
        #             envoyeur=user,
        #             recepteur=selected_user,
        #             message=contenu,
        #             date_envoi=timezone.now()
        #         )
                
                # return redirect(f"bordAdmin/?user={selected_user_id}")
    

    if query_resto:
        restos = restaurants.objects.filter(
            Q(nom__icontains=query_resto) |
            Q(adresse__icontains=query_resto)
        )
    else:
        restos = restaurants.objects.all()

    if query:
        usere = users.objects.filter(
            Q(nom__icontains=query) |
            Q(prenom__icontains=query) |
            Q(email__icontains=query) |
            Q(telephone__icontains=query)
        )
        
    heur = reservations.objects.annotate(
        heure_seule=ExtractHour('heure_d')
    ).values('heure_seule').annotate(
        total=Count('id')
    ).order_by('heure_seule')
    
    data = reservations.objects.annotate(
        jour=ExtractWeekDay('date')
    ).values('jour').annotate(
        total=Count('id')
    ).order_by('jour')

    jours = {
        1: "Dimanche",
        2: "Lundi",
        3: "Mardi",
        4: "Mercredi",
        5: "Jeudi",
        6: "Vendredi",
        7: "Samedi"
    }

    for d in data:
        d["nom_jour"] = jours[d["jour"]]
    
    lieux = reservations.objects.values(
        'resto__nom',
        'resto__adresse'
    ).annotate(
        nbre_reservations=Count('id')
    )

    context = {
        "data": data,
        "heur": heur,
        'lieux': lieux,
        'usere': usere,
        'user': user,
        'restos': restos,
        'total_users': users.objects.count(),
        'total_resto': restaurants.objects.count(),
        "all_users": all_users,
        "selected_user": selected_user,
        "messages": messages,
        "comment": comment,
        "nbr_com": nbr_com,
        "moyenne": moyenne,
        "demandes": demandes,
        # autres variables déjà existantes 
    }
    return render(request, "bordAdmin.html", context) 

    # resto
def get_presence_alert(resto):

    now = timezone.localtime()

    niveau = 0
    count = 0

    reservs = reservations.objects.filter(resto=resto,
        statut="Acceptée")

    for r in reservs:

        reservation_datetime = datetime.combine(r.date, r.heure_d)
        reservation_datetime = timezone.make_aware(reservation_datetime)

        diff = now - reservation_datetime
        minutes = diff.total_seconds() / 60

        if minutes > 0:

            count += 1

            if minutes > 60:
                niveau = max(niveau, 3)

            elif minutes > 0:
                niveau = max(niveau, 2)

            else:
                niveau = max(niveau, 1)

    return {
        "niveau": niveau,
        "count": count
    }    

def get_reservation_alert(resto):

    now = timezone.localtime()

    niveau = 0
    count = 0

    reservs = reservations.objects.filter(
        resto=resto,
        statut="en attente"
    )

    for r in reservs:

        reservation_datetime = datetime.combine(r.date, r.heure_d)
        reservation_datetime = timezone.make_aware(reservation_datetime)

        diff = reservation_datetime - now
        heures = diff.total_seconds() / 3600

        count += 1

        if heures <= 24:
            niveau = max(niveau, 3)

        elif heures <= 72:
            niveau = max(niveau, 2)

        else:
            niveau = max(niveau, 1)

    return {
        "niveau": niveau,
        "count": count
    }


def bordaccuiel(request):
    verifier_rappels()
    if "resto_id" not in request.session:
        return redirect("ConnexionRestaurant")
    if "user_id" not in request.session:
        return redirect("connexionUser")
    
    id_resto = request.session.get("resto_id")
    resto = restaurants.objects.get(id=id_resto)
    # On annote tous les restaurants avec leur nombre de réservations
    restos = restaurants.objects.annotate(
        total_reservations=Count('reservations')
    ).order_by('-total_reservations')
    
    restau = resto.adresse
    
    rest = restaurants.objects.filter(
    adresse=restau
    ).annotate(
    total_reservations=Count('reservations', distinct=True),

    nbr_commentaires=Count('commentaires', distinct=True),

    moyenne_note=Avg(
        (F('commentaires__note_plat') +
         F('commentaires__note_ambiance') +
         F('commentaires__note_service')) / 3.0
    )
    ).annotate(
    moyenne_note=Coalesce('moyenne_note', 0.0)
    ).order_by('-total_reservations')
    
    
    
    classement = list(restos)
    rang = classement.index(resto) + 1
    
    id_user = request.session.get("user_id")
    user = users.objects.get(id=id_user)
    
    restos_notes = restaurants.objects.annotate(
        nbr_commentaires=Count('commentaires'),
        moyenne_note=Avg(
            (F('commentaires__note_plat') +
             F('commentaires__note_ambiance') +
             F('commentaires__note_service')) / 3.0
        )
    ).annotate(
        moyenne_note=Coalesce('moyenne_note', 0.0)
    ).order_by('-moyenne_note')

    liste_notes = list(restos_notes)
    rang_note = liste_notes.index(resto) + 1

    moy_note = restos_notes.get(id=resto.id).moyenne_note
    note_max = restos_notes.order_by('-moyenne_note').first().moyenne_note
    nbr_commentaires_resto = restos_notes.get(id=resto.id).nbr_commentaires
    
    meilleur_resto_resa = rest.order_by('-total_reservations').first()

    max_r = meilleur_resto_resa.total_reservations if meilleur_resto_resa else 0
    
    reservation_alert = get_reservation_alert(resto)
    presence_alert = get_presence_alert(resto)
    
    context = {
        "resto": resto,
        "reservation_alert": reservation_alert,
        "presence_alert": presence_alert,
        "user": user,
        "rang": rang,
        "rang_note": rang_note,
        "moy_note": moy_note,
        "note_max": note_max,
        "max_r": max_r,
        "total_reservations": resto.reservations_set.count(),
        "rest": rest,
    }
    return render(request, "tableaubordAccueil.html", context)

def get_rappel_status(resto):
    try:
        config = RappelAuto.objects.get(resto=resto)
        return config.etat
    except RappelAuto.DoesNotExist:
        return "jamais"

def toggle_rappel(request):

    resto_id = request.session.get("resto_id")
    resto = restaurants.objects.get(id=resto_id)

    config, created = RappelAuto.objects.get_or_create(resto=resto)

    if created:
        # 🚀 premier clic → Essayer = Activer
        config.etat = "active"

    else:
        if config.etat == "active":
            config.etat = "desactive"
        else:
            config.etat = "active"

    config.save()

    return redirect("bordbost")

def verifier_rappels():
    now = timezone.localtime(timezone.now())

    reservations_a_verifier = reservations.objects.filter(
        statut="Acceptée",
        rappel_envoye=False
    ).select_related("resto")

    for r in reservations_a_verifier:

        # 🔥 Vérifier si rappel activé
        try:
            config = RappelAuto.objects.get(resto=r.resto)
            if config.etat != "active":
                continue
        except RappelAuto.DoesNotExist:
            continue

        # 🔥 Construire datetime début
        dt_naif = datetime.combine(r.date, r.heure_d)

        # 🔥 Sécuriser timezone
        if timezone.is_naive(dt_naif):
            dt_reservation = timezone.make_aware(
                dt_naif,
                timezone.get_current_timezone()
            )
        else:
            dt_reservation = dt_naif

        diff = dt_reservation - now

        # 🔥 Fenêtre élargie (meilleure en prod)
        if timedelta(minutes=45) <= diff <= timedelta(hours=1, minutes=5):

            try:
                send_rappel_email(r)
                r.rappel_envoye = True
                r.save()

            except Exception as e:
                print("Erreur envoi rappel :", e)

def get_confirmation_status(resto):

    try:
        config = Confirmation.objects.get(resto=resto)
        return config.etat
    except Confirmation.DoesNotExist:
        return "jamais"

def toggle_confirmation(request):

    resto_id = request.session.get("resto_id")
    resto = restaurants.objects.get(id=resto_id)

    config, created = Confirmation.objects.get_or_create(resto=resto)

    # 🔥 SI JAMAIS UTILISÉ → ACTIVER
    if created:
        config.etat = "active"

    else:
        # 🔥 SWITCH
        if config.etat == "active":
            config.etat = "desactive"
        else:
            config.etat = "active"

    config.save()

    return redirect("bordbost")


def demander_boost(request):

    resto_id = request.session.get("resto_id")
    resto = restaurants.objects.get(id=resto_id)

    # ❌ éviter doublon
    existe = DemandeBoost.objects.filter(
        resto=resto,
        statut="en_attente"
    ).exists()

    if not existe:
        DemandeBoost.objects.create(resto=resto)

    return redirect("bordbost")

def bordbost(request):
    if "resto_id" not in request.session:
        return redirect("ConnexionRestaurant")
    if "user_id" not in request.session:
        return redirect("connexionUser")
    verifier_rappels()
    id_resto = request.session.get("resto_id")
    resto = restaurants.objects.get(id=id_resto)
    
    nbr_reser = reservations.objects.filter(resto=resto).count()
    nbr_com = commentaires.objects.filter(resto=resto).count()
    confirm = get_confirmation_status(resto)
    
    status = get_rappel_status(resto)
    
    context = {
        "resto": resto,
        "nbr_reser": nbr_reser,
        "nbr_com": nbr_com,
        "status": confirm,
        "statur": status,
    }
    return render(request, "tableaubordBost.html", context)

def bordcalendar(request):
    if "resto_id" not in request.session:
        return redirect("ConnexionRestaurant")
    resto = restaurants.objects.get(id=request.session["resto_id"])
    if "user_id" not in request.session:
        return redirect("connexionUser")
    user = users.objects.get(id=request.session["user_id"])
    
    verifier_rappels()
    horaires = Horaire.objects.filter(restaurant=resto)

    data = {h.jour: h for h in horaires}
    
    status = get_status_restaurant(data)
    if "status_r" in request.session:
        status = request.session.get("status_r")
        message = request.session.get("message_r")
        places_restantes = request.session.get("places_r")
        
        
        
        context = { "resto": resto,
               "message": message,
               "status": status,
               "places_restantes": places_restantes,
               "user": user,
            "horaires": data,
            "jours": JOURS,
            "status": status
            
               }
        request.session.pop("status_r", None)
        request.session.pop("message_r", None)
        request.session.pop("places_r", None)
        return render(request, "tableaubordcalendar.html", context)
    context = {
        "resto": resto,
        "user": user,
        "horaires": data,
        "jours": JOURS,
        "status": status
    }
    return render(request, "tableaubordcalendar.html", context)
def ajouter_table(request):
    if "resto_id" not in request.session:
        return redirect("ConnexionRestaurant")
    resto = restaurants.objects.get(id=request.session["resto_id"])
    if "user_id" not in request.session:
        return redirect("connexionUser")
    user = users.objects.get(id=request.session["user_id"])
    if request.method == "POST":
        numero = request.POST.get('numero')
        capacite = request.POST.get('capacite')

        Tables.objects.create(numero=numero, capacite=capacite, resto=resto)
        return redirect('bordmenu')

    return redirect('bordmenu')

def bordmenu(request):
    
    verifier_rappels()
    mettre_a_jour_reservations()
    if "resto_id" not in request.session:
        return redirect("ConnexionRestaurant")
    resto = restaurants.objects.get(id=request.session["resto_id"])
    if "user_id" not in request.session:
        return redirect("connexionUser")
    user = users.objects.get(id=request.session["user_id"])
    verifier_rappels()
    maintenant = timezone.now()

    tabl = Tables.objects.filter(resto=resto).prefetch_related("reservations")

    data_tables = []

    for table in tabl:

        reservations_actuelles = table.reservations.filter(
            resto=resto,
            tables=table,
            date=maintenant.date(),
            # heure_d__lte=maintenant.time(),
            # heure_f__gte=maintenant.time(),
            statut="En cours"
        )

        data_tables.append({
        "table": table,
        "reservations": reservations_actuelles
        })
    context = { 
        "resto": resto,
        "user": user,
        "tables": data_tables,
    }
    return render(request, "tableaubordmenu.html", context)

def bordmodif(request):
    
    verifier_rappels()
    mettre_a_jour_reservations()
    if "resto_id" not in request.session:
        return redirect("ConnexionRestaurant")
    if "user_id" not in request.session:
        return redirect("connexionUser")
    id_resto = request.session.get("resto_id")
    resto = restaurants.objects.get(id=id_resto)
    
    id_user = request.session.get("user_id")
    user = users.objects.get(id=id_user)
    
    
    plat = plats.objects.filter(resto = resto)
    context = {
        "resto": resto,
        "user": user,
        "plats": plat,
    }
    if request.method == "POST":
        id = request.POST.get("id")
        plate = plats.objects.get(id=id)
        context = {
        "resto": resto,
        "user": user,
        "plats": plat,
        "pl": plate,
    }
        return render(request, "tableaubordmodif.html", context)
    return render(request, "tableaubordmodif.html", context)

def bordnotif(request):
    verifier_rappels()
    mettre_a_jour_reservations()
    if "resto_id" not in request.session:
        return redirect("ConnexionRestaurant")
    if "user_id" not in request.session:
        return redirect("connexionUser")
    resto = restaurants.objects.get(id=request.session["resto_id"])
    user = users.objects.get(id=request.session["user_id"])
    
    today = timezone.now().date()
    
    labels = []
    data = []

    # 5 derniers jours
    for i in range(4, -1, -1):
        day = today - timedelta(days=i)

        count = reservations.objects.filter(date=day).count()

        if i == 0:
            labels.append("Aujourd'hui")
        elif i == 1:
            labels.append("Hier")
        else:
            labels.append(f"J-{i}")

        data.append(count)
    
    # Filtrer les réservations du restaurant pour aujourd'hui
    reservations_today = reservations.objects.prefetch_related('tables').filter(
        resto=resto,
        date=today
    ).order_by('-heure_d')# optionnel : tri par heure
    now = timezone.localtime().replace(tzinfo=None)
    res = reservations.objects.filter(
        resto=resto,
        statut="En Retard"
    ).order_by('heure_d')

    reservations_passees = []

    for r in res:
        reservation_datetime = datetime.combine(r.date, r.heure_d)

        if reservation_datetime < now and r.statut == "En Retard" :
            reservations_passees.append(r)
    
    present = reservations.objects.filter(statut="Présent" , date = today).count()
    absent = reservations.objects.filter(statut="Absent", date = today).count()

    # états réservation
    acceptee = reservations.objects.filter(statut="Acceptée" , resto=resto, date = today).count()
    cour = reservations.objects.filter(statut="En cours" , resto=resto, date = today).count()
    Retard = reservations.objects.filter(statut="En Retard" , resto=resto, date = today).count()
    attente = reservations.objects.filter(statut="en attente", resto=resto, date = today).count()
    refusee = reservations.objects.filter(statut="Refusée", resto=resto, date = today).count()
    terminee = reservations.objects.filter(statut="Terminée", resto=resto, date = today).count()
    annulee = reservations.objects.filter(statut="Annulée", resto=resto, date = today).count()
    context = {
        "present": present,
        "absent": absent,
        "acceptee": acceptee,
        "cour": cour,
        "Retard": Retard ,
        "attente": attente,
        "refusee": refusee,
        "terminee": terminee,
        "annulee": annulee,
        "resto": resto,
        "labels": labels,
        "data": data,
        "user": user,
        "reservations_today": reservations_today,
        "reservations_passees": reservations_passees,
        "nbr_reservations_today": reservations_today.count()
    }
    return render(request, "tableaubordnotif.html", context)
def borduserf(request):
    verifier_rappels()
    mettre_a_jour_reservations()
    if "resto_id" not in request.session:
        return redirect("ConnexionRestaurant")
    if "user_id" not in request.session:
        return redirect("connexionUser")
    
    id_resto = request.session.get("resto_id")
    resto = restaurants.objects.get(id=id_resto)
    
    id_user = request.session.get("user_id")
    user = users.objects.get(id=id_user)
    reser = reservations.objects.filter(
    resto=resto
).exclude(
    statut__in  =["Terminée", "Annulée"]
).order_by("date", "heure_d")
    table = Tables.objects.filter(resto=resto)
    
    
    if "status_r" in request.session:
        status = request.session.get("status_r")
        message = request.session.get("message_r")
        
    
        request.session.pop("status_r", None)
        request.session.pop("message_r", None)

        context = {
        "resto": resto,
        "user": user,
        "reser": reser,
        "table": table,
        "message": message,
        "status": status,
        }
    
        return render(request, "tableaubordUser.html", context)
    
    context = {
        "resto": resto,
        "user": user,
        "reser": reser,
        "table": table,
        }
    
    return render(request, "tableaubordUser.html", context)

# les fonctions de connection

def connexionbordresto(request):
    id_user = request.session.get("user_id")
    
    if not id_user:
        return redirect("connexionUser")
    if request.method == "POST":
        email = request.POST.get("emailc")
        password = request.POST.get("mdpc")
        
        user = users.objects.get(id=id_user)

        try:
            resto = restaurants.objects.get(email=email, password=password, user=user)
            request.session["resto_id"] = resto.id
            request.session["resto_nom"] = resto.nom
            return redirect("bordaccuiel")
        except restaurants.DoesNotExist:
            return render(request, "form3.html", {
                "message": "Email ou mot de passe incorrect"
            })
    return render(request, "form3.html") 

def connexionduuser(request):
    if request.method == "POST":
        email = request.POST.get("emailc")
        password = request.POST.get("mdpc")

        try:
            user = users.objects.get(email=email, password=password)
            request.session["user_id"] = user.id
            request.session["user_nom"] = user.nom
            return redirect("accueil")
        except users.DoesNotExist:
            return render(request, "form2.html", {
                "message": "Email ou mot de passe incorrect"
            })

    return render(request, "form2.html"  )

# les fonction inscription
def envoyer_code_email(request, email):
    code = str(random.randint(100000, 999999))

    request.session['code'] = code
    request.session['code_time'] = time.time()

    # 🎨 EMAIL HTML DESIGN
    html_content = f"""
    <div style="font-family: Arial; background:#f4f4f4; padding:20px;">
        <div style="max-width:500px; margin:auto; background:white; padding:30px; border-radius:10px; text-align:center;">
            <h2 style="color:#333;">🔐 Vérification</h2>
            <p>Utilisez ce code pour continuer :</p>

            <h1 style="letter-spacing:5px; color:#007bff;">{code}</h1>

            <p style="color:#888;">Ce code expire dans 10 minutes</p>

            <hr>

            <p style="font-size:12px; color:#aaa;">Si vous n'êtes pas à l'origine de cette demande, ignorez ce message.</p>
        </div>
    </div>
    """

    msg = EmailMultiAlternatives(
        "Code de vérification",
        f"Votre code est : {code}",
        settings.EMAIL_HOST_USER,
        [email],
    )

    msg.attach_alternative(html_content, "text/html")
    msg.send()

    print("CODE OTP:", code)  # DEBUG

def inscriptionduuser(request):
    if request.method == "POST":

        request.session['user_data'] = {
            'nom': request.POST.get("nom"),
            'prenom': request.POST.get("prenom"),
            'email': request.POST.get("email"),
            'telephone': request.POST.get("Telephone"),
            'adresse': request.POST.get("location"),
            'password': request.POST.get("mdp")
        }

        envoyer_code_email(request, request.POST.get("email"))

        return redirect("verification")

    return render(request, "inscription.html")
import time
def renvoyer_code(request):
    import time

    last_time = request.session.get('code_time')

    # ⏳ Bloquer si moins de 60 sec
    if last_time and time.time() - last_time < 60:
        return JsonResponse({"status": "error", "message": "Attendez 60 secondes"})

    email = request.session.get('user_data', {}).get('email')

    if email:
        envoyer_code_email(request, email)
        return JsonResponse({"status": "success"})

    return JsonResponse({"status": "error"})
def verifier_code(request):
    if request.method == "POST":
        data = json.loads(request.body)
        code = data.get("code")

        if code == request.session.get("code"):
            request.session["verified"] = True
            data = request.session.get("user_data")

            users.objects.create(
                nom=data['nom'],
                prenom=data['prenom'],
                email=data['email'],
                telephone=data['telephone'],
                adresse=data['adresse'],
                password=data['password']
            )

            request.session.flush()
            return JsonResponse({"status": "success"})
        else:
            return JsonResponse({"status": "error", "message": "Code incorrect"})
def verification(request):
    import time

    if request.method == "POST":

        code = request.POST.get("code")

        if time.time() - request.session.get('code_time', 0) > 600:
            return render(request, "verification.html", {"error": "Code expiré"})

        if code == request.session.get("code"):

            data = request.session.get("user_data")

            users.objects.create(
                nom=data['nom'],
                prenom=data['prenom'],
                email=data['email'],
                telephone=data['telephone'],
                adresse=data['adresse'],
                password=data['password']
            )

            request.session.flush()
            return redirect("accueil")

        else:
            return render(request, "verification.html", {"error": "Code incorrect"})

    return render(request, "verification.html")
# def inscriptionduuser(request):
#     if request.method == "POST":
#         nom = request.POST.get("nom")
#         prenom = request.POST.get("prenom")
#         email = request.POST.get("email")
#         telephone = request.POST.get("Telephone")
#         localisation = request.POST.get("location")
#         mdp = request.POST.get("mdp")
#         photo = request.FILES.get("photo")

#         # Créer l'utilisateur
#         users.objects.create(nom = nom, prenom = prenom , email = email ,  image = photo , telephone = telephone , adresse = localisation , password = mdp )
        
#         messages.success(request, "Inscription terminée avec succès !")

#         return redirect("accueil")  # ou une autre page

#     return render(request, "inscription.html")

from django.shortcuts import get_object_or_404

def inscriptionduresto(request):
    if "user_id" not in request.session:
        return redirect("connexionUser")

    id_user = request.session.get("user_id")
    user = get_object_or_404(users, id=id_user)

    if request.method == "POST":
        nom = request.POST.get("nom")
        adresse = request.POST.get("adresse")
        email = request.POST.get("email")
        numero = request.POST.get("numero")
        etoile = request.POST.get("etoile")
        description = request.POST.get("description")
        place = request.POST.get("place")
        mdp = request.POST.get("mdp")
        profil = request.FILES.get("profil")
        latitude = request.POST.get("latitude")
        longitude = request.POST.get("longitude")
        
        user.role = "restaurateur"
        user.save()

        restaurants.objects.create(
            nom=nom,
            adresse=adresse,
            email=email,
            tel=numero,
            nbre_etoile=etoile,
            description=description,
            place=place,
            password=mdp,
            profil=profil,
            latitude=latitude,
            longitude=longitude,
            user=user
        )

        messages.success(request, "Inscription terminée avec succès !")
        return redirect("accueil")

    return render(request, "form1.html")

# fonction de deconnexion

def deconnexionduuser(request):
    request.session.flush()
    return redirect("accueil")

def deconnexionduresto(request):
    request.session.pop("resto_id", None)
    request.session.pop("resto_nom", None)
    return redirect("accueil")

#fonction de modification

def modificationduuser(request):
    if request.method == "POST":
        user_id = request.session.get("user_id")
        user = users.objects.get(id=user_id)
        user.nom = request.POST.get("nom")
        user.prenom = request.POST.get("prenom")
        user.email = request.POST.get("email")
        user.telephone = request.POST.get("telephone")
        user.adresse = request.POST.get("adresse")
        user.description = request.POST.get("description")
        user.password  = request.POST.get("mdp")
        
        if "photo" in request.FILES:
            user.image = request.FILES.get("photo")

        user.save()
        messages.success(request, "Modification terminée avec succès !")
        if "user_id" not in request.session:
            return render(request, "index.html")
        user = users.objects.get(id = request.session["user_id"])

        context = {
        "user": user,
        }

        return render(request, "bordUser.html", context)  
    # ou une autre page

    return render(request, "index.html")

def modificationduresto(request):
    if request.method == "POST":
        resto_id = request.session.get("resto_id")
        
        resto = restaurants.objects.get(id = resto_id)
        
        resto.nom = request.POST.get("nom")
        resto.adresse = request.POST.get("adresse")
        resto.email = request.POST.get("email")
        resto.tel = request.POST.get("tel")
        resto.description = request.POST.get("description")
        resto.place = request.POST.get("place")
        resto.addition_moyen = request.POST.get("addition")
        resto.nbre_etoile = request.POST.get("etoile")
        resto.reduction = request.POST.get("reduction")
        resto.latitude = request.POST.get("latitude")
        resto.longitude = request.POST.get("longitude")
        
        i = request.POST.get("nbrs")
        
        if i:
            for j in range(int(i)):
                type_cuisine = request.POST.get(f"cuisine{j}")
                type_cuisine_existe = cuisine.objects.filter(type_cuisine=type_cuisine).exists()
                if type_cuisine and not type_cuisine_existe:
                    cuisine.objects.create(type_cuisine=type_cuisine)
            
        if "profil" in request.FILES:
            resto.profil = request.FILES["profil"]

        resto.save()

        messages.success(request, "Modification du restaurant terminée avec succès !")

    return redirect("bordmodif")

def update_resto_status(request, id):
    resto = get_object_or_404(restaurants, id=id)

    if request.method == "POST":
        new_status = request.POST.get("etat")
        resto.Etat = new_status
        resto.save()

    return redirect("bordAdmin")


#fonction de suppression du compte

def suppressionduuser(request, user_id):
    if user_id:
        user = users.objects.get(id=user_id)
        user.delete()
        messages.success(request, "Suppression terminée avec succès !")
        return redirect("bordAdmin")  # ou une autre page

    return render(request, "index.html")

def delete_resto(request, id):
    resto = get_object_or_404(restaurants, id=id)
    resto.user.role = "user"
    users.save()
    resto.delete()
    
    return redirect("bordAdmin")


# fonction de blocage du compte

def blocageduuser(request, user_id):
    user = users.objects.get(id=user_id)
    if user.etat == 'active':
        user.etat = "bloque"
    else:
        user.etat = "active"
    
    
    user.save()
    messages.success(request, f"Le compte de {user.nom} a été bloqué avec succès !")
    return redirect("bordAdmin")  # ou une autre page


# ajuter en favoris

def Favoris(request, id):
    if "user_id" not in request.session:
        return redirect("connexionUser")
    user_id = request.session.get("user_id")
    user = users.objects.get(id=user_id)
    resto = restaurants.objects.get(id=id)
    try:
        favori = favoris.objects.get(resto=resto, user=user)
        favori.delete()          
        messages.success(request, f"{resto.nom} a été retiré de vos favoris !")
        return redirect("accueil")
    except favoris.DoesNotExist:
        favoris.objects.create(resto=resto, user=user)
        messages.success(request, f"{resto.nom} a été ajouté à vos favoris !")
        return redirect("accueil")
    

   #reservation
def attribuer_tables(resto, date, heure_d, heure_f, nbr_personne):

    tables_libres = tables_disponibles(
        resto, date, heure_d, heure_f
    ).order_by('capacite')  # petites tables d'abord

    total = 0
    selection = []

    for t in tables_libres:
        selection.append(t)
        total += t.capacite

        if total >= nbr_personne:
            return selection

    return None

def restaurant_est_ouvert(resto, date, heure):

    jours = ["lundi","mardi","mercredi","jeudi","vendredi","samedi","dimanche"]

    jour = jours[date.weekday()]  # 🔥 fiable

    try:
        h = Horaire.objects.get(restaurant=resto, jour=jour)
    except Horaire.DoesNotExist:
        return False

    if not h.ouvert:
        return False

    # 🔥 MATIN
    if h.ouverture_matin and h.fermeture_matin:
        if h.ouverture_matin <= heure <= h.fermeture_matin:
            return True

    # 🔥 SOIR
    if h.ouverture_soir and h.fermeture_soir:
        if h.ouverture_soir <= heure <= h.fermeture_soir:
            return True

    return False
    
def tables_disponibles(resto, date, heure_d, heure_f):

    # 🔹 Toutes les tables du resto
    tables = Tables.objects.filter(resto=resto)

    # 🔹 Tables déjà occupées sur le même créneau
    tables_occupees = Tables.objects.filter(
        resto=resto,
        reservations__date=date,
        reservations__statut="Acceptée"  # 🔥 important
    ).filter(
        Q(reservations__heure_d__lt=heure_f) &   # chevauchement
        Q(reservations__heure_f__gt=heure_d)
    ).distinct()

    # 🔹 Exclure les tables occupées
    return tables.exclude(id__in=tables_occupees.values_list('id', flat=True))


def faire_reservation(request, id):
    if "user_id" not in request.session:
        return redirect("connexionUser")

    user = users.objects.get(id=request.session["user_id"])
    resto = restaurants.objects.get(id=id)

    if request.method == "POST":

        date_str = request.POST.get("date")
        heure_d_str = request.POST.get("heure_d")
        heure_f_str = request.POST.get("heure_f")
        nbr_personne = int(request.POST.get("personnes"))

        # 🔹 Conversion
        date = datetime.strptime(date_str, "%Y-%m-%d").date()
        heure_d = datetime.strptime(heure_d_str, "%H:%M").time()
        heure_f = datetime.strptime(heure_f_str, "%H:%M").time()

        # 🔥 Vérifier horaires restaurant
        if not restaurant_est_ouvert(resto, date, heure_d):
            request.session["status_r"] = "error"
            request.session["message_r"] = "Le restaurant est fermé à cette heure  verifier les horaires avant de recommencée."
            return redirect(presentationRestaurant, id=id)

        # 🔥 Vérifier cohérence heure
        if heure_f <= heure_d:
            request.session["status_r"] = "error"
            request.session["message_r"] = "Heure fin invalide verifier les heures de début et de fin."
            return redirect(presentationRestaurant, id=id)

        # 🔥 datetime complet
        dt_debut = datetime.combine(date, heure_d)
        now = timezone.localtime().replace(tzinfo=None)

        # 🔥 passé
        if dt_debut <= now:
            request.session["status_r"] = "error"
            request.session["message_r"] = "Date déjà passée verifier la date de réservation."
            return redirect(presentationRestaurant, id=id)

        # 🔥 30 minutes minimum
        if dt_debut - now < timedelta(minutes=30):
            request.session["status_r"] = "error"
            request.session["message_r"] = "Impossible de réserver pour les 30 prochaines minutes ⏳"
            return redirect(presentationRestaurant, id=id)

        # 🔥 Attribution tables
        tables = attribuer_tables(resto, date, heure_d, heure_f, nbr_personne)

        if not tables:
            request.session["status_r"] = "error"
            request.session["message_r"] = "Pas assez de tables disponibles pour cette réservation"
            return redirect(presentationRestaurant, id=id)

        # 🔥 statut auto ou non
        try:
            config = Confirmation.objects.get(resto=resto)
            statut = "Acceptée" if config.etat == "active" else "en attente"
        except Confirmation.DoesNotExist:
            statut = "en attente"

        # 🔥 création réservation
        reservation = reservations.objects.create(
            nom=user.nom,
            nbr_personne=nbr_personne,
            date=date,
            heure_d=heure_d,
            heure_f=heure_f,
            resto=resto,
            user=user,
            statut=statut
        )

        # reservation.tables.set(tables)

        # 🔥 email
        try:
            send_reservation_email(reservation)
        except Exception as e:
            print("Erreur email:", e)

        request.session["status_r"] = "success"
        request.session["message_r"] = "Réservation confirmée 🎉"

        return redirect(presentationRestaurant, id=id)

    return presentationRestaurant(request, id)


# Reservation depuis le restorant

def manuel_reservation(request):
    if "resto_id" not in request.session:
        return redirect("ConnexionRestaurant")
    if "user_id" not in request.session:
        return redirect("connexionUser")

    user_id = request.session.get("user_id")
    user = users.objects.get(id=user_id)
    
    resto_id = request.session.get("resto_id")

    if request.method == "POST":
        nom = request.POST.get("noms")
        date = request.POST.get("date")
        heure = request.POST.get("heure")
        nbr_personne = int(request.POST.get("personnes"))

        resto = restaurants.objects.get(id=resto_id)

        total_reserve = reservations.objects.filter(
            resto=resto,
            date=date,
            heure=heure,
            statut="Acceptée"
        ).aggregate(total=Sum('nbr_personne'))['total'] or 0

        places_restantes = resto.place - total_reserve

        if nbr_personne > places_restantes:
            
            request.session["status_r"] = "error"
            request.session["message_r"] = "Pas assez de places disponibles"
            request.session["places_r"] = places_restantes
            return redirect(bordcalendar)

        reservations.objects.create(
            nom=nom,
            nbr_personne=nbr_personne,
            date=date,
            heure=heure,
            statut="Acceptée",
            resto=resto,
            user=user
        )
        request.session["status_r"] = "success"
        request.session["message_r"] = "Réservation confirmée"
        request.session["places_r"] = places_restantes - nbr_personne

        return redirect(bordcalendar)
    # 🔥 IMPORTANT → ajouter ceci
    return redirect(bordcalendar)
def send_status(reservation):

    statut = reservation.statut

    # 🎯 CONFIG
    if statut == "Acceptée":
        color = "#16a34a"
        icon = "✅"
        titre = "Réservation confirmée"
        message = "Votre réservation est confirmée. Nous vous attendons !"

    elif statut == "Absent":
        color = "#f50b0b"
        icon = "😔"
        titre = "Nous avons remarquez votre absence"
        message = "Votre réservation bien que confirmée vous avez été absent !!!!"

    elif statut == "Présent":
        color = "#00645b"
        icon = "⭐"
        titre = "Merci pour votre visite"
        message = "Nous espérons que vous avez passé un excellent moment !"

    else:
        return  # ignore autres cas

    # 🔥 CONTENU
    html_content = f"""
    <html>
    <body style="background:#f4f6f9; font-family:Arial;">

    <div style="max-width:650px; margin:auto; background:white; border-radius:18px; overflow:hidden; box-shadow:0 10px 30px rgba(0,0,0,0.08);">

        <!-- HEADER -->
        <div style="background:{color}; color:white; padding:25px; text-align:center;">
            <h2>{icon} {titre}</h2>
        </div>

        <div style="padding:25px;">

            <p>Bonjour <strong>{reservation.user.nom}</strong>,</p>

            <p>{message}</p>

            <!-- DETAILS -->
            <div style="background:#f9fafc; padding:15px; border-radius:10px;">
                <p><strong>🏨 Restaurant :</strong> {reservation.resto.nom}</p>
                <p><strong>📍 Adresse :</strong> {reservation.resto.adresse}</p>
                <p><strong>📅 Date :</strong> {reservation.date}</p>
                <p><strong>⏰ Heure de début :</strong> {reservation.heure_d}</p>
                <p><strong>⏰ Heure de fin :</strong> {reservation.heure_f}</p>
                <p><strong>👥 Nombre de personnes :</strong> {reservation.nbr_personne}</p>
            </div>

            <!-- 🎯 CAS TERMINÉE -->
            {"<div style='margin-top:20px;'>" if statut == "Présent" else ""}

            {"""
            <h3>⭐ Votre avis compte !</h3>
            <p>Aidez d'autres clients en partageant votre expérience.</p>

            <div style="text-align:center; margin-top:15px;">
                <a href="#" style="
                    background:#2563eb;
                    color:white;
                    padding:12px 20px;
                    border-radius:8px;
                    text-decoration:none;
                    font-weight:600;
                ">
                    Laisser un avis
                </a>
            </div>
            """ if statut == "Présent" else ""}

            {"</div>" if statut == "Présent" else ""}

        </div>

        <!-- FOOTER -->
        <div style="background:#f1f5f9; padding:12px; text-align:center; font-size:12px;">
            © 2026 Plateforme de réservation
        </div>

    </div>

    </body>
    </html>
    """

    email = EmailMultiAlternatives(
        "📢 Mise à jour de votre réservation",
        "",
        settings.EMAIL_HOST_USER,
        [reservation.user.email]
    )

    email.attach_alternative(html_content, "text/html")

    try:
        email.send()
    except:
        pass
def send_status_email(reservation):

    is_ok = reservation.statut == "Acceptée"

    color = "#16a34a" if is_ok else "#dc2626"
    bg = "#ecfdf5" if is_ok else "#fef2f2"
    icon = "✅" if is_ok else "❌"
    titre = "Réservation confirmée" if is_ok else "Réservation refusée"

    html_content = f"""
    <html>
    <body style="margin:0; padding:0; background:#f4f6f9; font-family:Arial, sans-serif;">

    <div style="max-width:650px; margin:30px auto; background:white; border-radius:18px; overflow:hidden; box-shadow:0 15px 40px rgba(0,0,0,0.08);">

        <!-- HEADER -->
        <div style="background:{color}; padding:25px; text-align:center; color:white;">
            <h2 style="margin:0;">{icon} {titre}</h2>
            <p style="margin:5px 0 0; opacity:0.9;">Restaurant {reservation.resto.nom}</p>
        </div>

        <!-- CONTENU -->
        <div style="padding:25px;">

            <p style="font-size:16px;">Bonjour <strong>{reservation.user.nom}</strong>,</p>

            <p style="color:#444;">
                Nous vous informons que le statut de votre réservation a été mis à jour.
            </p>

            <!-- STATUT BOX -->
            <div style="background:{bg}; padding:18px; border-radius:12px; margin:20px 0;">
                <h3 style="margin:0; color:{color};">{icon} {reservation.statut}</h3>
            </div>

            <!-- DETAILS -->
            <div style="background:#f9fafc; padding:18px; border-radius:12px;">

                <p><strong>🏨 Restaurant :</strong> {reservation.resto.nom}</p>
                <p><strong>📍 Adresse :</strong> {reservation.resto.adresse}</p>
                <p><strong>📅 Date :</strong> {reservation.date}</p>
                <p><strong>⏰ Heure de début :</strong> {reservation.heure_d}</p>
                <p><strong>⏰ Heure de fin :</strong> {reservation.heure_f}</p>
                <p><strong>👥 Nombre de personnes :</strong> {reservation.nbr_personne}</p>

            </div>

            <!-- CONSEILS -->
            {"<div style='margin-top:20px;'>" if is_ok else ""}

            {"""
            <p>✅ Merci de vous présenter 10 minutes avant l'heure.</p>
            <p>📞 Contactez le restaurant en cas de retard.</p>
            <p>📍 Pensez à activer votre GPS pour trouver facilement l'établissement.</p>
            """ if is_ok else """
            <p>😔 Nous sommes désolés, cette réservation n’a pas pu être acceptée.</p>
            <p>👉 Vous pouvez essayer un autre créneau ou un autre restaurant.</p>
            """}

            {"</div>" if is_ok else ""}

            <!-- ACTION BUTTON -->
            <div style="text-align:center; margin-top:30px;">
                <a href="#" style="
                    background:{color};
                    color:white;
                    padding:14px 22px;
                    border-radius:10px;
                    text-decoration:none;
                    font-weight:600;
                    display:inline-block;
                ">
                    {"Voir ma réservation" if is_ok else "Réserver à nouveau"}
                </a>
            </div>

        </div>

        <!-- FOOTER -->
        <div style="background:#f1f5f9; padding:15px; text-align:center; font-size:12px; color:#666;">
            <p>©  2026 FOOD WARD TOUS DROITS RESERVES</p>
            <p>Besoin d'aide ? Contactez notre support</p>
        </div>

    </div>

    </body>
    </html>
    """

    email = EmailMultiAlternatives(
        "📢 Mise à jour de votre réservation",
        "",
        settings.EMAIL_HOST_USER,
        [reservation.user.email]
    )

    email.attach_alternative(html_content, "text/html")

    try:
        email.send()
    except Exception as e:
        print("Erreur email:", e)
        
def accepter_reservation(request, id):
    
    r = reservations.objects.get(id=id)

    ok = attribuer_tables(r.resto, r.date, r.heure_d, r.heure_f, r.nbr_personne)

    if not ok:
        request.session["status_r"] = "error"
        request.session["message_r"] = "❌ Pas assez de tables disponibles"
        return redirect("borduserf")

    r.statut = "Acceptée"
    r.tables.set(ok)
    r.save()
    

    request.session["status_r"] = "success"
    request.session["message_r"] = "✅ Réservation acceptée avec tables attribuées"
    
    send_status_email(r)
    return redirect("borduserf")

def refuser_reservation(request, id):
    reservation = get_object_or_404(reservations, id=id)
    reservation.statut = "Refusée"
    reservation.save()
    send_status_email(reservation)
    return redirect("borduserf")

def accepter_reservationj(request, id):
    r = reservations.objects.get(id=id)

    ok = attribuer_tables(r.resto, r.date, r.heure_d, r.heure_f, r.nbr_personne)

    if not ok:
        request.session["status_r"] = "error"
        request.session["message_r"] = "❌ Pas assez de tables disponibles"
        return redirect("bordnotif")
    r.statut = "Acceptée"
    r.tables.set(ok)
    r.save()
    request.session["status_r"] = "success"
    request.session["message_r"] = "✅ Réservation acceptée avec tables attribuées"
    
    send_status_email(r)
    return redirect("bordnotif")

def refuser_reservationj(request, id):
    reservation = get_object_or_404(reservations, id=id)
    reservation.statut = "Refusée"
    reservation.save()
    send_status_email(reservation)
    return redirect("bordnotif")

def present_reservationj(request, id):
    reservation = get_object_or_404(reservations, id=id)
    reservation.statut = "Présent"
    reservation.save()
    send_status(reservation)
    return redirect("bordnotif")

def absent_reservationj(request, id):
    reservation = get_object_or_404(reservations, id=id)
    reservation.statut = "Absent"
    reservation.save()
    send_status(reservation)
    return redirect("bordnotif")
    
def mettre_a_jour_reservations():
    now = timezone.localtime(timezone.now())

    reservations_a_verifier = reservations.objects.exclude(
        statut__in=["Annulée", "Terminée"]
    )

    for r in reservations_a_verifier:
        # 🔥 Début
        debut_naif = datetime.combine(r.date, r.heure_d)
        debut = timezone.make_aware(debut_naif, timezone.get_current_timezone())

        # 🔥 Fin
        fin_naif = datetime.combine(r.date, r.heure_f)
        fin = timezone.make_aware(fin_naif, timezone.get_current_timezone())

        # 🔥 CAS 1 : réservation terminée
        if now > fin:
            if r.statut == "En cours":
                r.statut = "Terminée"
            elif r.statut == "En Retard":
                r.statut = "Absent(e)"
            else:
                r.statut = "Annulée"
            r.save()

        # 🔥 CAS 2 : client en cours (optionnel)
        elif debut <= now <= fin:
            if r.statut == "Acceptée":
                r.statut = "En Retard"
            elif r.statut == "Présent":
                r.statut = "En cours"
            r.save()
            
def supprimerReserv(request, id):
    reser = get_object_or_404(reservations, id=id)
    reser.delete()
    return redirect(borduser)

def details_user(request, id):
    user = get_object_or_404(users, id=id)
    if "resto_id" not in request.session:
        return redirect("ConnexionRestaurant")
    resto = restaurants.objects.get(id=request.session["resto_id"])
    
    reser = reservations.objects.filter(user=user, resto=resto).order_by("-date", "-heure_d")
    derniere = reservations.objects.filter(
        user=user,
        resto=resto,
        statut__iexact="Terminée"
    ).order_by('-date', '-heure_d').first()
    context = {
        "user": user,
        "reser": reser,
        "nbr_reser": reser.count(),
        "derniere": derniere
    }
    return render(request, "bulle.html", context)

# commentaire

def commant(request, id):
    
    if "user_id" not in request.session:
        return redirect("connexionUser")
    user_id = request.session.get("user_id")
    user = users.objects.get(id=user_id)
    resto = restaurants.objects.get(id=id)
    
    if request.method == "POST":
        note_plat = request.POST.get("plat")
        note_ambiance = request.POST.get("ambiance")
        note_service = request.POST.get("service")
        description = request.POST.get("comment")
        commentaires.objects.create(
            note_plat=note_plat,
            note_ambiance=note_ambiance,
            note_service=note_service,
            description=description,
            date=timezone.now().date(),
            heure=timezone.now().time(),
            user=user,
            resto=resto
        )
        
        return redirect("presentationRestaurant", id=resto.id)
    
    return redirect("presentationRestaurant", id=resto.id)
def like_commentaire(request, id):
    if "user_id" not in request.session:
        return redirect("connexionUser")
    user_id = request.session.get("user_id")
    user = users.objects.get(id=user_id)
    
    commentaire = commentaires.objects.get(id=id)
    
    like_existant = like.objects.filter(commentaire=commentaire, user=user).first()
    
    if like_existant:
        like_existant.delete()
    else:
        like.objects.create(commentaire=commentaire, user=user)
    
    return redirect("presentationRestaurant", id=commentaire.resto.id)

# ajouter un plat

def ajouter_plat(request):
    if request.method == "POST":
        nom = request.POST.get("nom")
        prix = request.POST.get("prix")
        categorie = request.POST.get("categorie")
        type = request.POST.get("type")
        description = request.POST.get("description")
        
        image = request.FILES["image"]
        
        resto_id =request.session.get("resto_id")
        resto = restaurants.objects.get(id = resto_id)
        
        plats.objects.create(
            nom = nom,
            image = image,
            prix = prix,
            categorie = categorie,
            type_cuisine = cuisine.objects.get(type_cuisine=type),
            description = description,
            resto = resto
        )
        
        return redirect("bordmenu")
    return redirect("bordmenu")

def modifier_plat(request, id):
    if request.method == "POST":
        plat = plats.objects.get(id=id)
        plat.nom = request.POST.get("nom")
        plat.prix = request.POST.get("prix")
        plat.categorie = request.POST.get("categorie")
        plat.type_cuisine = cuisine.objects.get(type_cuisine = request.POST.get("type")) 
        plat.description = request.POST.get("description")
        
        if "profil" in request.FILES:
            plat.image = request.FILES["image"]
            
        plat.save()
        
        return redirect("bordmodif")
    return redirect("bordmodif")
def tchat_admin(request):
    user = users.objects.get(id=request.session.get("user_id"))

    selected_user = users.objects.get(role='administrateur')

    messages = Tchat.objects.filter(
        Q(envoyeur=user, recepteur=selected_user) |
        Q(envoyeur=selected_user, recepteur=user)
        ).order_by("date_envoi")

    if request.method == "POST":
        contenu = request.POST.get("message")
        if contenu:
            Tchat.objects.create(
                    envoyeur=user,
                    recepteur=selected_user,
                    message=contenu,
                    date_envoi=timezone.now()
                    )
    return redirect(borduser)

def tchat(request):
    user = users.objects.get(id=request.session.get("user_id"))
    

    if request.method == "POST":
        contenu = request.POST.get("message")
        id_user = request.POST.get("id")
        selected_user = users.objects.get(id=id_user)
        if contenu:
            Tchat.objects.create(
                    envoyeur=user,
                    recepteur=selected_user,
                    message=contenu,
                    date_envoi=timezone.now()
                    )
    return redirect(bordAdmin)




def export_users_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="utilisateurs.csv"'

    writer = csv.writer(response, delimiter=';')
    writer.writerow(['ID', 'Nom', 'Email', 'Téléphone', 'Adresse'])

    user = users.objects.all()

    for u in user:
        writer.writerow([u.id, u.nom, u.email, u.telephone, u.adresse])

    return response

def export_users_excel(request):

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Utilisateurs"

    sheet.append(["ID","Nom","Email","Téléphone","Adresse"])

    user = users.objects.all()

    for u in user:
        sheet.append([u.id, u.nom, u.email, u.telephone, u.adresse])

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    response['Content-Disposition'] = 'attachment; filename=utilisateurs.xlsx'

    workbook.save(response)

    return response

def export_users_pdf(request):

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="rapport_utilisateurs.pdf"'

    doc = SimpleDocTemplate(response, pagesize=A4)

    styles = getSampleStyleSheet()
    elements = []
     # LOGO
    logo_path = "static/images/icon-144x144.png"  # chemin de ton logo

    if os.path.exists(logo_path):
        logo = Image(logo_path, width=30, height=30)
        inf = Paragraph(f" FOODS WARS ", styles['Title'])
        data = ([[logo, inf]]  )
        tabl = Table(data)
        
        tabl.setStyle(TableStyle([

        ('LEFTPADDING',(0,0),(-1,-1),0),
        ('RIGHTPADDING',(0,0),(-1,-1),0),
        ('TOPPADDING',(0,0),(-1,-1),0),
        ('BOTTOMPADDING',(0,0),(-1,-1),0),

        ('VALIGN',(0,0),(-1,-1),'MIDDLE')

        ]))
        elements.append(tabl)
        elements.append(Spacer(1, 20))
    # Titre
    titre = Paragraph("Rapport des Utilisateurs", styles['Title'])
    elements.append(titre)

    elements.append(Spacer(1, 10))

    # Date
    date_export = datetime.now().strftime("%d/%m/%Y %H:%M")

    info = Paragraph(f"Date d'export : {date_export}", styles['Normal'])
    elements.append(info)

    elements.append(Spacer(1, 20))

    # Tableau
    data = [
        ["ID", "Nom", "Email", "Téléphone", "Adresse", "Rôle", "Statut"]
    ]

    user = users.objects.all()

    for u in user:

        statut = "Actif" if u.etat == "active" else "Bloqué"

        data.append([
            u.id,
            u.nom,
            u.email,
            u.telephone,
            u.adresse,
            u.role,
            statut
        ])

    table = Table(data)

    table.setStyle(TableStyle([

        # Couleur entête
        ('BACKGROUND',(0,0),(-1,0),colors.darkblue),

        # Texte entête
        ('TEXTCOLOR',(0,0),(-1,0),colors.white),

        # Alignement
        ('ALIGN',(0,0),(-1,-1),'CENTER'),

        # Police entête
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),

        # Taille texte
        ('FONTSIZE',(0,0),(-1,-1),13),

        # Bordures
        ('GRID',(0,0),(-1,-1),1,colors.grey),

        # padding
        ('BOTTOMPADDING',(0,0),(-1,0),15),

        # Couleur lignes
        ('BACKGROUND',(0,1),(-1,-1),colors.whitesmoke)

    ]))

    elements.append(table)

    elements.append(Spacer(1, 20))

    # Footer
    footer = Paragraph(
        "Plateforme de localisation et réservation de restaurants FOODS WARS © 2026",
        styles['Italic']
    )

    elements.append(footer)

    doc.build(elements)

    return response

def export_restaurants_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="restaurants.csv"'
    writer = csv.writer(response, delimiter=';')
    writer.writerow(['ID', 'Nom', 'Adresse', 'Téléphone', 'Places'])

    restos = restaurants.objects.all()

    for r in restos:
        writer.writerow([r.id, r.nom, r.adresse, r.tel, r.place])

    return response

def export_restaurants_excel(request):

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Restaurants"

    sheet.append(["ID","Nom","Proprietaire","Adresse","Téléphone","Places","Nombre d'etoiles"])

    restos = restaurants.objects.all()

    for r in restos:
        sheet.append([r.id, r.nom, r.user.nom, r.adresse, r.tel, r.place, r.nbre_etoile])

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    response['Content-Disposition'] = 'attachment; filename=utilisateurs.xlsx'

    workbook.save(response)

    return response
def export_restaurants_pdf(request):

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="rapport_restaurants.pdf"'

    doc = SimpleDocTemplate(response, pagesize=A4)

    styles = getSampleStyleSheet()
    elements = []

    # LOGO
    logo_path = "static/images/icon-144x144.png"  # chemin de ton logo

    if os.path.exists(logo_path):
        logo = Image(logo_path, width=30, height=30)
        inf = Paragraph(f" FOODS WARS ", styles['Title'])
        data = ([[logo, inf]]  )
        tabl = Table(data)
        
        tabl.setStyle(TableStyle([

        ('LEFTPADDING',(0,0),(-1,-1),0),
        ('RIGHTPADDING',(0,0),(-1,-1),0),
        ('TOPPADDING',(0,0),(-1,-1),0),
        ('BOTTOMPADDING',(0,0),(-1,-1),0),

        ('VALIGN',(0,0),(-1,-1),'MIDDLE')

        ]))
        elements.append(tabl)
        elements.append(Spacer(1, 20))
    # TITRE
    title = Paragraph("RAPPORT DES RESTAURANTS", styles['Title'])
    elements.append(title)

    elements.append(Spacer(1, 10))

    # DATE
    date = datetime.now().strftime("%d %B %Y   %H:%M")

    info = Paragraph(f"Date d'export : {date}", styles['Normal'])
    elements.append(info)

    elements.append(Spacer(1, 20))

    # TABLEAU
    data = [
        ["ID","Nom","Propriétaire","Adresse","Téléphone","Places","Statut"]
    ]

    restau = restaurants.objects.all()

    for r in restau:
        data.append([
            r.id,
            r.nom,
            r.user.nom,
            r.adresse,
            r.tel,
            r.place,
            r.Etat
        ])

    table = Table(data)

    table.setStyle(TableStyle([

        # couleur header
        ('BACKGROUND',(0,0),(-1,0),colors.darkgreen),

        # texte header
        ('TEXTCOLOR',(0,0),(-1,0),colors.white),

        # alignement
        ('ALIGN',(0,0),(-1,-1),'CENTER'),

        # police
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),

        ('FONTSIZE',(0,0),(-1,-1),13),

        # padding
        ('BOTTOMPADDING',(0,0),(-1,0),15),

        # lignes
        ('GRID',(0,0),(-1,-1),1,colors.grey),

        # couleur lignes
        ('BACKGROUND',(0,1),(-1,-1),colors.whitesmoke),

    ]))

    elements.append(table)

    elements.append(Spacer(1, 30))

    # FOOTER
    footer = Paragraph("Plateforme de localisation et réservation des restaurants FOODS WARS © 2026", styles['Italic'])
    elements.append(footer)

    doc.build(elements)

    return response

def export_reservations_csv(request):
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="reservations.csv"'

    writer = csv.writer(response, delimiter=';')
    writer.writerow(['ID', 'Utilisateur', 'Restaurant', 'Date'])

    reservation = reservations.objects.all()

    for r in reservation:
        writer.writerow([r.id, r.user, r.resto, r.date])

    return response
def export_reservations_excel(request):

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Reservations"
    sheet.append(["ID","Utilisateur","Restaurant","Date","Heure de debut","Heure de fin", "Statut"   ])

    restos = reservations.objects.all()

    for r in restos:
        sheet.append([r.id, r.user.nom, r.resto.nom, r.date, r.heure_d,r.heure_f, r.statut])

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    response['Content-Disposition'] = 'attachment; filename=reservations.xlsx'

    workbook.save(response)

    return response


def export_reservations_pdf(request):

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="rapport_reservations.pdf"'

    doc = SimpleDocTemplate(response, pagesize=A4)

    styles = getSampleStyleSheet()
    elements = []

    # LOGO
    logo_path = "static/images/icon-144x144.png"  # chemin de ton logo

    if os.path.exists(logo_path):
        logo = Image(logo_path, width=30, height=30)
        inf = Paragraph(f" FOODS WARS ", styles['Title'])
        data = ([[logo, inf]]  )
        tabl = Table(data)
        
        tabl.setStyle(TableStyle([

        ('LEFTPADDING',(0,0),(-1,-1),0),
        ('RIGHTPADDING',(0,0),(-1,-1),0),
        ('TOPPADDING',(0,0),(-1,-1),0),
        ('BOTTOMPADDING',(0,0),(-1,-1),0),

        ('VALIGN',(0,0),(-1,-1),'MIDDLE')

        ]))
        elements.append(tabl)
        elements.append(Spacer(1, 20))
    # TITRE
    title = Paragraph("RAPPORT DES RESERVATIONS", styles['Title'])
    elements.append(title)

    elements.append(Spacer(1, 10))

    # DATE
    date = datetime.now().strftime("%d %B %Y   %H:%M")

    info = Paragraph(f"Date d'export : {date}", styles['Normal'])
    elements.append(info)

    elements.append(Spacer(1, 20))

    # TABLEAU
    data = [
        ["ID","Utilisateur","Restaurant","Date","Heure de debut","Heure de fin", "Statut","Nombre de personnes" ]
    ]

    restau = reservations.objects.all()

    for r in restau:
        data.append([
            r.id,
            r.user.nom,
            r.resto.nom,
            r.date ,
            r.heure_d,
            r.heure_f,
            r.statut,
            r.nbr_personne
        ])

    table = Table(data)

    table.setStyle(TableStyle([

        # couleur header
        ('BACKGROUND',(0,0),(-1,0),colors.darkgreen),

        # texte header
        ('TEXTCOLOR',(0,0),(-1,0),colors.white),

        # alignement
        ('ALIGN',(0,0),(-1,-1),'CENTER'),

        # police
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),

        ('FONTSIZE',(0,0),(-1,-1),13),

        # padding
        ('BOTTOMPADDING',(0,0),(-1,0),15),

        # lignes
        ('GRID',(0,0),(-1,-1),1,colors.grey),

        # couleur lignes
        ('BACKGROUND',(0,1),(-1,-1),colors.whitesmoke),

    ]))

    elements.append(table)

    elements.append(Spacer(1, 30))

    # FOOTER
    footer = Paragraph("Plateforme de localisation et réservation des restaurants FOODS WARS © 2026", styles['Italic'])
    elements.append(footer)

    doc.build(elements)

    return response


JOURS = ["lundi","mardi","mercredi","jeudi","vendredi","samedi","dimanche"]

def gestion_horaires(request):

    resto_id = request.session.get("resto_id")
    resto = restaurants.objects.get(id=resto_id)

    if request.method == "POST":

        for jour in JOURS:

            ouvert = request.POST.get(f"{jour}_ouvert") == "on"

            om = request.POST.get(f"{jour}_om")
            fm = request.POST.get(f"{jour}_fm")
            os = request.POST.get(f"{jour}_os")
            fs = request.POST.get(f"{jour}_fs")

            horaire, created = Horaire.objects.get_or_create(
                restaurant=resto,
                jour=jour
            )

            horaire.ouvert = ouvert
            horaire.ouverture_matin = om or None
            horaire.fermeture_matin = fm or None
            horaire.ouverture_soir = os or None
            horaire.fermeture_soir = fs or None

            horaire.save()

        return redirect("bordcalendar")

    horaires = Horaire.objects.filter(restaurant=resto)

    data = {h.jour: h for h in horaires}

    return redirect("bordcalendar")
    
    
def get_report_data(request):

    resto_id = request.session.get("resto_id")
    resto = restaurants.objects.get(id=resto_id)

    qs = reservations.objects.filter(resto=resto)

    date_debut = request.GET.get("date_debut")
    date_fin = request.GET.get("date_fin")
    statut = request.GET.get("statut")

    if date_debut and date_fin:
        qs = qs.filter(date__range=[date_debut, date_fin])

    if statut:
        qs = qs.filter(statut=statut)

    # 🔥 STATS
    stats = {
        "total_reservations": qs.count(),
        "total_clients": qs.aggregate(Sum("nbr_personne"))["nbr_personne__sum"] or 0,
        "acceptees": qs.filter(statut="Acceptée").count(),
        "annulees": qs.filter(statut="Annulée").count(),
        "terminees": qs.filter(statut="Terminée").count(),
    }

    return qs, stats, resto
    
    
def export_csv_resto(request):

    qs, _, _ = get_report_data(request)

    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="rapport.csv"'

    writer = csv.writer(response)
    writer.writerow(['Client','Date','Heure de debut','Heure de fin','Personnes','Statut'])

    for r in qs:
        writer.writerow([r.nom, r.date, r.heure_d, r.heure_f, r.nbr_personne, r.statut])

    return response
    
def export_excel_resto(request):

    
    qs, stats, resto = get_report_data(request)

    wb = Workbook()
    ws = wb.active
    ws.title = "Rapport"

    # 🔥 TITRE
    ws.merge_cells('A1:E1')
    ws['A1'] = f"Rapport - {resto.nom}"
    ws['A1'].font = Font(size=16, bold=True)
    ws['A1'].alignment = Alignment(horizontal="center")

    # 🔥 STATS
    ws['A3'] = "Total réservations"
    ws['B3'] = stats["total_reservations"]

    ws['A4'] = "Total clients"
    ws['B4'] = stats["total_clients"]

    ws['A5'] = "Acceptées"
    ws['B5'] = stats["acceptees"]

    ws['A6'] = "Annulées"
    ws['B6'] = stats["annulees"]

    ws['A7'] = "Terminées"
    ws['B7'] = stats["terminees"]

    # 🔥 HEADER TABLE
    headers = ['Client', 'Date', 'Heure de debut', 'Heure de fin', 'Personnes', 'Statut']
    ws.append([])
    ws.append(headers)

    header_fill = PatternFill(start_color="00665a", end_color="00665a", fill_type="solid")

    for col in range(1, 7):
        cell = ws.cell(row=9, column=col)
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill

    # 🔥 DATA
    row = 10
    for r in qs:
        ws.cell(row=row, column=1, value=r.nom)
        ws.cell(row=row, column=2, value=str(r.date))
        ws.cell(row=row, column=3, value=str(r.heure_d))
        ws.cell(row=row, column=4, value=str(r.heure_f))
        ws.cell(row=row, column=5, value=r.nbr_personne)
        ws.cell(row=row, column=6, value=r.statut)
        row += 1

    # 🔥 AUTO WIDTH
    for i, col in enumerate(ws.columns, 1):
        max_length = 0
        column = get_column_letter(i)

    for cell in col:
        try:
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        except:
            pass
    
    chart = BarChart()
    chart.title = "Statistiques des réservations"

    data = Reference(ws, min_col=2, min_row=3, max_row=7)
    labels = Reference(ws, min_col=1, min_row=3, max_row=7)

    chart.add_data(data, titles_from_data=False)
    chart.set_categories(labels)

    ws.add_chart(chart, "G10")

    ws.column_dimensions[column].width = max_length + 3
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename=rapport_pro.xlsx'

    wb.save(response)

    return response
    

def export_pdf_resto(request):

    qs, stats, resto = get_report_data(request)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="rapport_pro.pdf"'

    doc = SimpleDocTemplate(response)
    styles = getSampleStyleSheet()

    elements = []
        # 🔥 GRAPH
    labels = ['Acceptées', 'Annulées', 'Terminées']
    values = [stats['acceptees'], stats['annulees'], stats['terminees']]

    plt.figure()
    plt.bar(labels, values)
    plt.title("Statistiques des réservations")

    chart_path = "chart.png"
    plt.savefig(chart_path)
    plt.close()


    # 🔥 HEADER
    elements.append(Paragraph(f"<font size=18><b>{resto.nom}</b></font>", styles['Title']))
    
        # DATE
    date = datetime.now().strftime("%d %B %Y   %H:%M")

    info = Paragraph(f"Date d'export : {date}", styles['Normal'])
    elements.append(info)

    elements.append(Spacer(1, 20))
    elements.append(Paragraph("<font size=16 color='#00665a'>Rapport des réservations</font>", styles['Normal']))
    elements.append(Spacer(1, 15))

    # 🔥 STATS (style carte)
    stats_data = [
        ["Total Réservations", stats['total_reservations']],
        ["Total Clients", stats['total_clients']],
        ["Acceptées", stats['acceptees']],
        ["Annulées", stats['annulees']],
        ["Terminées", stats['terminees']],
    ]

    stats_table = Table(stats_data, colWidths=[280, 150])

    stats_table.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,-1),colors.HexColor("#f8fafc")),
        ('TEXTCOLOR',(0,0),(-1,-1),colors.black),
        ('BOX',(0,0),(-1,-1),1,colors.HexColor("#00665a")),
        ('INNERGRID',(0,0),(-1,-1),0.5,colors.grey),
    ]))


    # 🔥 TABLEAU PRINCIPAL
    data = [['Client', 'Date', 'Heure de debut','Heure de fin', 'Pers.', 'Statut']]

    for r in qs:
        data.append([
            r.nom,
            str(r.date),
            str(r.heure_d),
            str(r.heure_f),
            str(r.nbr_personne),
            r.statut
        ])

    table = Table(data)

    table.setStyle(TableStyle([
        ('BACKGROUND',(0,0),(-1,0),colors.HexColor("#00665a")),
        ('TEXTCOLOR',(0,0),(-1,0),colors.white),
        ('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),

        ('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.white, colors.HexColor("#f1f5f9")]),

        ('ALIGN',(2,1),(-1,-1),'CENTER'),
        ('GRID',(0,0),(-1,-1),0.5,colors.grey),
        ('FONTSIZE',(0,0),(-1,-1),14),
                # padding
        ('BOTTOMPADDING',(0,0),(10,10),10),
        ('RIGHTPADDING',(0,0),(100,100),15),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 20))
    
    elements.append(stats_table)
    elements.append(Spacer(1, 20))
    
        # 🔥 AJOUT IMAGE
    elements.append(Image(chart_path, width=400, height=200))
    elements.append(Spacer(1, 20))

    # 🔥 FOOTER
    elements.append(Spacer(1, 20))
    
    # FOOTER
    footer = Paragraph("Plateforme de localisation et réservation des restaurants FOODS WARS © 2026", styles['Italic'])
    elements.append(footer)

    doc.build(elements)

    return response