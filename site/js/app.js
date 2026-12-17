/* ============================================================================
   AUCTEN SITE ENGINE: Theme, Interactive Hero Terminal, Ghostty Docs Router,
   Scroll-Spy TOC, Code Copy, and Ctrl+K Instant Search. Zero dependencies.
   ============================================================================ */
(() => {
  const root = document.documentElement;
  const pageType = document.body.dataset.page || "home";

  /* 1. THEME TOGGLE (auto-detect browser prefers-color-scheme, persist manual override) */
  const themeBtn = document.getElementById("themeToggle");
  const lightMedia = window.matchMedia ? window.matchMedia("(prefers-color-scheme: light)") : null;

  function readSavedTheme() {
    try {
      const v = localStorage.getItem("aucten_theme");
      return v === "light" || v === "dark" ? v : null;
    } catch {
      return null;
    }
  }

  function applyTheme(theme, persist) {
    root.dataset.theme = theme;
    if (themeBtn) themeBtn.textContent = theme === "dark" ? "DARK" : "LIGHT";
    if (persist) {
      try { localStorage.setItem("aucten_theme", theme); } catch {}
    }
  }

  const initialTheme = readSavedTheme() || (lightMedia && lightMedia.matches ? "light" : "dark");
  applyTheme(initialTheme, false);

  if (lightMedia && typeof lightMedia.addEventListener === "function") {
    lightMedia.addEventListener("change", e => {
      if (!readSavedTheme()) {
        applyTheme(e.matches ? "light" : "dark", false);
      }
    });
  }

  if (themeBtn) {
    themeBtn.addEventListener("click", () => {
      applyTheme(root.dataset.theme === "dark" ? "light" : "dark", true);
    });
  }

  /* 2. CLIPBOARD HELPER (double-click safe + fallback on rejection) */
  function copyText(text, btn) {
    if (!btn.dataset.origLabel) btn.dataset.origLabel = btn.textContent;
    const done = () => {
      if (btn._copyTimer) clearTimeout(btn._copyTimer);
      btn.textContent = "COPIED";
      btn._copyTimer = setTimeout(() => {
        btn.textContent = btn.dataset.origLabel;
        btn._copyTimer = null;
      }, 1400);
    };
    const fallback = () => {
      const ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed";
      ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      try {
        if (document.execCommand("copy")) done();
      } catch {}
      ta.remove();
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(fallback);
    } else {
      fallback();
    }
  }

  /* 3. HOME PAGE INTERACTIVE SHOWCASE */
  if (pageType === "home" && window.AUCTEN_HERO_DEMOS) {
    const termEl = document.getElementById("heroTerminal");
    const metaEl = document.getElementById("heroTermMeta");
    const copyBtn = document.getElementById("copyHeroCmd");
    const tabs = Array.from(document.querySelectorAll(".term-tab"));
    let activeDemo = "chat";

    function renderDemo(key) {
      const d = window.AUCTEN_HERO_DEMOS[key];
      if (!d || !termEl) return;
      activeDemo = key;
      termEl.innerHTML = d.html;
      if (metaEl) metaEl.textContent = d.meta;
      if (copyBtn) {
        const lbl = d.copyLabel || "COPY CMD";
        copyBtn.dataset.origLabel = lbl;
        if (!copyBtn._copyTimer) copyBtn.textContent = lbl;
      }
      tabs.forEach(t => {
        const active = t.dataset.demo === key;
        t.classList.toggle("active", active);
        t.setAttribute("aria-selected", String(active));
      });
    }

    tabs.forEach(t => t.addEventListener("click", () => renderDemo(t.dataset.demo)));
    if (copyBtn) {
      copyBtn.addEventListener("click", () => {
        const d = window.AUCTEN_HERO_DEMOS[activeDemo];
        if (d) copyText(d.cmd, copyBtn);
      });
    }
    renderDemo("chat");
  }

  /* 4. GHOSTTY-STYLE DOCUMENTATION ENGINE (docs.html) */
  const flatItems = [];
  if (window.AUCTEN_DOCS_NAV) {
    window.AUCTEN_DOCS_NAV.forEach(sec => {
      sec.items.forEach(item => flatItems.push({ ...item, group: sec.group }));
    });
  }

  let sidebarRef = null;
  let menuBtnRef = null;
  function closeSidebar() {
    if (!sidebarRef) return;
    sidebarRef.classList.remove("open");
    if (menuBtnRef) menuBtnRef.setAttribute("aria-expanded", "false");
  }

  if (pageType === "docs" && window.AUCTEN_DOCS_NAV && window.AUCTEN_DOCS_PAGES) {
    const sidebar = document.getElementById("docsSidebar");
    const content = document.getElementById("docContent");
    const tocList = document.getElementById("docToc");
    const menuBtn = document.getElementById("menuToggle");
    const topNavLinks = Array.from(document.querySelectorAll(".topbar-nav .nav-link"));
    sidebarRef = sidebar;
    menuBtnRef = menuBtn;

    sidebar.innerHTML = window.AUCTEN_DOCS_NAV.map(sec => `
      <div class="side-group">
        <div class="side-group-title">${sec.group}</div>
        <ul class="side-list">
          ${sec.items.map(it => `<li class="side-item"><a href="#${it.id}" data-doc="${it.id}">${it.title}</a></li>`).join("")}
        </ul>
      </div>
    `).join("");

    if (menuBtn) {
      menuBtn.setAttribute("aria-expanded", "false");
      menuBtn.addEventListener("click", e => {
        e.stopPropagation();
        const isOpen = sidebar.classList.toggle("open");
        menuBtn.setAttribute("aria-expanded", String(isOpen));
      });
    }

    sidebar.addEventListener("click", e => {
      if (e.target.closest("a[data-doc]")) closeSidebar();
    });
    document.addEventListener("click", e => {
      if (sidebar.classList.contains("open") && !sidebar.contains(e.target) && e.target !== menuBtn) {
        closeSidebar();
      }
    });

    let spyObserver = null;
    let activeHeadings = [];

    function slugify(str) {
      return str.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/(^-|-$)/g, "");
    }

    function setActiveToc(hid) {
      tocList.querySelectorAll("a").forEach(a => {
        a.classList.toggle("active", a.dataset.toc === hid);
      });
    }

    function syncTopNav(pageId) {
      let target = "start-with-ai";
      if (pageId === "execution-modes") target = "execution-modes";
      else if (pageId.startsWith("storage-")) target = "storage-overview";
      else if (pageId === "cli-reference") target = "cli-reference";
      else if (pageId === "brand") target = "brand";
      topNavLinks.forEach(a => {
        const href = a.getAttribute("href") || "";
        a.classList.toggle("active", href.endsWith("#" + target));
      });
    }

    function renderDoc(id) {
      const pageId = window.AUCTEN_DOCS_PAGES[id] ? id : "start-with-ai";
      const page = window.AUCTEN_DOCS_PAGES[pageId];
      document.title = `${page.title}: AUCTEN Docs`;
      syncTopNav(pageId);

      const idx = flatItems.findIndex(x => x.id === pageId);
      const prev = idx > 0 ? flatItems[idx - 1] : null;
      const next = idx >= 0 && idx < flatItems.length - 1 ? flatItems[idx + 1] : null;

      content.innerHTML = `
        <div class="doc-breadcrumb">${page.group} // ${pageId.toUpperCase()}</div>
        <h1>${page.title}</h1>
        <p class="doc-lead">${page.lead}</p>
        ${page.html}
        <nav class="pager" aria-label="Page navigation">
          ${prev
            ? `<a class="pager-card prev" href="#${prev.id}"><span class="pager-dir">&larr; PREVIOUS</span><span class="pager-title">${prev.title}</span></a>`
            : `<div></div>`}
          ${next
            ? `<a class="pager-card next" href="#${next.id}"><span class="pager-dir">NEXT &rarr;</span><span class="pager-title">${next.title}</span></a>`
            : `<div></div>`}
        </nav>
      `;

      sidebar.querySelectorAll("a[data-doc]").forEach(a => {
        a.classList.toggle("active", a.dataset.doc === pageId);
      });
      closeSidebar();

      content.querySelectorAll("button[data-copy]").forEach(btn => {
        btn.addEventListener("click", () => {
          const code = btn.closest(".code-block")?.querySelector("pre")?.innerText || "";
          copyText(code.trim(), btn);
        });
      });

      const headings = Array.from(content.querySelectorAll("h2, h3"));
      activeHeadings = headings;
      const usedIds = new Set();
      headings.forEach(h => {
        let hid = slugify(h.textContent);
        if (usedIds.has(hid)) hid += "-" + usedIds.size;
        usedIds.add(hid);
        h.id = "sec-" + hid;
      });
      tocList.innerHTML = headings.map(h => `
        <li><a href="#${h.id}" class="${h.tagName === "H3" ? "sub" : ""}" data-toc="${h.id}">${h.textContent}</a></li>
      `).join("");

      tocList.querySelectorAll("a[data-toc]").forEach(a => {
        a.addEventListener("click", e => {
          e.preventDefault();
          const el = document.getElementById(a.dataset.toc);
          if (el) {
            el.scrollIntoView({ behavior: "smooth" });
            setActiveToc(a.dataset.toc);
          }
        });
      });

      if (spyObserver) spyObserver.disconnect();
      if (headings.length > 0 && "IntersectionObserver" in window) {
        spyObserver = new IntersectionObserver(entries => {
          entries.forEach(e => {
            if (e.isIntersecting) setActiveToc(e.target.id);
          });
        }, { rootMargin: "-15% 0px -70% 0px" });
        headings.forEach(h => spyObserver.observe(h));
        setActiveToc(headings[0].id);
      }

      window.scrollTo({ top: 0, behavior: "instant" });
      const pb = document.getElementById("scrollProgress");
      if (pb) pb.style.width = "0%";
    }

    window.addEventListener("scroll", () => {
      if (!activeHeadings.length) return;
      if (window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4) {
        setActiveToc(activeHeadings[activeHeadings.length - 1].id);
      }
    }, { passive: true });

    function handleHash() {
      const raw = (location.hash || "#start-with-ai").slice(1);
      if (raw.startsWith("sec-")) {
        const el = document.getElementById(raw);
        if (el) {
          el.scrollIntoView({ behavior: "smooth" });
          setActiveToc(raw);
          return;
        }
        renderDoc("start-with-ai");
        return;
      }
      renderDoc(raw);
    }

    window.addEventListener("hashchange", handleHash);
    handleHash();
  }

  /* 5. GLOBAL SEARCH MODAL (Ctrl+K / /) */
  const modal = document.getElementById("searchModal");
  const openSearchBtn = document.getElementById("openSearch");
  const searchInput = document.getElementById("searchInput");
  const searchResults = document.getElementById("searchResults");

  const searchIndex = flatItems.map(item => {
    const p = window.AUCTEN_DOCS_PAGES[item.id];
    const tmp = document.createElement("div");
    tmp.innerHTML = p ? p.html : "";
    const text = (tmp.textContent || "").replace(/\s+/g, " ").trim();
    return {
      id: item.id,
      group: item.group,
      title: item.title,
      lead: p ? p.lead : "",
      body: text,
      haystack: `${item.group} ${item.title} ${p ? p.lead : ""} ${text}`.toLowerCase()
    };
  });

  let selectedIdx = 0;
  let currentMatches = [];

  function renderSearch(query) {
    const q = query.trim().toLowerCase();
    currentMatches = q
      ? searchIndex.filter(x => x.haystack.includes(q)).slice(0, 10)
      : searchIndex.slice(0, 8);
    selectedIdx = 0;

    searchResults.textContent = "";
    if (currentMatches.length === 0) {
      const li = document.createElement("li");
      li.style.cssText = "padding:16px;font-family:var(--font-mono);font-size:0.8rem;color:var(--ink-dim)";
      li.textContent = `NO MATCHES FOR "${query}"`;
      searchResults.appendChild(li);
      return;
    }

    searchResults.innerHTML = currentMatches.map((m, i) => `
      <li>
        <a href="docs.html#${m.id}" class="${i === 0 ? "selected" : ""}" data-idx="${i}">
          <div class="sr-group">${m.group}</div>
          <div class="sr-title">${m.title}</div>
          <div class="sr-snippet">${m.lead}</div>
        </a>
      </li>
    `).join("");

    searchResults.querySelectorAll("a").forEach(a => {
      a.addEventListener("click", () => closeSearch());
    });
  }

  function openSearch() {
    if (!modal) return;
    modal.classList.add("open");
    searchInput.value = "";
    renderSearch("");
    setTimeout(() => searchInput.focus(), 20);
  }

  function closeSearch() {
    if (!modal) return;
    modal.classList.remove("open");
  }

  if (openSearchBtn) openSearchBtn.addEventListener("click", openSearch);
  if (modal) {
    modal.addEventListener("click", e => {
      if (e.target === modal) closeSearch();
    });
  }
  if (searchInput) {
    searchInput.addEventListener("input", () => renderSearch(searchInput.value));
    searchInput.addEventListener("keydown", e => {
      if (e.key === "ArrowDown" && currentMatches.length) {
        e.preventDefault();
        selectedIdx = (selectedIdx + 1) % currentMatches.length;
        updateSelected();
      } else if (e.key === "ArrowUp" && currentMatches.length) {
        e.preventDefault();
        selectedIdx = (selectedIdx - 1 + currentMatches.length) % currentMatches.length;
        updateSelected();
      } else if (e.key === "Enter" && currentMatches[selectedIdx]) {
        e.preventDefault();
        const target = currentMatches[selectedIdx];
        closeSearch();
        if (pageType === "docs") {
          location.hash = "#" + target.id;
        } else {
          location.href = "docs.html#" + target.id;
        }
      }
    });
  }

  function updateSelected() {
    searchResults.querySelectorAll("a").forEach((a, i) => {
      a.classList.toggle("selected", i === selectedIdx);
      if (i === selectedIdx) a.scrollIntoView({ block: "nearest" });
    });
  }

  window.addEventListener("keydown", e => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      if (modal && modal.classList.contains("open")) closeSearch();
      else openSearch();
    } else if (e.key === "Escape") {
      if (modal && modal.classList.contains("open")) closeSearch();
      else closeSidebar();
    } else if (e.key === "/" && modal && !modal.classList.contains("open") &&
               !["INPUT", "TEXTAREA"].includes(document.activeElement?.tagName)) {
      e.preventDefault();
      openSearch();
    }
  });

  /* 6. PROGRESSIVE SCROLL REVEAL & SUBTLE READING PROGRESS BAR (fail-open) */
  const progressBar = document.getElementById("scrollProgress");
  if (progressBar) {
    const updateProgress = () => {
      const max = document.documentElement.scrollHeight - window.innerHeight;
      const pct = max > 0 ? Math.min(100, Math.max(0, (window.scrollY / max) * 100)) : 0;
      progressBar.style.width = pct.toFixed(1) + "%";
    };
    window.addEventListener("scroll", updateProgress, { passive: true });
    window.addEventListener("resize", updateProgress, { passive: true });
    updateProgress();
  }

  const reducedMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const revealNodes = Array.from(document.querySelectorAll("[data-reveal]"));
  if (!reducedMotion && "IntersectionObserver" in window && revealNodes.length) {
    document.documentElement.classList.add("reveal-ready");
    const observer = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-visible");
        observer.unobserve(entry.target);
      });
    }, { threshold: 0.08, rootMargin: "0px 0px -36px 0px" });

    revealNodes.forEach(node => {
      const rect = node.getBoundingClientRect();
      if (rect.top < window.innerHeight * 0.92) {
        node.classList.add("is-visible");
      } else {
        observer.observe(node);
      }
    });
  } else {
    revealNodes.forEach(node => node.classList.add("is-visible"));
  }
})();
