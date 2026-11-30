(function () {
  var header = document.querySelector('.site-header');
  var toggle = document.getElementById('nav-toggle');
  var nav = document.getElementById('main-nav');

  var waFloat = document.querySelector('.wa-float');
  var hero = document.querySelector('.hero');

  // Header shadow on scroll; WhatsApp button appears once the hero is passed
  function onScroll() {
    header.classList.toggle('is-scrolled', window.scrollY > 10);
    if (waFloat) {
      var threshold = hero ? hero.offsetHeight * 0.6 : 0;
      waFloat.classList.toggle('is-visible', window.scrollY >= threshold);
    }
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // Mobile menu
  function setNav(open) {
    document.body.classList.toggle('nav-open', open);
    toggle.setAttribute('aria-expanded', open);
    toggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  }
  toggle.addEventListener('click', function () {
    setNav(!document.body.classList.contains('nav-open'));
  });
  nav.querySelectorAll('a').forEach(function (link) {
    link.addEventListener('click', function () { setNav(false); });
  });

  // Package dropdowns (Scuba 1 -> Scuba 2)
  function setPanel(id, open) {
    var panel = document.getElementById(id);
    if (!panel) return;
    panel.classList.toggle('is-open', open);
    if (open) panel.removeAttribute('inert'); else panel.setAttribute('inert', '');
    document.querySelectorAll('[data-toggle="' + id + '"]').forEach(function (btn) {
      btn.setAttribute('aria-expanded', open);
    });
    // Closing a panel also closes any panel nested inside it
    if (!open) {
      panel.querySelectorAll('.pkg-drop.is-open').forEach(function (child) { setPanel(child.id, false); });
    }
    return panel;
  }
  function scrollToPanel(panel) {
    setTimeout(function () {
      var top = panel.getBoundingClientRect().top + window.scrollY - header.offsetHeight - 24;
      window.scrollTo({ top: top, behavior: 'smooth' });
    }, 120);
  }
  document.querySelectorAll('[data-toggle]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var id = btn.getAttribute('data-toggle');
      var open = btn.getAttribute('aria-expanded') !== 'true';
      if (open) {
        // Only one tour panel open at a time
        var target = document.getElementById(id);
        if (target && target.parentNode.classList.contains('tour-grid')) {
          target.parentNode.querySelectorAll(':scope > .pkg-drop.is-open').forEach(function (other) {
            if (other !== target) setPanel(other.id, false);
          });
        }
      }
      var panel = setPanel(id, open);
      if (open && panel) scrollToPanel(panel);
    });
  });
  document.querySelectorAll('[data-close]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var id = btn.getAttribute('data-close');
      setPanel(id, false);
      var opener = document.querySelector('[data-toggle="' + id + '"]');
      if (opener) {
        opener.focus({ preventScroll: true });
        opener.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    });
  });

  // Booking forms: "Select"/"Choose" buttons open the form of their panel with the package preselected
  var today = new Date();
  var minDate = new Date(today.getTime() - today.getTimezoneOffset() * 60000).toISOString().slice(0, 10);

  document.querySelectorAll('form.booking').forEach(function (booking) {
    var drop = booking.closest('.pkg-drop');
    var scope = booking.closest('.pkg-options');
    var pkgField = booking.elements['package'];
    var dateField = booking.elements['date'];
    dateField.min = minDate;

    var markSelected = function () {
      scope.querySelectorAll('.pkg-card[data-packages]').forEach(function (card) {
        card.classList.toggle('is-selected', card.getAttribute('data-packages').split('|').indexOf(pkgField.value) > -1);
      });
    };
    pkgField.addEventListener('change', markSelected);

    scope.querySelectorAll('[data-select-package]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        pkgField.value = btn.getAttribute('data-select-package');
        markSelected();
        scrollToPanel(setPanel(drop.id, true));
        setTimeout(function () { dateField.focus({ preventScroll: true }); }, 700);
      });
    });

    booking.addEventListener('input', function (e) {
      var field = e.target.closest('.field');
      if (field && e.target.checkValidity()) field.classList.remove('is-invalid');
    });

    // Static site: the request is sent through WhatsApp
    booking.addEventListener('submit', function (e) {
      e.preventDefault();
      var firstInvalid = null;
      Array.prototype.forEach.call(booking.elements, function (el) {
        if (!el.name) return;
        var ok = el.checkValidity();
        el.closest('.field').classList.toggle('is-invalid', !ok);
        if (!ok && !firstInvalid) firstInvalid = el;
      });
      if (firstInvalid) { firstInvalid.focus(); return; }

      var f = booking.elements;
      var msg = [
        'Hi Bajovibes, I would like to book a package.',
        '',
        'Package: ' + f['package'].value,
        'Tour date: ' + f['date'].value,
        'Participants: ' + f['participants'].value,
        'Full name: ' + f['name'].value,
        'Email: ' + f['email'].value,
        'Phone: ' + f['phone'].value
      ].join('\n');
      window.open('https://wa.me/6282144716039?text=' + encodeURIComponent(msg), '_blank', 'noopener');
    });
  });

  // Reveal on scroll
  var items = document.querySelectorAll('.reveal');
  if (!('IntersectionObserver' in window)) {
    items.forEach(function (el) { el.classList.add('is-visible'); });
    return;
  }
  var io = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) return;
      var el = entry.target;
      var siblings = Array.prototype.filter.call(el.parentNode.children, function (c) {
        return c.classList.contains('reveal');
      });
      el.style.transitionDelay = Math.min(siblings.indexOf(el), 4) * 90 + 'ms';
      el.classList.add('is-visible');
      io.unobserve(el);
    });
  }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
  items.forEach(function (el) { io.observe(el); });
})();
