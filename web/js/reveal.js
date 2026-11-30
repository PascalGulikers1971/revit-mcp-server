/* reveal.js — scroll reveal for Theme Pack 164. Plain-script build of the pack module:
   exposes window.initReveals(scope) instead of an ES export.
   Markup: <div data-reveal="theme" data-reveal-index="0">. Never on nav or above-the-fold chrome. */
(function () {
  'use strict';

  window.initReveals = function initReveals(scope) {
    scope = scope || document;
    if (!window.IntersectionObserver) return function () {};

    var root = scope.documentElement || scope;
    var groups = new Map();

    scope.querySelectorAll('[data-reveal]').forEach(function (el) {
      el.style.animation = 'none';
      el.style.opacity = '0';
      var scroller = el.closest('[data-reveal-root]');
      if (!groups.has(scroller)) groups.set(scroller, []);
      groups.get(scroller).push(el);
    });

    var observers = [];

    groups.forEach(function (els, scroller) {
      var observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          var el = entry.target;
          var styles = getComputedStyle(root);
          var name = el.dataset.reveal === 'theme'
            ? (styles.getPropertyValue('--tp-reveal').trim() || 'tp-up')
            : el.dataset.reveal;
          var duration = el.dataset.revealDur || styles.getPropertyValue('--tp-dur-slow').trim() || '500ms';
          var ease = styles.getPropertyValue('--tp-ease').trim() || 'ease';
          var stagger = parseFloat(styles.getPropertyValue('--tp-stagger')) || 60;
          var index = Number(el.dataset.revealIndex || 0);

          el.style.opacity = '';
          el.style.animation = name + ' ' + duration + ' ' + ease + ' ' + Math.round(index * stagger) + 'ms both';
          observer.unobserve(el);
        });
      }, { root: scroller, threshold: 0.2 });

      els.forEach(function (el) { observer.observe(el); });
      observers.push(observer);
    });

    return function () { observers.forEach(function (o) { o.disconnect(); }); };
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { window.initReveals(); });
  } else {
    window.initReveals();
  }
})();
