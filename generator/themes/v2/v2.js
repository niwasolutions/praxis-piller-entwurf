// Entwurf 2: abgelaufene Hinweise und Meldungen auch zwischen zwei Builds ausblenden. Speichert nichts.
(function () {
  var d = new Date();
  var heute = d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
  Array.prototype.forEach.call(document.querySelectorAll('[data-bis]'), function (el) {
    if (el.getAttribute('data-bis') < heute) el.hidden = true;
  });
})();
