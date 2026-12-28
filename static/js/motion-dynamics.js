/**
 * HudIsThinking — Lightweight Motion Dynamics Layer
 * Swup-safe, zero dependencies, prefers-reduced-motion aware.
 * Dynamics: Toggle squash, Magnetic button, Tap pill glide,
 * Skeleton handoff, Button to progress, Search expand, Velocity tilt.
 */
(function () {
  'use strict';

  const prefersReduced = () =>
    window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const isCoarsePointer = () =>
    window.matchMedia && window.matchMedia('(pointer: coarse)').matches;

  function triggerSquash(el) {
    if (!el || prefersReduced()) return;
    el.classList.remove('dyn-is-squashing');
    void el.offsetWidth;
    el.classList.add('dyn-is-squashing');
    setTimeout(() => el.classList.remove('dyn-is-squashing'), 360);
  }

  /* ---------------- 4. Tap Pill Glide ---------------- */
  function positionPill(group) {
    const indicator = group.querySelector(':scope > .dyn-pill-indicator');
    if (!indicator) return;
    const active = group.querySelector('.active');
    if (!active) {
      indicator.style.opacity = '0';
      return;
    }
    const gRect = group.getBoundingClientRect();
    const aRect = active.getBoundingClientRect();
    indicator.style.opacity = '1';
    indicator.style.width = aRect.width + 'px';
    indicator.style.height = aRect.height + 'px';
    indicator.style.transform = `translate3d(${aRect.left - gRect.left}px, ${aRect.top - gRect.top}px, 0)`;
  }

  function initPillGroups() {
    document.querySelectorAll('.dyn-pill-group').forEach((group) => {
      let indicator = group.querySelector(':scope > .dyn-pill-indicator');
      if (!indicator) {
        indicator = document.createElement('span');
        indicator.className = 'dyn-pill-indicator';
        indicator.setAttribute('aria-hidden', 'true');
        group.prepend(indicator);
      }
      requestAnimationFrame(() => positionPill(group));
    });
  }

  /* ---------------- 3. Magnetic Button ---------------- */
  function initMagnetic() {
    if (prefersReduced() || isCoarsePointer()) return;
    const selector = '[data-magnetic], .btn-header-connect, .btn-connect-primary, .btn-download';
    document.querySelectorAll(selector).forEach((btn) => {
      if (btn.dataset.dynMagBound) return;
      btn.dataset.dynMagBound = '1';
      btn.addEventListener('mousemove', (e) => {
        const rect = btn.getBoundingClientRect();
        const dx = (e.clientX - (rect.left + rect.width / 2)) / (rect.width / 2);
        const dy = (e.clientY - (rect.top + rect.height / 2)) / (rect.height / 2);
        btn.style.transform = `translate3d(${(dx * 5).toFixed(2)}px, ${(dy * 4).toFixed(2)}px, 0)`;
      });
      btn.addEventListener('mouseleave', () => {
        btn.style.transform = '';
      });
    });
  }

  /* ---------------- 9. Velocity Tilt (Buttery 60fps Lerp, Zero Jitter) ---------------- */
  function initTilt() {
    if (prefersReduced() || isCoarsePointer()) return;
    const selector = '.monochrome-card, .connect-pillar-card, [data-tilt]:not(.hit-node-popover)';
    document.querySelectorAll(selector).forEach((card) => {
      if (card.dataset.dynTiltBound) return;
      card.dataset.dynTiltBound = '1';

      let cachedRect = null;
      let targetRX = 0;
      let targetRY = 0;
      let curRX = 0;
      let curRY = 0;
      let rafId = null;
      let active = false;

      function tick() {
        const ease = active ? 0.14 : 0.11;
        curRX += (targetRX - curRX) * ease;
        curRY += (targetRY - curRY) * ease;

        if (!active && Math.abs(curRX) < 0.02 && Math.abs(curRY) < 0.02) {
          card.style.transform = '';
          card.style.willChange = '';
          rafId = null;
          return;
        }
        card.style.transform = `perspective(1000px) rotateX(${curRX.toFixed(3)}deg) rotateY(${curRY.toFixed(3)}deg)`;
        rafId = requestAnimationFrame(tick);
      }

      function ensureLoop() {
        if (!rafId) {
          card.style.willChange = 'transform';
          rafId = requestAnimationFrame(tick);
        }
      }

      card.addEventListener('mouseenter', () => {
        // Cache un-tilted rect once so tilt never oscillates its own coordinates
        card.style.transform = '';
        cachedRect = card.getBoundingClientRect();
        active = true;
        ensureLoop();
      });

      card.addEventListener('mousemove', (e) => {
        if (!cachedRect) cachedRect = card.getBoundingClientRect();
        const px = Math.max(-0.5, Math.min(0.5, (e.clientX - cachedRect.left) / cachedRect.width - 0.5));
        const py = Math.max(-0.5, Math.min(0.5, (e.clientY - cachedRect.top) / cachedRect.height - 0.5));
        // Subtle, weighted tilt (max ~2.4 deg) — zero jitter on long wide cards
        targetRY = px * 4.2;
        targetRX = -py * 4.2;
        ensureLoop();
      }, { passive: true });

      card.addEventListener('mouseleave', () => {
        active = false;
        cachedRect = null;
        targetRX = 0;
        targetRY = 0;
        ensureLoop();
      });
    });
  }

  /* ---------------- 6. Button to Progress ---------------- */
  function initProgressButtons() {
    document.querySelectorAll('.btn-download, .btn-copy-cite, [data-progress-btn]').forEach((btn) => {
      if (btn.dataset.dynProgBound) return;
      btn.dataset.dynProgBound = '1';
      btn.classList.add('dyn-progress-btn');
      btn.addEventListener('click', () => {
        btn.classList.add('is-progressing');
        setTimeout(() => {
          btn.classList.remove('is-progressing');
          btn.classList.add('is-done');
          setTimeout(() => btn.classList.remove('is-done'), 1400);
        }, 550);
      });
    });
  }

  /* ---------------- 8. Search Expand ---------------- */
  function initSearchExpand() {
    document.querySelectorAll('.dyn-search-expand').forEach((wrap) => {
      if (wrap.dataset.dynSearchBound) return;
      wrap.dataset.dynSearchBound = '1';
      const toggle = wrap.querySelector('.dyn-search-toggle');
      const input = wrap.querySelector('.dyn-search-input');
      const clear = wrap.querySelector('.dyn-search-clear');

      if (toggle && input) {
        toggle.addEventListener('click', () => {
          const open = wrap.classList.toggle('is-open');
          triggerSquash(toggle);
          if (open) setTimeout(() => input.focus(), 80);
        });
      }
      if (input) {
        input.addEventListener('input', () => {
          wrap.classList.toggle('has-value', input.value.trim().length > 0);
        });
      }
      if (clear && input) {
        clear.addEventListener('click', () => {
          input.value = '';
          wrap.classList.remove('has-value');
          input.dispatchEvent(new Event('input', { bubbles: true }));
          input.focus();
        });
      }
    });
  }

  /* ---------------- 5. Skeleton Handoff (Swup) ---------------- */
  let skelTimer = null;
  function getSkeletonEl() {
    let el = document.getElementById('hit-swup-skeleton');
    if (!el) {
      el = document.createElement('div');
      el.id = 'hit-swup-skeleton';
      el.className = 'hit-swup-skeleton';
      el.setAttribute('aria-hidden', 'true');
      el.innerHTML =
        '<div class="hit-skel-line is-title"></div>' +
        '<div class="hit-skel-line"></div>' +
        '<div class="hit-skel-line is-short"></div>' +
        '<div class="hit-skel-grid"><div class="hit-skel-card"></div><div class="hit-skel-card"></div></div>';
      document.body.appendChild(el);
    }
    return el;
  }

  function showSkeletonDelayed() {
    clearTimeout(skelTimer);
    if (prefersReduced()) return;
    skelTimer = setTimeout(() => {
      getSkeletonEl().classList.add('is-visible');
    }, 100);
  }

  function hideSkeleton() {
    clearTimeout(skelTimer);
    const el = document.getElementById('hit-swup-skeleton');
    if (el) el.classList.remove('is-visible');
  }

  // Squash staff live-editor toggle globally
  document.addEventListener('click', (e) => {
    const toggle = e.target.closest('#hit-hud-toggle-btn, .dyn-toggle');
    if (toggle) triggerSquash(toggle);
  });

  window.addEventListener('resize', () => {
    document.querySelectorAll('.dyn-pill-group').forEach(positionPill);
  }, { passive: true });

  window.HITMotion = {
    init() {
      initPillGroups();
      initMagnetic();
      initTilt();
      initProgressButtons();
      initSearchExpand();
    },
    positionPill,
    triggerSquash,
    showSkeletonDelayed,
    hideSkeleton,
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => window.HITMotion.init());
  } else {
    window.HITMotion.init();
  }
})();
