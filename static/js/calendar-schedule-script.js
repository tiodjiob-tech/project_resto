// ... (Code des fonctions renderCalendar() et de la navigation non montré ici)
document.addEventListener("DOMContentLoaded", function () {
    const calendarDays = document.getElementById("calendar-days");
    const currentMonthYear = document.getElementById("current-month-year");
    const prevMonthBtn = document.getElementById("prev-month");
    const nextMonthBtn = document.getElementById("next-month");

    let currentDate = new Date();

    function renderCalendar(date) {
        calendarDays.innerHTML = "";

        const year = date.getFullYear();
        const month = date.getMonth();
        const today = new Date();

        const firstDayOfMonth = new Date(year, month, 1);
        let startDay = firstDayOfMonth.getDay();
        startDay = (startDay === 0) ? 6 : startDay - 1;

        const lastDateOfMonth = new Date(year, month + 1, 0).getDate();

        const monthNames = [
            "Janvier", "Février", "Mars", "Avril", "Mai", "Juin",
            "Juillet", "Août", "Septembre", "Octobre", "Novembre", "Décembre"
        ];
        currentMonthYear.textContent = `${monthNames[month]} ${year}`;

        // Jours vides avant le début du mois
        for (let i = 0; i < startDay; i++) {
            const emptyCell = document.createElement("div");
            emptyCell.classList.add("calendar-day", "empty");
            calendarDays.appendChild(emptyCell);
        }

        // Créer chaque jour du mois
        for (let day = 1; day <= lastDateOfMonth; day++) {
            const dayElement = document.createElement("div");
            dayElement.classList.add("calendar-day");
            dayElement.textContent = day;

            const thisDate = new Date(year, month, day);
            const isPast = thisDate < new Date(today.getFullYear(), today.getMonth(), today.getDate());
            const isWeekend = thisDate.getDay() === 0 || thisDate.getDay() === 6;

            if (day === today.getDate() && month === today.getMonth() && year === today.getFullYear()) {
                dayElement.classList.add("today");
            }

            // Désactiver les jours passés ou week-ends
            if (isPast) {
                dayElement.classList.add("disabled");
            } 
// Stocke la sélection actuelle
let selectedDayElement = null;

// ...

if (!isPast) {
    dayElement.classList.add("clickable");

    dayElement.addEventListener("click", () => {
        // Enlève la sélection précédente
        if (selectedDayElement) {
            selectedDayElement.classList.remove("selected");
            selectedDayElement = null;
        }else {

        // Applique la sélection au jour actuel
        dayElement.classList.add("selected");
        selectedDayElement = dayElement;
        }
        // Affiche ou traite la sélection
        // alert(`Réserver pour le ${day} ${monthNames[month]} ${year}`);
    });
}

            calendarDays.appendChild(dayElement);
        }
    }

    prevMonthBtn.addEventListener("click", () => {
        currentDate.setMonth(currentDate.getMonth() - 1);
        renderCalendar(currentDate);
    });

    nextMonthBtn.addEventListener("click", () => {
        currentDate.setMonth(currentDate.getMonth() + 1);
        renderCalendar(currentDate);
    });

    renderCalendar(currentDate);
});


    // --- 2. Gestion des Réservations Manuelles ---

    // document.getElementById('manual-reservation-form').addEventListener('submit', (e) => {
    //     e.preventDefault();
        
    //     const clientName = document.getElementById('res-client-name').value;
    //     const resDate = document.getElementById('res-date').value;
    //     const resTime = document.getElementById('res-time').value;
    //     const people = document.getElementById('res-people').value;

    //     // Validation simple (CORRECTION DES OPÉRATEURS LOGIQUES)
    //     if (!clientName || !resDate || !resTime || people < 1) {
    //         alert("Veuillez remplir tous les champs correctement.");
    //         return;
    //     }

    //     // --- Logique d'Enregistrement (Simulation) ---
    //     // CORRECTION DE LA CHAÎNE DE CARACTÈRES (Template literal `)
    //     console.log(`Réservation manuelle enregistrée: ${clientName}, ${people} personnes, le ${resDate} à ${resTime}`);
        
    //     // Mettre à jour la simulation de réservation
    //     simulatedReservations[resDate] = (simulatedReservations[resDate] || 0) + 1;
        
    //     // CORRECTION DE LA CHAÎNE DE CARACTÈRES (Template literal `)
    //     alert(`Réservation pour ${clientName} enregistrée et calendrier mis à jour !`);
        
    //     document.getElementById('manual-reservation-form').reset();
    //     renderCalendar(); // Rafraîchir le calendrier
    // });


    // --- 3. Gestion des Horaires (Jours Ouvrables) ---

//     const daysOfWeek = [
//         { label: 'Lundi', short: 'lun' },
//         { label: 'Mardi', short: 'mar' },
//         { label: 'Mercredi', short: 'mer' },
//         { label: 'Jeudi', short: 'jeu' },
//         { label: 'Vendredi', short: 'ven' },
//         { label: 'Samedi', short: 'sam' },
//         { label: 'Dimanche', short: 'dim' }
//     ];
// const scheduleEntriesContainer = document.getElementById("schedule-entries");
//     function renderScheduleForm() {
//         scheduleEntriesContainer.innerHTML = "";
//         daysOfWeek.forEach(day => {
//             const entry = document.createElement('div');
//             entry.className = 'schedule-entry';
            
//             // CORRECTION DE LA CHAÎNE DE CARACTÈRES (Template literal `)
//             entry.innerHTML = `
//                 <input type="checkbox" id="open-${day.short}" name="open-${day.short}" checked>
//                 <label class="schedule-day-label" for="open-${day.short}">${day.label}</label>
                
//                 <span>Ouverture :</span>
//                 <input type="time" id="start-${day.short}-lunch" value="11:30">
//                 <span>Fermeture :</span>
//                 <input type="time" id="end-${day.short}-lunch" value="14:00">
                
//                 <span>Soir :</span>
//                 <input type="time" id="start-${day.short}-dinner" value="18:30">
//                 <span>Fermeture :</span>
//                 <input type="time" id="end-${day.short}-dinner" value="22:30">
//             `;
//             scheduleEntriesContainer.appendChild(entry);

//             // Désactiver les heures si la case 'ouvert' est décochée
//             // CORRECTION DES SÉLECTEURS
//             const checkbox = entry.querySelector(`#open-${day.short}`);
//             const timeInputs = entry.querySelectorAll('input[type="time"]');
            
//             checkbox.addEventListener('change', () => {
//                 timeInputs.forEach(input => input.disabled = !checkbox.checked);
//             });
//         });
//     }

//     document.getElementById('schedule-form').addEventListener('submit', (e) => {
//         e.preventDefault();
        
//         const scheduleData = [];
        
//         daysOfWeek.forEach(day => {
//             // CORRECTION DES SÉLECTEURS
//             const isOpen = document.getElementById(`open-${day.short}`).checked;
            
//             scheduleData.push({
//                 day: day.label,
//                 open: isOpen,
//                 hours: isOpen ? [
//                     // CORRECTION DES SÉLECTEURS
//                     { start: document.getElementById(`start-${day.short}-lunch`).value, end: document.getElementById(`end-${day.short}-lunch`).value },
//                     // CORRECTION DES SÉLECTEURS
//                     { start: document.getElementById(`start-${day.short}-dinner`).value, end: document.getElementById(`end-${day.short}-dinner`).value }
//                 ] : null
//             });
//         });

//         // --- Logique d'Enregistrement (Simulation) ---
//         console.log("Horaires mis à jour et envoyés au serveur :", scheduleData);
//         alert("Horaires enregistrés avec succès !");
//     });

//     // --- Initialisation ---
//     // renderCalendar();
//     renderScheduleForm();
// ... (Fin du fichier JavaScript)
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

document.querySelectorAll(".day-row").forEach(row => {

    const checkbox = row.querySelector("input[type=checkbox]")
    const inputs = row.querySelectorAll("input[type=time]")

    function toggle(){
        inputs.forEach(i => i.disabled = !checkbox.checked)
    }

    checkbox.addEventListener("change", toggle)

    toggle()
})