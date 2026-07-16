self.addEventListener('install', function(event) {
  console.log('Service Worker installé');
});

self.addEventListener('fetch', function(event) {
  // Ici tu peux ajouter du cache plus tard
});
self.addEventListener("install", event => {
  self.skipWaiting();
});

// self.addEventListener("activate", event => {
//   event.waitUntil(
//     caches.keys().then(names => {
//       return Promise.all(
//         names.map(name => caches.delete(name))
//       );
//     })
//   );
//   self.clients.claim();
// });