/**
 * HudIsThinking — Obsidian-Style Interactive Knowledge Web (Desktop Homepage)
 * Zero-dependency HTML5 Canvas 2D force-directed graph.
 * Cleanly mounts/destroys across Swup PJAX transitions and disables continuous
 * motion on mobile (<768px) or prefers-reduced-motion.
 */
(function () {
  'use strict';

  const DESKTOP_MQ = '(min-width: 768px)';
  let activeInstance = null;

  function destroy() {
    if (activeInstance) {
      activeInstance.cleanup();
      activeInstance = null;
    }
  }

  function mount() {
    destroy();

    const shell = document.getElementById('home-web-shell');
    const stage = document.getElementById('hit-knowledge-web');
    const canvas = document.getElementById('hit-web-canvas');
    const dataEl = document.getElementById('hit-graph-data');
    if (!shell || !stage || !canvas || !dataEl) return;

    // Desktop-only view switch handling
    const viewBtns = shell.querySelectorAll('.home-view-btn');
    const hostContainer = shell.closest('.container');
    if (hostContainer) hostContainer.classList.add('home-wide-host');

    const isDesktop = () => window.matchMedia(DESKTOP_MQ).matches;
    let mode = isDesktop() ? (localStorage.getItem('hit_home_view') || 'web') : 'list';

    function applyViewMode(nextMode) {
      mode = nextMode;
      if (isDesktop()) localStorage.setItem('hit_home_view', nextMode);
      shell.classList.toggle('is-list-mode', nextMode === 'list');
      viewBtns.forEach((b) => b.classList.toggle('active', b.dataset.view === nextMode));
      if (window.HITMotion) {
        viewBtns.forEach((b) => {
          const g = b.closest('.dyn-pill-group');
          if (g) window.HITMotion.positionPill(g);
        });
      }
    }
    applyViewMode(mode);

    viewBtns.forEach((btn) => {
      btn.addEventListener('click', () => {
        applyViewMode(btn.dataset.view);
        if (window.HITMotion) window.HITMotion.triggerSquash(btn);
        if (btn.dataset.view === 'web') resize();
      });
    });

    // Skip physics engine on mobile
    if (!isDesktop()) return;

    let rawData;
    try {
      rawData = JSON.parse(dataEl.textContent);
    } catch (e) {
      return;
    }

    const prefersReduced =
      window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

    const ctx = canvas.getContext('2d');
    const popover = document.getElementById('hit-node-popover');
    const searchInput = document.getElementById('hit-web-search');
    const searchWrap = shell.querySelector('.dyn-search-expand');
    const filterBtns = shell.querySelectorAll('.home-web-filter-btn');
    const recenterBtn = document.getElementById('hit-web-recenter');

    // Deep-copy nodes & seed wide organic initial layout (avoids central clump)
    const nodes = rawData.nodes.map((n, idx) => {
      const goldenAngle = idx * 2.399963229728653; // Golden angle spiral for even spread
      const baseDist =
        n.kind === 'root' ? 0
        : n.kind === 'hub' ? 235
        : n.kind === 'category' ? 375
        : n.kind === 'tag' ? 495
        : 340 + (idx % 4) * 58;
      return Object.assign({}, n, {
        x: Math.cos(goldenAngle) * baseDist * 1.28,
        y: Math.sin(goldenAngle) * baseDist * 0.88,
        vx: 0,
        vy: 0,
        fx: null,
        fy: null,
        alpha: 1,
        phaseX: Math.random() * Math.PI * 2,
        phaseY: Math.random() * Math.PI * 2,
        driftSpeed: 0.00028 + Math.random() * 0.00032,
      });
    });

    const nodeById = new Map(nodes.map((n) => [n.id, n]));
    const edges = rawData.edges
      .map((e) => ({
        source: nodeById.get(e.source),
        target: nodeById.get(e.target),
        weight: e.weight || 0.6,
      }))
      .filter((e) => e.source && e.target);

    // Adjacency map for instant 1-hop neighbor glow
    const neighbors = new Map(nodes.map((n) => [n.id, new Set()]));
    edges.forEach((e) => {
      neighbors.get(e.source.id).add(e.target.id);
      neighbors.get(e.target.id).add(e.source.id);
    });

    // Camera & interaction state
    let width = 0;
    let height = 0;
    let camX = 0;
    let camY = 0;
    let zoom = 1;
    let hovered = null;
    let selected = null;
    let draggedNode = null;
    let panning = false;
    let panStartX = 0;
    let panStartY = 0;
    let pointerDownPos = { x: 0, y: 0 };
    let activeCluster = 'all';
    let searchQuery = '';
    let rafId = null;
    let disposed = false;

    function resize() {
      const rect = stage.getBoundingClientRect();
      if (rect.width === 0 || rect.height === 0) return;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      width = rect.width;
      height = rect.height;
      canvas.width = Math.round(width * dpr);
      canvas.height = Math.round(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      if (prefersReduced) draw(0);
    }

    function worldToScreen(wx, wy) {
      return {
        x: (wx - camX) * zoom + width / 2,
        y: (wy - camY) * zoom + height / 2,
      };
    }

    function screenToWorld(sx, sy) {
      return {
        x: (sx - width / 2) / zoom + camX,
        y: (sy - height / 2) / zoom + camY,
      };
    }

    function matchesFilter(node) {
      if (activeCluster === 'all') return true;
      if (node.kind === 'root') return true;
      if (activeCluster === 'ecosystem') return node.cluster === 'ecosystem' || node.kind === 'hub';
      return node.cluster === activeCluster;
    }

    function matchesSearch(node) {
      if (!searchQuery) return true;
      const hay = `${node.label} ${node.meta || ''} ${node.summary || ''} ${node.kind}`.toLowerCase();
      return hay.includes(searchQuery);
    }

    function findNodeAt(sx, sy) {
      const w = screenToWorld(sx, sy);
      let best = null;
      let bestDist = Infinity;
      for (const n of nodes) {
        const hitR = (n.radius + 9) / Math.max(0.7, zoom);
        const dx = w.x - n.x;
        const dy = w.y - n.y;
        const d = Math.hypot(dx, dy);
        if (d <= hitR && d < bestDist) {
          best = n;
          bestDist = d;
        }
      }
      return best;
    }

    function stepPhysics(time = 0, gentleFloat = true) {
      const REPULSION = 11500;
      const SPRING_K = 0.0052;
      const CENTER_K = 0.00052;
      const DAMPING = 0.90;

      // 1. Wide pairwise repulsion + horizontal label-clearance cushion
      for (let i = 0; i < nodes.length; i++) {
        const a = nodes[i];
        for (let j = i + 1; j < nodes.length; j++) {
          const b = nodes[j];
          // Treat x as slightly closer so wide horizontal text labels spread cleanly
          let dx = b.x - a.x;
          let dy = b.y - a.y;
          if (dx === 0 && dy === 0) {
            dx = (Math.random() - 0.5) * 4;
            dy = (Math.random() - 0.5) * 4;
          }
          const distSq = dx * dx + dy * dy + 64;
          const dist = Math.sqrt(distSq);

          // Long-range soft repulsion
          if (distSq < 900000) {
            const force = REPULSION / distSq;
            const fx = (dx / dist) * force;
            const fy = (dy / dist) * force;
            a.vx -= fx;
            a.vy -= fy;
            b.vx += fx;
            b.vy += fy;
          }

          // Extra soft cushion so nodes & labels never pile on top of each other
          const minGap =
            (a.kind === 'hub' || a.kind === 'root' || b.kind === 'hub' || b.kind === 'root')
              ? 135
              : (a.kind === 'tag' || b.kind === 'tag')
                ? 96
                : 118;
          if (dist < minGap) {
            const push = (minGap - dist) * 0.032;
            const px = (dx / dist) * push * 1.18;
            const py = (dy / dist) * push;
            a.vx -= px;
            a.vy -= py;
            b.vx += px;
            b.vy += py;
          }
        }
      }

      // 2. Loose, natural spring edges (not stiff!)
      for (const e of edges) {
        const dx = e.target.x - e.source.x;
        const dy = e.target.y - e.source.y;
        const dist = Math.hypot(dx, dy) || 1;
        const targetLen =
          e.source.kind === 'root' || e.target.kind === 'root'
            ? 245
            : e.source.kind === 'hub' || e.target.kind === 'hub'
              ? 215
              : 175;
        const f = (dist - targetLen) * SPRING_K * (0.65 + e.weight * 0.35);
        const fx = (dx / dist) * f;
        const fy = (dy / dist) * f;
        e.source.vx += fx;
        e.source.vy += fy;
        e.target.vx -= fx;
        e.target.vy -= fy;
      }

      // 3. Very subtle centering gravity + organic floating current
      for (const n of nodes) {
        if (n.fx !== null && n.fy !== null) {
          n.x = n.fx;
          n.y = n.fy;
          n.vx = 0;
          n.vy = 0;
          continue;
        }
        const pull = n.kind === 'root' ? 0.0085 : CENTER_K;
        n.vx += -n.x * pull;
        n.vy += -n.y * pull;

        // Subtle organic weightless drift so the web breathes instead of locking solid
        if (gentleFloat && !prefersReduced && time > 0) {
          n.vx += Math.cos(time * n.driftSpeed + n.phaseX) * 0.018;
          n.vy += Math.sin(time * n.driftSpeed * 0.85 + n.phaseY) * 0.018;
        }

        n.vx *= DAMPING;
        n.vy *= DAMPING;
        n.x += Math.max(-5.5, Math.min(5.5, n.vx));
        n.y += Math.max(-5.5, Math.min(5.5, n.vy));
      }
    }

    function autoFitCamera() {
      if (!width || !height || !nodes.length) return;
      let minX = Infinity, maxX = -Infinity, minY = Infinity, maxY = -Infinity;
      for (const n of nodes) {
        if (n.x < minX) minX = n.x;
        if (n.x > maxX) maxX = n.x;
        if (n.y < minY) minY = n.y;
        if (n.y > maxY) maxY = n.y;
      }
      const spanX = Math.max(1, (maxX - minX) + 210);
      const spanY = Math.max(1, (maxY - minY) + 160);
      camX = (minX + maxX) / 2;
      camY = (minY + maxY) / 2;
      zoom = Math.max(0.58, Math.min(1.08, Math.min(width / spanX, height / spanY)));
    }

    function draw(time) {
      if (!width || !height) return;
      ctx.clearRect(0, 0, width, height);

      const focusNode = hovered || selected;
      const focusNeighbors = focusNode ? neighbors.get(focusNode.id) : null;
      const directSearchIds = searchQuery
        ? new Set(nodes.filter(matchesSearch).map((n) => n.id))
        : null;

      // Determine visibility alpha per node
      for (const n of nodes) {
        let target = 1.0;
        if (!matchesFilter(n)) {
          target = 0.08;
        } else if (directSearchIds) {
          const isMatch = directSearchIds.has(n.id);
          let adjMatch = false;
          if (!isMatch) {
            for (const nb of neighbors.get(n.id)) {
              if (directSearchIds.has(nb)) { adjMatch = true; break; }
            }
          }
          target = isMatch ? 1.0 : adjMatch ? 0.36 : 0.08;
        } else if (focusNode) {
          target = (n === focusNode || focusNeighbors.has(n.id)) ? 1.0 : 0.16;
        }
        n.alpha += (target - n.alpha) * 0.18;
      }

      // 1. Draw edges
      for (const e of edges) {
        const s = worldToScreen(e.source.x, e.source.y);
        const t = worldToScreen(e.target.x, e.target.y);
        const isLit =
          focusNode && (e.source === focusNode || e.target === focusNode);
        const baseAlpha = Math.min(e.source.alpha, e.target.alpha);
        ctx.beginPath();
        ctx.moveTo(s.x, s.y);
        ctx.lineTo(t.x, t.y);
        ctx.strokeStyle = isLit
          ? `rgba(255, 255, 255, ${0.72 * Math.max(0.4, baseAlpha)})`
          : `rgba(180, 180, 180, ${0.19 * baseAlpha})`;
        ctx.lineWidth = isLit ? 1.45 : 0.85;
        ctx.stroke();
      }

      // 2. Draw nodes & crisp labels
      for (const n of nodes) {
        const p = worldToScreen(n.x, n.y);
        const breathe = prefersReduced ? 0 : Math.sin(time * 0.0014 + n.radius) * 0.65;
        const r = (n.radius + breathe) * Math.max(0.75, Math.min(1.3, zoom));
        const isFocus = n === focusNode;
        const isMatched = directSearchIds && directSearchIds.has(n.id);

        // Soft halo on root, hubs, hovered, or matched search nodes
        if (n.kind === 'root' || n.kind === 'hub' || isFocus || isMatched) {
          const glowR = r * (isFocus ? 3.2 : 2.3);
          const grad = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, glowR);
          grad.addColorStop(0, `rgba(255,255,255,${(isFocus ? 0.48 : 0.22) * n.alpha})`);
          grad.addColorStop(1, 'rgba(255,255,255,0)');
          ctx.beginPath();
          ctx.arc(p.x, p.y, glowR, 0, Math.PI * 2);
          ctx.fillStyle = grad;
          ctx.fill();
        }

        // Node body
        ctx.beginPath();
        ctx.arc(p.x, p.y, r, 0, Math.PI * 2);
        if (n.kind === 'root' || isFocus) {
          ctx.fillStyle = `rgba(255,255,255,${n.alpha})`;
        } else if (n.kind === 'hub') {
          ctx.fillStyle = `rgba(225,225,225,${n.alpha})`;
        } else if (n.kind === 'argument' || n.kind === 'project') {
          ctx.fillStyle = `rgba(18,18,18,${n.alpha})`;
          ctx.fill();
          ctx.strokeStyle = `rgba(255,255,255,${(isMatched ? 1 : 0.85) * n.alpha})`;
          ctx.lineWidth = isMatched ? 2 : 1.3;
          ctx.stroke();
        } else {
          ctx.fillStyle = `rgba(120,120,120,${n.alpha})`;
        }
        ctx.fill();

        // Outer ring on root node (event horizon echo)
        if (n.kind === 'root') {
          ctx.beginPath();
          ctx.arc(p.x, p.y, r + 6, 0, Math.PI * 2);
          ctx.strokeStyle = `rgba(255,255,255,${0.32 * n.alpha})`;
          ctx.lineWidth = 1;
          ctx.stroke();
        }

        // Label with subtle dark pill backing so edges stay readable underneath
        const showLabel =
          n.kind === 'root' ||
          n.kind === 'hub' ||
          isFocus ||
          isMatched ||
          n.alpha > 0.65 ||
          zoom > 1.05;
        if (showLabel) {
          const shortLabel =
            n.label.length > 24 && !isFocus ? n.label.slice(0, 22) + '…' : n.label;
          ctx.font =
            n.kind === 'root'
              ? '700 13.5px monospace'
              : n.kind === 'hub'
                ? '700 11.5px monospace'
                : '10.5px monospace';
          ctx.textAlign = 'center';
          ctx.textBaseline = 'top';
          const textW = ctx.measureText(shortLabel).width;
          const labelY = p.y + r + 8;
          ctx.fillStyle = `rgba(0,0,0,${0.74 * n.alpha})`;
          ctx.fillRect(p.x - textW / 2 - 4, labelY - 2, textW + 8, 15);
          ctx.fillStyle = `rgba(${isFocus || n.kind === 'root' ? '255,255,255' : '212,212,212'},${Math.min(1, n.alpha * 1.1)})`;
          ctx.fillText(shortLabel, p.x, labelY);
        }
      }
    }

    function openPopover(node) {
      if (!popover) return;
      selected = node;
      const p = worldToScreen(node.x, node.y);

      const popW = Math.min(330, width - 28);
      const popH = 260;
      let left = p.x + 18;
      let top = p.y - 24;
      let originX = '0%';
      let originY = '12%';

      if (left + popW > width - 14) {
        left = Math.max(14, p.x - popW - 18);
        originX = '100%';
      }
      if (top + popH > height - 14) {
        top = Math.max(54, height - popH - 18);
        originY = '85%';
      }
      if (top < 54) top = 54;

      popover.style.left = `${Math.round(left)}px`;
      popover.style.top = `${Math.round(top)}px`;
      popover.style.transformOrigin = `${originX} ${originY}`;

      popover.querySelector('.hit-pop-kind').textContent = `[${node.kind}]`;
      popover.querySelector('.hit-pop-title').textContent = node.label;
      popover.querySelector('.hit-pop-meta').textContent = node.meta || '';
      popover.querySelector('.hit-pop-summary').textContent = node.summary || '';

      const openLink = popover.querySelector('.hit-pop-open');
      openLink.href = node.url;
      openLink.textContent = node.kind === 'root' ? 'Explore Philosophy →' : 'Open →';
      if (node.kind === 'root') openLink.href = '/philosophy/';

      const extLink = popover.querySelector('.hit-pop-ext');
      if (extLink) {
        if (node.external_url) {
          extLink.style.display = 'inline-block';
          extLink.href = node.external_url;
        } else {
          extLink.style.display = 'none';
        }
      }

      const editLink = popover.querySelector('.hit-pop-edit');
      if (editLink) {
        if (node.edit_url) {
          editLink.style.display = 'inline-block';
          editLink.setAttribute('data-admin-edit', node.edit_url);
          editLink.setAttribute('data-admin-title', `Edit: ${node.label}`);
        } else {
          editLink.style.display = 'none';
        }
      }

      const nbWrap = popover.querySelector('.hit-pop-neighbors');
      nbWrap.innerHTML = '';
      Array.from(neighbors.get(node.id))
        .slice(0, 6)
        .forEach((nbId) => {
          const nb = nodeById.get(nbId);
          if (!nb) return;
          const chip = document.createElement('button');
          chip.type = 'button';
          chip.className = 'hit-pop-chip';
          chip.textContent = nb.label.length > 18 ? nb.label.slice(0, 16) + '…' : nb.label;
          chip.addEventListener('click', () => openPopover(nb));
          nbWrap.appendChild(chip);
        });

      popover.classList.add('is-open');
      popover.inert = false;
      popover.setAttribute('aria-hidden', 'false');
    }

    function closePopover() {
      selected = null;
      if (popover) {
        popover.classList.remove('is-open');
        popover.inert = true;
        popover.setAttribute('aria-hidden', 'true');
      }
    }

    // Warm up layout deterministically so nodes are cleanly spaced on frame 1
    resize();
    for (let i = 0; i < 180; i++) stepPhysics(0, false);
    autoFitCamera();
    draw(0);

    function loop(time) {
      if (disposed) return;
      if (mode === 'web') {
        stepPhysics(time, true);
        draw(time);
      }
      rafId = requestAnimationFrame(loop);
    }

    if (!prefersReduced) {
      rafId = requestAnimationFrame(loop);
    }

    // Pointer Events
    function onPointerDown(e) {
      const rect = canvas.getBoundingClientRect();
      const sx = e.clientX - rect.left;
      const sy = e.clientY - rect.top;
      pointerDownPos = { x: sx, y: sy };
      const hit = findNodeAt(sx, sy);
      if (hit) {
        draggedNode = hit;
        const w = screenToWorld(sx, sy);
        hit.fx = w.x;
        hit.fy = w.y;
        canvas.classList.add('is-dragging');
      } else {
        panning = true;
        panStartX = sx;
        panStartY = sy;
        canvas.classList.add('is-dragging');
      }
    }

    function onPointerMove(e) {
      const rect = canvas.getBoundingClientRect();
      const sx = e.clientX - rect.left;
      const sy = e.clientY - rect.top;

      if (draggedNode) {
        const w = screenToWorld(sx, sy);
        draggedNode.fx = w.x;
        draggedNode.fy = w.y;
        if (prefersReduced) draw(0);
        return;
      }
      if (panning) {
        camX -= (sx - panStartX) / zoom;
        camY -= (sy - panStartY) / zoom;
        panStartX = sx;
        panStartY = sy;
        if (prefersReduced) draw(0);
        return;
      }
      const hit = findNodeAt(sx, sy);
      hovered = hit;
      canvas.classList.toggle('is-hovering', Boolean(hit));
      if (prefersReduced) draw(0);
    }

    function onPointerUp(e) {
      const rect = canvas.getBoundingClientRect();
      const sx = e.clientX - rect.left;
      const sy = e.clientY - rect.top;
      const moved = Math.hypot(sx - pointerDownPos.x, sy - pointerDownPos.y);

      if (draggedNode) {
        const wasNode = draggedNode;
        wasNode.fx = null;
        wasNode.fy = null;
        draggedNode = null;
        if (moved < 6) openPopover(wasNode);
      } else if (panning) {
        panning = false;
        if (moved < 6) closePopover();
      }
      canvas.classList.remove('is-dragging');
    }

    function onWheel(e) {
      e.preventDefault();
      const factor = e.deltaY < 0 ? 1.1 : 0.91;
      zoom = Math.max(0.55, Math.min(2.2, zoom * factor));
      if (prefersReduced) draw(0);
    }

    function onKeyDown(e) {
      if (e.key === 'Escape') {
        closePopover();
      } else if (e.key === '/' && document.activeElement !== searchInput && e.target.tagName !== 'INPUT' && e.target.tagName !== 'TEXTAREA') {
        e.preventDefault();
        if (searchWrap) searchWrap.classList.add('is-open');
        if (searchInput) searchInput.focus();
      } else if ((e.key === 'r' || e.key === 'R') && document.activeElement !== searchInput && e.target.tagName !== 'INPUT' && e.target.tagName !== 'TEXTAREA') {
        autoFitCamera();
        closePopover();
        if (prefersReduced) draw(0);
      }
    }

    canvas.addEventListener('pointerdown', onPointerDown);
    window.addEventListener('pointermove', onPointerMove);
    window.addEventListener('pointerup', onPointerUp);
    canvas.addEventListener('wheel', onWheel, { passive: false });
    window.addEventListener('keydown', onKeyDown);
    window.addEventListener('resize', resize);

    const closeBtn = popover && popover.querySelector('.hit-pop-close');
    if (closeBtn) closeBtn.addEventListener('click', closePopover);

    if (recenterBtn) {
      recenterBtn.addEventListener('click', () => {
        autoFitCamera();
        if (window.HITMotion) window.HITMotion.triggerSquash(recenterBtn);
        if (prefersReduced) draw(0);
      });
    }

    filterBtns.forEach((btn) => {
      btn.addEventListener('click', () => {
        activeCluster = btn.dataset.cluster;
        filterBtns.forEach((b) => b.classList.toggle('active', b === btn));
        closePopover();
        if (window.HITMotion) {
          window.HITMotion.triggerSquash(btn);
          const g = btn.closest('.dyn-pill-group');
          if (g) window.HITMotion.positionPill(g);
        }
        if (prefersReduced) draw(0);
      });
    });

    if (searchInput) {
      searchInput.addEventListener('input', () => {
        searchQuery = searchInput.value.trim().toLowerCase();
        if (prefersReduced) draw(0);
      });
      searchInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && searchQuery) {
          const match = nodes.find(matchesSearch);
          if (match) openPopover(match);
        }
      });
    }

    activeInstance = {
      cleanup() {
        disposed = true;
        if (rafId) cancelAnimationFrame(rafId);
        canvas.removeEventListener('pointerdown', onPointerDown);
        window.removeEventListener('pointermove', onPointerMove);
        window.removeEventListener('pointerup', onPointerUp);
        canvas.removeEventListener('wheel', onWheel);
        window.removeEventListener('keydown', onKeyDown);
        window.removeEventListener('resize', resize);
        if (hostContainer) hostContainer.classList.remove('home-wide-host');
      },
    };
  }

  window.HITKnowledgeWeb = { mount, destroy };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', mount);
  } else {
    mount();
  }
})();
