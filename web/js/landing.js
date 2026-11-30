/* Landing interactions: catalog counts, FAQ accordion, sticky CTA visibility. */
(function () {
  'use strict';

  var TOOLS = window.REVIT_TOOLS || [];

  document.querySelectorAll('[data-count="tools"]').forEach(function (node) {
    node.textContent = String(TOOLS.length);
  });
  document.querySelectorAll('[data-count="documented"]').forEach(function (node) {
    node.textContent = String(TOOLS.filter(function (t) { return t.d === 1; }).length);
  });
  document.querySelectorAll('[data-count="write"]').forEach(function (node) {
    node.textContent = String(TOOLS.filter(function (t) { return t.s === 'WRITE'; }).length);
  });
  document.querySelectorAll('[data-count="read"]').forEach(function (node) {
    node.textContent = String(TOOLS.filter(function (t) { return t.s === 'READ'; }).length);
  });

  /* FAQ — one open row at a time. */
  var questions = Array.prototype.slice.call(document.querySelectorAll('.faq__q'));
  questions.forEach(function (button) {
    button.addEventListener('click', function () {
      var isOpen = button.getAttribute('aria-expanded') === 'true';
      questions.forEach(function (other) {
        other.setAttribute('aria-expanded', 'false');
        document.getElementById(other.getAttribute('aria-controls')).hidden = true;
      });
      if (!isOpen) {
        button.setAttribute('aria-expanded', 'true');
        document.getElementById(button.getAttribute('aria-controls')).hidden = false;
      }
    });
  });

  /* Sticky CTA appears once the hero action row leaves the viewport. */
  var sticky = document.querySelector('.sticky-cta');
  var heroCta = document.getElementById('heroCta');
  if (sticky && heroCta && window.IntersectionObserver) {
    sticky.dataset.show = 'false';
    new IntersectionObserver(function (entries) {
      sticky.dataset.show = entries[0].isIntersecting ? 'false' : 'true';
    }, { threshold: 0 }).observe(heroCta);
  }
})();
