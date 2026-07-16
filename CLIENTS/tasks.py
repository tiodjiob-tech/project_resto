from django.utils import timezone
from datetime import timedelta
from .models import reservations
from .views import send_rappel_email

def rappel_reservations():

    now = timezone.localtime()
    target_time = now + timedelta(minutes=30)  # 🔥 1h avant

    reservations_a_rappeler = reservations.objects.filter(
        statut="Acceptée",
        date=target_time.date(),
        heure__hour=target_time.hour,
        heure__minute=target_time.minute
    )

    for r in reservations_a_rappeler:

        if not hasattr(r, "rappel_envoye"):  # sécurité simple

            try:
                if not r.rappel_envoye:
                    send_rappel_email(r)
                    r.rappel_envoye = True
                    r.save()
                print(f"Rappel envoyé à {r.user.email}")
            except Exception as e:
                print("Erreur rappel:", e)