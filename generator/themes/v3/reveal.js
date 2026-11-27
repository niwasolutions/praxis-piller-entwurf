// Entwurf 2: sanfte Einblendung beim Scrollen. Nur mit JavaScript, nur ohne "Bewegung reduzieren".
// Ohne JavaScript oder ohne IntersectionObserver bleibt alles sichtbar.
(function () {
  if (!('IntersectionObserver' in window)) return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var els = document.querySelectorAll('.band h2, .cards > li, .two > section, .steps > li, .content > h2, .cta');
  if (!els.length) return;
  var vh = window.innerHeight;
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (e) {
      if (e.isIntersecting) { e.target.classList.add('rv-in'); io.unobserve(e.target); }
    });
  }, { rootMargin: '0px 0px -8% 0px' });
  Array.prototype.forEach.call(els, function (el) {
    if (el.getBoundingClientRect().top < vh) return; // schon sichtbar: nicht verstecken
    el.classList.add('rv');
    io.observe(el);
  });
  // Fokus per Tastatur: Element sofort zeigen
  document.addEventListener('focusin', function (e) {
    var el = e.target.closest && e.target.closest('.rv');
    if (el) el.classList.add('rv-in');
  });
  window.addEventListener('beforeprint', function () {
    Array.prototype.forEach.call(document.querySelectorAll('.rv'), function (el) { el.classList.add('rv-in'); });
  });
})();
