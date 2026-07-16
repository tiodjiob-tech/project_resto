from django.contrib import admin
from .models import *


# Register your models here.
admin.site.register(users)
admin.site.register(restaurants)
admin.site.register(reservations)
admin.site.register(favoris)
admin.site.register(cuisine)
admin.site.register(plats)
admin.site.register(image_resto)
admin.site.register(commentaires)
admin.site.register(Tchat)
admin.site.register(Tables)