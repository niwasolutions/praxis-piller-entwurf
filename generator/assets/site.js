// Praxis Piller Beispielentwurf: Menü und Demo-Formular. Speichert nichts, sendet nichts.
(function () {
  document.documentElement.classList.add('js');
  var btn = document.querySelector('.menu-toggle');
  var nav = document.getElementById('hauptmenue');
  if (btn && nav) {
    var mq = window.matchMedia('(max-width: 47.99rem)');
    function setup() {
      if (mq.matches) { btn.hidden = false; nav.classList.add('collapsed'); btn.setAttribute('aria-expanded', 'false'); }
      else { btn.hidden = true; nav.classList.remove('collapsed'); }
    }
    btn.addEventListener('click', function () {
      var open = btn.getAttribute('aria-expanded') === 'true';
      btn.setAttribute('aria-expanded', String(!open));
      nav.classList.toggle('collapsed', open);
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && btn.getAttribute('aria-expanded') === 'true') {
        btn.setAttribute('aria-expanded', 'false'); nav.classList.add('collapsed'); btn.focus();
      }
    });
    mq.addEventListener('change', setup); setup();
  }
  var form = document.getElementById('terminform');
  if (!form) return;
  var box = document.getElementById('fehler');
  var status = document.getElementById('status');
  function setErr(id, inputs, msg) {
    var p = document.getElementById(id);
    if (msg) { p.textContent = msg; p.hidden = false; } else { p.textContent = ''; p.hidden = true; }
    inputs.forEach(function (i) { if (msg) i.setAttribute('aria-invalid', 'true'); else i.removeAttribute('aria-invalid'); });
  }
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    status.textContent = '';
    var errors = [];
    var name = form.elements.name, tel = form.elements.tel, mail = form.elements.email, ds = form.elements.datenschutz;
    var st = form.querySelectorAll('input[name=standort]');
    var stOk = Array.prototype.some.call(st, function (r) { return r.checked; });
    setErr('name-err', [name], name.value.trim() ? '' : 'Bitte geben Sie Ihren Namen ein.');
    if (!name.value.trim()) errors.push(['name', 'Bitte geben Sie Ihren Namen ein.']);
    var kontaktFehlt = !tel.value.trim() && !mail.value.trim();
    setErr('kontakt-err', [tel, mail], kontaktFehlt ? 'Bitte geben Sie eine Telefonnummer oder eine E-Mail-Adresse an.' : '');
    if (kontaktFehlt) errors.push(['tel', 'Bitte geben Sie eine Telefonnummer oder eine E-Mail-Adresse an.']);
    var mailFalsch = mail.value.trim() && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(mail.value.trim());
    setErr('email-err', [mail], mailFalsch ? 'Die E-Mail-Adresse sieht nicht vollständig aus, zum Beispiel: name@beispiel.de' : '');
    if (mailFalsch) errors.push(['email', 'Die E-Mail-Adresse sieht nicht vollständig aus.']);
    setErr('standort-err', Array.prototype.slice.call(st), stOk ? '' : 'Bitte wählen Sie einen Standort.');
    if (!stOk) errors.push(['st1', 'Bitte wählen Sie einen Standort.']);
    setErr('ds-err', [ds], ds.checked ? '' : 'Bitte bestätigen Sie die Datenschutzhinweise.');
    if (!ds.checked) errors.push(['ds', 'Bitte bestätigen Sie die Datenschutzhinweise.']);
    if (errors.length) {
      box.innerHTML = '';
      var h = document.createElement('p'); h.textContent = 'Bitte prüfen Sie ' + errors.length + (errors.length === 1 ? ' Angabe:' : ' Angaben:'); box.appendChild(h);
      var ul = document.createElement('ul');
      errors.forEach(function (er) { var li = document.createElement('li'); var a = document.createElement('a'); a.href = '#' + er[0]; a.textContent = er[1]; li.appendChild(a); ul.appendChild(li); });
      box.appendChild(ul); box.hidden = false; box.focus();
      return;
    }
    box.hidden = true; box.innerHTML = '';
    if (form.elements.website.value) return; // Honeypot
    form.reset();
    status.textContent = 'Dies ist ein Beispielentwurf. Es wurde nichts gesendet. Im Echtbetrieb steht hier: Danke, Ihre Anfrage ist angekommen. Wir melden uns bei Ihnen.';
    status.focus();
  });
})();
