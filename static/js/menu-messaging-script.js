const logoutBtn = document.getElementById('entconnect');
const popup = document.getElementById('popup');
const confirmLogout = document.getElementById('confirmLogout');
const cancelLogout = document.getElementById('cancelLogout');

logoutBtn.addEventListener('click', () => {
  popup.classList.add('show');
});

cancelLogout.addEventListener('click', () => {
  popup.classList.remove('show');
});

confirmLogout.addEventListener('click', () => {
  popup.classList.remove('show');
  console.log('Déconnecté');
  // window.location.href = "/logout"; // redirection éventuelle
});
document.addEventListener('DOMContentLoaded', () => {
    // 1. Gestion du Formulaire d'Ajout de Plat
    // const dishForm = document.getElementById('dish-form');
    // dishForm.addEventListener('submit', (e) => {
    //     e.preventDefault();
        
    //     const dishName = document.getElementById('dish-name').value;
    //     const dishPrice = document.getElementById('dish-price').value;
    //     const dishDescription = document.getElementById('dish-description').value;
    //     const dishImage = document.getElementById('dish-image').files[0];

    //     // Validation de base
    //     if (!dishName && !dishPrice && !dishDescription) {
    //         alert("Veuillez remplir tous les champs du plat.");
    //         return;
    //     }

    //     // --- Logique d'Enregistrement ---
        
    //     // 1. Logique pour le Fichier Image (côté client)
    //     let imageName = dishImage ? dishImage.name : "Pas d'image fournie";
        
    //     // 2. Simulation de l'appel API au Backend
    //     console.log("Envoi des données du nouveau plat au serveur...");
    //     console.log(`Nom: ${dishName}, Prix: ${dishPrice}€`);
    //     console.log(`Image à uploader: ${imageName}`);

    //     // Dans un vrai projet, le formulaire serait soumis avec FormData
    //     // pour inclure l'image :
    //     // const formData = new FormData(dishForm);
    //     // fetch('/api/dishes', { method: 'POST', body: formData });

    //     alert(`Le plat ${dishName} a été enregistré (simulation).`);
    //     dishForm.reset(); // Réinitialiser le formulaire après succès
    // });

    // 2. Gestion de la Messagerie
    const messagesList = document.getElementById('messages-list');
    
    // Ajout d'un écouteur d'événements pour les boutons de réponse
    messagesList.addEventListener('click', (e) => {
        if (e.target.classList.contains('btn-reply')) {
            handleMessageReply(e.target);
        }
    });

    function handleMessageReply(replyButton) {
        const messageCard = replyButton.closest('.message-card');
        const replyBox = messageCard.querySelector('.reply-box');
        const clientMessage = messageCard.querySelector('.message-body').textContent;
        const replyText = replyBox.value.trim();

        if (replyText.length === 0) {
            alert("Veuillez écrire votre message avant de répondre.");
            return;
        }

        // --- Logique d'Envoi de Réponse ---
        
        // 1. Simulation d'envoi
        console.log("Envoi de la réponse au client...");
        console.log(`Message client original: ${clientMessage.substring(0, 30)}...`);
        console.log(`Réponse envoyée: ${replyText}`);

        // 2. Mise à jour de l'interface (simuler que le message est traité)
        messageCard.style.opacity = 0.5; // Griser le message traité
        messageCard.style.border = '1px solid var(--success-color)';
        replyBox.disabled = true;
        replyButton.textContent = 'Répondu';
        replyButton.disabled = true;

        alert("Réponse envoyée (simulation) et message archivé.");
    }
    
    // Vous pouvez ici ajouter une fonction pour charger dynamiquement 
    // les messages existants (simulés) au chargement de la page.
});