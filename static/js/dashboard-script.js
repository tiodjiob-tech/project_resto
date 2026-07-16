document.addEventListener('DOMContentLoaded', () => {
    // 1. D'abord, on déclare ordersList
    const ordersList = document.getElementById('orders-list');
    
    // // 2. Ensuite, on peut l'utiliser dans updateMetrics
    // updateMetrics();

    // // Gestionnaire d'événements pour le tableau
    // if (ordersList) {
    //     ordersList.addEventListener('click', (e) => {
    //         const target = e.target;
    //         if (target.classList.contains('btn-action')) {
    //             handleOrderAction(target);
    //         }
    //     });
    // }

    // setInterval(simulateNewOrder, 15000);

    // function updateMetrics() {
    //     const totalOrders = document.querySelector('.total-orders .metric');
    //     const newReservations = document.querySelector('.new-reservations .metric');
        
    //     if (ordersList) {  // Vérification de sécurité
    //         const newCount = ordersList.querySelectorAll('.new').length;
    //         totalOrders.textContent = (newCount + ordersList.children.length);
    //     }
        
    //     newReservations.textContent = Math.floor(Math.random() * 5); 
    // }

    // function handleOrderAction(button) {
    //     const row = button.closest('tr');
    //     const orderId = row.querySelector('td:first-child').textContent;
    //     const action = button.textContent;

    //     if (confirm(`Confirmer l'action "${action}" pour la commande ${orderId} ?`)) {
    //         // Logique de mise à jour (Backend API call irait ici)
            
    //         if (action === 'Accepter') {
    //             row.classList.remove('new');
    //             row.classList.add('preparing');
    //             row.querySelector('.status-new').textContent = 'En Préparation';
    //             row.querySelector('.status-new').classList.replace('status-new', 'status-preparing');
    //             button.textContent = 'Prêt';
    //             button.classList.replace('accept', 'ready');
    //         } else if (action === 'Prêt') {
    //             row.remove(); // Supprimer de la liste "En Cours"
    //             alert(`La commande ${orderId} est prête pour la livraison/le retrait!`);
    //         }
    //         updateMetrics();
    //     }
    // }

    // function simulateNewOrder() {
    //     const newId = `#202500${Math.floor(Math.random() * 100) + 50}`;
    //     const newClient = ['Sophie G.', 'Thomas D.', 'Carla M.'][Math.floor(Math.random() * 3)];
    //     const newAmount = (Math.random() * 50 + 20).toFixed(2);
    //     const newTime = new Date().toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });

    //     const newRow = document.createElement('tr');
    //     newRow.classList.add('new');
    //      newRow.innerHTML = `
    //         <td>${newId}</td>
    //         <td>${newClient}</td>
    //         <td class="status-new">NOUVELLE</td>
    //         <td>${newAmount} €</td>
    //         <td>${newTime}</td>
    //         <td><button class="btn-action accept">Accepter</button></td>
    //     `;

    //     // Insérer la nouvelle commande en haut du tableau
    //     ordersList.prepend(newRow);
        
    //     // Alerte visuelle ou sonore pour le gérant
    //    alert(`🔔 NOUVELLE COMMANDE: ${newId} (${newAmount} €)`);

    //     updateMetrics();
    // }
    
    // NOTE: Pour afficher le graphique (section "Performance des Ventes"), vous auriez besoin 
    // d'inclure la librairie Chart.js et d'ajouter le code JS pour générer le graphique ici.
});
// --- 4. Code pour Générer le Graphique des Ventes ---

function generateSalesChart() {

    const ctx = document.getElementById('salesChart');

    const data = {
        labels: labels,
        datasets: [{
            label: 'Reservations Journalieres',
            data: dataValues,
            backgroundColor: '#00665a71',
            borderColor: '#00665a',
            borderWidth: 2,
            tension: 0.3,
            fill: true
        }]
    };

    new Chart(ctx, {
        type: 'line',
        data: data,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                title: {
                    display: true,
                    text: 'Tendances des Reservations sur les 5 Derniers Jours'
                }
            },
            scales: {
                y: {
                    beginAtZero: true
                }
            }
        }
    });
}

// Appeler la fonction pour générer le graphique au chargement de la page
// Assurez-vous d'appeler cette fonction APRÈS que le DOM est chargé, 
// idéalement dans l'événement 'DOMContentLoaded' ou après le reste de votre logique JS.
// Si vous utilisez la structure fournie précédemment, insérez l'appel à la fin du bloc DOMContentLoaded.
generateSalesChart();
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
