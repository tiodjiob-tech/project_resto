const head = document.querySelector('header');
const ent1 = document.querySelector('#ent1');
const form = document.querySelector('#form');

window.addEventListener('scroll', () => {
    const scrollY = window.scrollY;
    if(scrollY !== 0 ){
        head.style.boxShadow = "2px 5px 8px rgba(89, 88, 88, 0.15)";
        head.style.transform = "translateY(-36px)";
    }else if(scrollY === 0){
        head.style.boxShadow = "0px 0px 0px rgba(89, 88, 88, 0)";
        head.style.transform = "translateY(0px)";
    }
    if (window.innerWidth >= 768) {
    if(scrollY > 400){
        ent1.style.transform = "translateX(-150px)";
        form.style.display = "flex";
        form.style.border = " solid 2px #d5d8dc";
        form.style.height = " 50px";
    }else if(scrollY < 400){
        ent1.style.transform = "translateX(0px)";
        form.style.display = "none";
    }
    }
});
let scrollpo = 0;
    function scrollC(direction) {

const scrolls = 200;
        
        const container = document.getElementById("con3");
        const maxc = container.scrollWidth - container.clientWidth; 
        
        if(direction === 'left'){
            scrollpo = scrollpo - 265;
        container.scrollTo({ left:  scrollpo, behavior: 'smooth'});
        }else  if(direction === 'right'){
            scrollpo = scrollpo + 265;
        container.scrollTo({ left:  scrollpo, behavior: 'smooth'});
        }

    }
    function scrollC0(direction) {

const scrolls = 200;
        
        const container = document.getElementById("con4");
        const maxc = container.scrollWidth - container.clientWidth; 
        
        if(direction === 'left'){
            scrollpo = scrollpo - 265;
        container.scrollTo({ left:  scrollpo, behavior: 'smooth'});
        }else  if(direction === 'right'){
            scrollpo = scrollpo + 265;
        container.scrollTo({ left:  scrollpo, behavior: 'smooth'});
        }

    }
    function scrollC1(direction) {

const scrolls = 200;
        
        const container = document.getElementById("con5");
        const maxc = container.scrollWidth - container.clientWidth; 
        
        if(direction === 'left'){
            scrollpo = scrollpo - 265;
        container.scrollTo({ left:  scrollpo, behavior: 'smooth'});
        }else  if(direction === 'right'){
            scrollpo = scrollpo + 265;
        container.scrollTo({ left:  scrollpo, behavior: 'smooth'});
        }

    }

    function scrollC2(direction) {

const scrolls = 200;
        
        const container = document.getElementById("con6");
        const maxc = container.scrollWidth - container.clientWidth; 
        
        if(direction === 'left'){
            scrollpo = scrollpo - 265;
        container.scrollTo({ left:  scrollpo, behavior: 'smooth'});
        }else  if(direction === 'right'){
            scrollpo = scrollpo + 265;
        container.scrollTo({ left:  scrollpo, behavior: 'smooth'});
        }

    }

const voir1 =    document.getElementById('voir1');
const cart0 =    document.getElementById('cart');
cart0.addEventListener('mouseover', function(){
    voir1.style.textDecoration = 'underline';
});
cart0.addEventListener('mouseout', function(){
    voir1.style.textDecoration = 'none';
});
const voir2 =    document.getElementById('voir2');
const  im1=    document.getElementById('im1');
im1.addEventListener('mouseover', function(){
    voir2.style.textDecoration = 'underline';
});
im1.addEventListener('mouseout', function(){
    voir2.style.textDecoration = 'none';
}); 


//    function underline1(){
//         document.getElementById('voir1').style.textDecoration = "underline";
//     }
//    function not_underline(){
//         document.getElementById('voir1').style.textDecoration = "none";
//     }


function autocomplete(inputId, suggestionId, type) {
    let input = document.getElementById(inputId);
    let suggestionBox = document.getElementById(suggestionId);

    // cacher au départ
    suggestionBox.style.display = "none";

    input.addEventListener("keyup", function () {
        let query = input.value.trim();

        // 🔥 si rien tapé → cacher
        if (query.length === 0) {
            suggestionBox.innerHTML = "";
            suggestionBox.style.display = "none";
            return;
        }

        fetch(`/CLIENTS/suggestion/?q=${query}&type=${type}`)
            .then(response => response.json())
            .then(data => {
                suggestionBox.innerHTML = "";

                // 🔥 si aucune donnée → cacher
                if (data.length === 0) {
                    suggestionBox.style.display = "none";
                    return;
                }

                // 🔥 afficher
                suggestionBox.style.display = "block";

                data.forEach(item => {
                    let li = document.createElement("li");
                    li.textContent = item;

                    li.onclick = function () {
                        input.value = item;
                        suggestionBox.innerHTML = "";
                        suggestionBox.style.display = "none"; // cacher après clic
                    };

                    suggestionBox.appendChild(li);
                });
            });
    });

    // 🔥 cacher quand on clique ailleurs
    document.addEventListener("click", function (e) {
        if (!input.contains(e.target)) {
            suggestionBox.style.display = "none";
        }
    });
}


// Activer pour les deux champs
autocomplete("inp1", "suggestions-ville", "ville");
autocomplete("inp2", "suggestions-resto", "resto");