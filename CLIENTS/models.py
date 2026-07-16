from django.db import models
from django.utils import timezone
from datetime import datetime

# Create your models here.
class users(models.Model):
    nom = models.CharField(max_length= 100)
    prenom = models.CharField(max_length= 100)
    email = models.EmailField()
    image = models.ImageField( upload_to='profil/', blank=True, default= 'user.png')
    telephone = models.CharField(max_length= 25, null=True, blank=True)
    adresse = models.CharField(max_length= 100)
    password = models.CharField()
    description = models.CharField(default='aucune préferance.')
    etat = models.CharField(max_length= 60, default= 'active')
    role = models.CharField(max_length= 35, default= 'user')
    
    def __str__(self):
        return f"{self.nom} {self.prenom}"
    

class  restaurants(models.Model):
    nom = models.CharField(max_length= 120)
    adresse = models.CharField(max_length= 60)
    nbre_etoile = models.IntegerField(default= 3)
    addition_moyen = models.IntegerField(default= 2000)
    description = models.CharField(default= 'le restaurants n a pas activé cete fonctionalite')
    profil = models.ImageField(  upload_to='resto/', blank=True, default= 'resto.jpeg')
    booste = models.IntegerField(default= 0)
    preuve = models.FileField( upload_to='resto/', blank=True, default= 'preuve.png' )
    Etat = models.CharField(default= 'semi-actif')
    place = models.IntegerField(default=4)
    email = models.EmailField()
    tel = models.CharField()
    password = models.CharField()
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    reduction = models.FloatField(default= 0)
    user = models.ForeignKey(users , on_delete=models.CASCADE)
    
    def __str__(self):
        return f"{self.nom} {self.adresse}"
    


# models.py

class Horaire(models.Model):

    JOURS = [
        ("lundi", "Lundi"),
        ("mardi", "Mardi"),
        ("mercredi", "Mercredi"),
        ("jeudi", "Jeudi"),
        ("vendredi", "Vendredi"),
        ("samedi", "Samedi"),
        ("dimanche", "Dimanche"),
    ]

    restaurant = models.ForeignKey(restaurants, on_delete=models.CASCADE)

    jour = models.CharField(max_length=10, choices=JOURS)

    ouvert = models.BooleanField(default=True)

    # Matin
    ouverture_matin = models.TimeField(null=True, blank=True)
    fermeture_matin = models.TimeField(null=True, blank=True)

    # Soir
    ouverture_soir = models.TimeField(null=True, blank=True)
    fermeture_soir = models.TimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.restaurant.nom} - {self.jour}"
    
    
    

class favoris(models.Model):
    resto = models.ForeignKey(restaurants , on_delete=models.CASCADE)
    user = models.ForeignKey(users , on_delete=models.CASCADE)
    
    def __str__(self):
        return f"{self.resto} {self.user}"
    
    
class cuisine(models.Model):
    type_cuisine = models.CharField(max_length= 35)
    
    def __str__(self):
        return f"{self.type_cuisine} "
    

class plats(models.Model):
    image = models.ImageField( upload_to='plats/', blank=True, default= 'user.png')
    nom = models.CharField( max_length=50)
    description = models.CharField()
    prix = models.FloatField()
    categorie = models.CharField( max_length=50)
    type_cuisine = models.ForeignKey(cuisine , on_delete=models.CASCADE)
    resto = models.ForeignKey(restaurants , on_delete=models.CASCADE)
    
    def __str__(self):
        return f"{self.nom}"

class image_resto(models.Model):
    image = models.ImageField( upload_to='image/', blank=True, default= 'user.png')
    nom = models.CharField( max_length=30)
    description = models.CharField( max_length=100)
    resto = models.ForeignKey(restaurants , on_delete=models.CASCADE)
    
    def __str__(self):
        return f"{self.nom}"
    

class commentaires(models.Model):
    note_plat = models.FloatField()
    note_ambiance = models.FloatField()
    note_service = models.FloatField()
    description = models.CharField( max_length=50)
    date = models.DateField( auto_now=False, auto_now_add=False)
    heure = models.TimeField( auto_now=False, auto_now_add=False)
    signal = models.CharField(default= 'deactivé', max_length=50)
    user = models.ForeignKey(users , on_delete=models.CASCADE)
    resto = models.ForeignKey(restaurants , on_delete=models.CASCADE)
    
    def __str__(self):
        return f"{self.description}"
    
class Confirmation(models.Model):

    ETATS = [
        ("active", "Activé"),
        ("desactive", "Désactivé"),
    ]

    resto = models.OneToOneField(restaurants, on_delete=models.CASCADE)
    etat = models.CharField(max_length=20, choices=ETATS, default="desactive")

    def __str__(self):
        return f"{self.resto.nom} - {self.etat}"

class RappelAuto(models.Model):

    ETATS = [
        ("active", "Activé"),
        ("desactive", "Désactivé"),
    ]

    resto = models.OneToOneField(restaurants, on_delete=models.CASCADE)
    etat = models.CharField(max_length=20, choices=ETATS, default="desactive")

    def __str__(self):
        return f"{self.resto.nom} - {self.etat}"

class DemandeBoost(models.Model):

    ETATS = [
        ("en_attente", "En attente"),
        ("accepte", "Accepté"),
        ("refuse", "Refusé"),
    ]
    resto = models.ForeignKey(
        restaurants,
        on_delete=models.CASCADE,
        related_name="demandes_boost"  # 🔥 important
    )
    statut = models.CharField(max_length=20, choices=ETATS, default="en_attente")
    date_demande = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.resto.nom} - {self.statut}"

class like(models.Model):
    commentaire = models.ForeignKey(commentaires , on_delete=models.CASCADE)
    user = models.ForeignKey(users , on_delete=models.CASCADE)
    
    def __str__(self):
        return f"{self.commentaire} {self.user}"
    
class Tables(models.Model):
    TYPES = [
        ("ronde", "Ronde"),
        ("carree", "Carrée"),
    ]

    numero = models.IntegerField()
    capacite = models.IntegerField()
    type_table = models.CharField(max_length=10, choices=TYPES, default="carree")

    position_x = models.FloatField(default=0)
    position_y = models.FloatField(default=0)

    resto = models.ForeignKey(restaurants, on_delete=models.CASCADE)
    disponible = models.BooleanField(default=True)

    def __str__(self):
        return f"Table {self.numero} ({self.capacite} places)"


class reservations(models.Model):
    nom = models.CharField(max_length=50)
    nbr_personne = models.IntegerField(default=1)
    statut = models.CharField(default='en attente', max_length=50)

    date = models.DateField()
    heure_d = models.TimeField()
    heure_f = models.TimeField()

    rappel_envoye = models.BooleanField(default=False)

    resto = models.ForeignKey(restaurants, on_delete=models.CASCADE)
    user = models.ForeignKey(users, on_delete=models.CASCADE)

    tables = models.ManyToManyField(Tables, blank=True, related_name="reservations")

    def __str__(self):
        return f"{self.nom} {self.statut}"

    # 🔥 datetime début
    def get_datetime_debut(self):
        dt = datetime.combine(self.date, self.heure_d)
        if timezone.is_naive(dt):
            dt = timezone.make_aware(dt, timezone.get_current_timezone())
        return dt

    # 🔥 datetime fin
    def get_datetime_fin(self):
        dt = datetime.combine(self.date, self.heure_f)
        if timezone.is_naive(dt):
            dt = timezone.make_aware(dt, timezone.get_current_timezone())
        return dt

    # 🔥 réservation passée
    def est_passee(self):
        dt_fin = datetime.combine(self.date, self.heure_f)

        if timezone.is_naive(dt_fin):
            dt_fin = timezone.make_aware(dt_fin, timezone.get_current_timezone())

        return dt_fin < timezone.localtime(timezone.now())

    # 🔥 réservation en cours
    def est_en_cours(self):
        now = timezone.now()
        return self.get_datetime_debut() <= now <= self.get_datetime_fin()

    # 🔥 réservation future
    def est_future(self):
        return self.get_datetime_debut() > timezone.now()
    

    
class Tchat(models.Model):

    envoyeur = models.ForeignKey(
        users,
        on_delete=models.CASCADE,
        related_name="messages_envoyes"
    )

    recepteur = models.ForeignKey(
        users,
        on_delete=models.CASCADE,
        related_name="messages_recus"
    )

    message = models.CharField(max_length=300)

    date_envoi = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.envoyeur} → {self.recepteur} : {self.message[:30]}"
    


class commande(models.Model):
    nom = models.CharField( max_length=50)
    heure = models.DateTimeField( auto_now=False, auto_now_add=False)
    Etat = models.CharField(default= 'en attente', max_length=50)
    nature = models.CharField(default= 'a recupéré' , max_length=50)
    plat = models.ForeignKey(plats , on_delete=models.CASCADE)
    nombre = models.IntegerField()
    client = models.ForeignKey(users , on_delete=models.CASCADE)
    resto = models.ForeignKey(restaurants , on_delete=models.CASCADE)
    
    
    def __str__(self):
        return f"{self.nom} {self.plat}"