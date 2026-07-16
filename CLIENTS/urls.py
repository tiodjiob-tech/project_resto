from django.urls import path
from . views import *

from django.conf import settings
from django.conf.urls.static import static 
urlpatterns = [
    path('accueil/' , accueil , name="accueil"),
    path('suggestion/', suggestion, name='suggestion'),
    path('connexionUser/' , connexionUser , name="connexionUser"),
    path('presentationRestaurant/<int:id>/' , presentationRestaurant , name="presentationRestaurant"),
    path('autreRestaurant/' , autreRestaurant , name="autreRestaurant"),
    path('InscriptionRestaurant/' , InscriptionRestaurant , name="InscriptionRestaurant"),
    path('ConnexionRestaurant/' , ConnexionRestaurant , name="ConnexionRestaurant"),
    path('menuRestaurant/<int:id>/' , menuRestaurant , name="menuRestaurant"),
    path('top10/' , top10 , name="top10"),
    path('borduser/' , borduser , name="bordusers"),
    path('bordAdmin/' , bordAdmin , name="bordAdmin"),
    path('recherche/', recherche, name='recherche'),
    
    
    path('bordrestoAccuiel/' , connexionbordresto , name="connexionbordresto"),
    path("connexionduuser/", connexionduuser, name="connexionduuser"),
    
     
    path('bordaccuiel/' , bordaccuiel , name="bordaccuiel"), 
    path('bordbost/' , bordbost , name="bordbost"), 
    path('bordcalendar/' , bordcalendar , name="bordcalendar"), 
    path('bordmenu/' , bordmenu , name="bordmenu"), 
    path('bordmodif/' , bordmodif , name="bordmodif"), 
    path('bordnotif/' , bordnotif , name="bordnotif"), 
    path('borduserfrend/' , borduserf , name="borduserf"), 
    
    

    
    #inscription 
    path('inscriptionduuser/' , inscriptionduuser , name="inscriptionduuser"), 
    path('verification/', verification, name='verification'),
    path('verifier-code/', verifier_code, name='verifier_code'),
    path('renvoyer-code/', renvoyer_code, name='renvoyer_code'),
    path('inscriptionduresto/' , inscriptionduresto , name="inscriptionduresto"),
    
    #modification 
    path('modificationduuser/' , modificationduuser , name="modificationduuser"), 
    path('modificationduresto/' , modificationduresto , name="modificationduresto"),
    path("update-resto/<int:id>/", update_resto_status, name="update_resto_status"),
    
    
    #deconnexion 
    
    path("deconnexionduuser/", deconnexionduuser, name="deconnexionduuser"),
    path("deconnexionduresto/", deconnexionduresto, name="deconnexionduresto"),
    
    #blocage
    
    path("blocageduuser/<int:user_id>/", blocageduuser, name="blocageduuser"),
    
    # suppression
    path("suppressionduuser/<int:user_id>/", suppressionduuser, name="suppressionduuser"),
    
    path("delete-resto/<int:id>/", delete_resto, name="delete_resto"),
    
    #favoris
    path("Favoris/<int:id>/", Favoris, name="Favoris"),
    
    
    
    #reservation
    path("faire_reservation/<int:id>/", faire_reservation, name="faire_reservation"),
    path("manuel_reservation/", manuel_reservation, name="manuel_reservation"),
    path("accepter_reservation/<int:id>/", accepter_reservation, name="accepter_reservation"),
    path("refuser_reservation/<int:id>/", refuser_reservation, name="refuser_reservation"),
    path("present_reservation/<int:id>/", present_reservationj, name="present_reservationj"),
    path("absent_reservation/<int:id>/", absent_reservationj, name="absent_reservationj"),
    path("manuel_reservation/", manuel_reservation, name="manuel_reservation"),
    path("accepter_reservationj/<int:id>/", accepter_reservationj, name="accepter_reservationj"),
    path("refuser_reservationj/<int:id>/", refuser_reservationj, name="refuser_reservationj"),
    path("supprimerReserv/<int:id>/", supprimerReserv, name="supprimerReserv"),
    path("toggle_confirmation/", toggle_confirmation, name="toggle_confirmation"),
    path("toggle_rappel/", toggle_rappel, name="toggle_rappel"),
    
    #boost
    path("demander_boost/", demander_boost, name="demander_boost"),
    path("toggle_boost/<int:id>/", toggle_boost, name="toggle_boost"),
    
    # commentaire
    
    path("commant/<int:id>/", commant, name="commant"),
    path("like_commentaire/<int:id>/", like_commentaire, name="like_commentaire"),
    
    path("details_client/<int:id>/", details_user, name="details_user"),
    
    # ajouter table
    path("ajouter_table/", ajouter_table, name="ajouter_table"),
    path("save-position/<int:id>/", save_position, name="update_position"),
    
    # ajouter plat 
    path("ajouter_plat/", ajouter_plat, name="ajouter_plat"),
    path("modifier_plat/<int:id>/", modifier_plat, name="modifier_plat"),
    
    #tchat
    path("tchat_admin/", tchat_admin, name="tchat_admin"),
    path("tchat/", tchat, name="tchat"),
    
    
    path("export/users/csv/", export_users_csv, name="export_users_csv"),
    path("export/users/excel/", export_users_excel, name="export_users_excel"),
    path("export/users/pdf/", export_users_pdf, name="export_users_pdf"),
    path('export/restaurants/csv/', export_restaurants_csv, name='export_restaurants_csv'),
    path('export/restaurants/excel/', export_restaurants_excel, name='export_restaurants_excel'),
    path('export/restaurants/pdf/', export_restaurants_pdf, name='export_restaurants_pdf'),
    path('export/reservations/csv/', export_reservations_csv, name='export_reservations_csv'),
    path('export/reservations/excel/', export_reservations_excel, name='export_reservations_excel'),
    path('export/reservations/pdf/', export_reservations_pdf, name='export_reservations_pdf'),
    path('export/resto/csv/', export_excel_resto, name='export_excel_resto'),
    path('export/resto/excel/', export_csv_resto, name='export_csv_resto'),
    path('export/resto/pdf/', export_pdf_resto, name='export_pdf_resto'),

    #horaires
    path("gestion_horaires/", gestion_horaires, name="gestion_horaires"),
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)