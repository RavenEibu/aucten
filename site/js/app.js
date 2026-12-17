/* ============================================================================
   WAYSLATE SITE ENGINE: Theme, Interactive Hero Terminal, Ghostty Docs Router,
   Scroll-Spy TOC, Code Copy, and Ctrl+K Instant Search. Zero dependencies.
   ============================================================================ */
(() => {
  const root = document.documentElement;
  const pageType = document.body.dataset.page || "home";
  const reducedMotion = Boolean(
    window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches
  );
  const scrollBehavior = reducedMotion ? "auto" : "smooth";

  /* 1. THEME TOGGLE (auto-detect browser prefers-color-scheme, persist manual override) */
  const themeBtn = document.getElementById("themeToggle");
  const lightMedia = window.matchMedia ? window.matchMedia("(prefers-color-scheme: light)") : null;

  function readSavedTheme() {
    try {
      const v = localStorage.getItem("wayslate_theme");
      return v === "light" || v === "dark" ? v : null;
    } catch {
      return null;
    }
  }

  function applyTheme(theme, persist) {
    root.dataset.theme = theme;
    if (themeBtn) {
      const next = theme === "dark" ? "light" : "dark";
      themeBtn.textContent = theme.toUpperCase();
      themeBtn.setAttribute("aria-label", `${theme} theme. Switch to ${next} theme`);
    }
    if (persist) {
      try { localStorage.setItem("wayslate_theme", theme); } catch {}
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
    const done = (label = "COPIED") => {
      if (btn._copyTimer) clearTimeout(btn._copyTimer);
      btn.textContent = label;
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
      let copied = false;
      try { copied = document.execCommand("copy"); } catch {}
      done(copied ? "COPIED" : "COPY FAILED");
      ta.remove();
      btn.focus({ preventScroll: true });
    };
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(fallback);
    } else {
      fallback();
    }
  }

  // Copy source text so visual line wrapping never changes a URL or command.
  document.addEventListener("click", e => {
    const btn = e.target.closest("button[data-copy]");
    const code = btn?.closest(".code-block")?.querySelector("pre");
    if (code) copyText(code.textContent.trim(), btn);
  });

  function bindTabs(tabs, select) {
    tabs.forEach((tab, idx) => {
      tab.addEventListener("click", () => select(tab));
      tab.addEventListener("keydown", e => {
        const indices = {
          ArrowRight: (idx + 1) % tabs.length,
          ArrowLeft: (idx + tabs.length - 1) % tabs.length,
          Home: 0,
          End: tabs.length - 1
        };
        if (!Object.hasOwn(indices, e.key)) return;
        e.preventDefault();
        const next = tabs[indices[e.key]];
        select(next);
        next.focus();
      });
    });
  }

  /* 3. HOME PAGE INTERACTIVE SHOWCASE + MARQUEE PAUSE TOGGLE */
  if (pageType === "home" && window.WAYSLATE_HERO_DEMOS) {
    const termEl = document.getElementById("heroTerminal");
    const metaEl = document.getElementById("heroTermMeta");
    const copyBtn = document.getElementById("copyHeroCmd");
    const tabs = Array.from(document.querySelectorAll(".term-tab"));
    let activeDemo = "chat";

    function renderDemo(key) {
      const d = Object.hasOwn(window.WAYSLATE_HERO_DEMOS, key) ? window.WAYSLATE_HERO_DEMOS[key] : null;
      if (!d || !termEl) return;
      activeDemo = key;
      termEl.innerHTML = d.html;
      if (metaEl) metaEl.textContent = d.meta;
      if (copyBtn) {
        const lbl = d.copyLabel || "COPY CMD";
        copyBtn.dataset.origLabel = lbl;
        clearTimeout(copyBtn._copyTimer);
        copyBtn.textContent = lbl;
      }
      tabs.forEach(t => {
        const active = t.dataset.demo === key;
        t.classList.toggle("active", active);
        t.setAttribute("aria-selected", String(active));
        t.setAttribute("tabindex", active ? "0" : "-1");
        if (active) termEl.setAttribute("aria-labelledby", t.id);
      });
    }

    bindTabs(tabs, tab => renderDemo(tab.dataset.demo));

    if (copyBtn) {
      copyBtn.addEventListener("click", () => {
        const d = window.WAYSLATE_HERO_DEMOS[activeDemo];
        if (d) copyText(d.cmd, copyBtn);
      });
    }
    renderDemo("chat");

    const installers = document.querySelectorAll("[data-install]");
    const installCommand = document.getElementById("installCommand");
    installers.forEach(button => {
      button.addEventListener("click", () => {
        installers.forEach(item => item.setAttribute("aria-pressed", String(item === button)));
        installCommand.textContent = button.dataset.install;
        const copy = button.closest(".code-block").querySelector("[data-copy]");
        if (copy._copyTimer) {
          clearTimeout(copy._copyTimer);
          copy.textContent = copy.dataset.origLabel;
        }
      });
    });

    const marqueeToggle = document.getElementById("marqueeToggle");
    const marqueeStack = document.getElementById("marqueeStack");
    if (marqueeToggle && marqueeStack) {
      marqueeToggle.addEventListener("click", () => {
        const paused = marqueeStack.classList.toggle("is-paused");
        marqueeToggle.setAttribute("aria-pressed", String(paused));
        marqueeToggle.textContent = paused ? "Resume motion" : "Pause motion";
      });
    }

    const demoVideo = document.getElementById("demoVideo");
    const demoToggle = document.getElementById("demoVideoToggle");
    const demoRestart = document.getElementById("demoVideoRestart");
    const demoTitle = document.getElementById("demoVideoTitle");
    const demoSummary = document.getElementById("demoVideoSummary");
    const demoCmd = document.getElementById("demoVideoCmd");
    const demoTabs = Array.from(document.querySelectorAll(".demo-tab"));
    if (demoVideo && demoToggle) {
      let userPaused = reducedMotion;
      const syncVideoBtn = () => {
        const paused = demoVideo.paused;
        demoToggle.textContent = paused ? "Play" : "Pause";
      };
      bindTabs(demoTabs, tab => {
        if (tab.getAttribute("aria-selected") === "true") return;
        document.getElementById("demoPanel").setAttribute("aria-labelledby", tab.id);
        demoTabs.forEach(t => {
          const active = t === tab;
          t.classList.toggle("is-active", active);
          t.tabIndex = active ? 0 : -1;
          t.setAttribute("aria-selected", String(active));
        });
        const nextSrc = tab.getAttribute("data-src");
        const nextPoster = tab.getAttribute("data-poster");
        const nextTitle = tab.getAttribute("data-title");
        const nextSummary = tab.getAttribute("data-summary");
        const nextCmd = tab.getAttribute("data-cmd");
        const nextAria = tab.getAttribute("data-aria");
        if (nextPoster) demoVideo.setAttribute("poster", nextPoster);
        if (nextAria) demoVideo.setAttribute("aria-label", nextAria);
        if (demoTitle && nextTitle) demoTitle.textContent = nextTitle;
        if (demoSummary && nextSummary) demoSummary.textContent = nextSummary;
        if (demoCmd && nextCmd) demoCmd.textContent = nextCmd;
        if (nextSrc && demoVideo.getAttribute("src") !== nextSrc) {
          demoVideo.setAttribute("src", nextSrc);
          demoVideo.load();
        }
        if (!userPaused && !reducedMotion) demoVideo.play().catch(() => {});
        syncVideoBtn();
      });

      if (demoRestart) {
        demoRestart.addEventListener("click", () => {
          demoVideo.currentTime = 0;
          userPaused = false;
          demoVideo.play().catch(() => {});
          syncVideoBtn();
        });
      }

      demoToggle.addEventListener("click", () => {
        if (demoVideo.paused) {
          userPaused = false;
          demoVideo.play().catch(() => {});
        } else {
          userPaused = true;
          demoVideo.pause();
        }
        syncVideoBtn();
      });
      demoVideo.addEventListener("play", syncVideoBtn);
      demoVideo.addEventListener("pause", syncVideoBtn);
      if (!reducedMotion && "IntersectionObserver" in window) {
        const vidObs = new IntersectionObserver(entries => {
          entries.forEach(entry => {
            if (entry.isIntersecting && !userPaused) {
              demoVideo.play().catch(() => {});
            } else if (!entry.isIntersecting && !demoVideo.paused) {
              demoVideo.pause();
            }
          });
        }, { threshold: 0.25 });
        vidObs.observe(demoVideo);
      }
      syncVideoBtn();
    }
  }

  /* 4. GHOSTTY-STYLE DOCUMENTATION ENGINE (docs.html) */
  const flatItems = [];
  if (window.WAYSLATE_DOCS_NAV) {
    window.WAYSLATE_DOCS_NAV.forEach(sec => {
      sec.items.forEach(item => flatItems.push({ ...item, group: sec.group }));
    });
  }

  let sidebarRef = null;
  let menuBtnRef = null;
  const mobileDrawerMedia = window.matchMedia ? window.matchMedia("(max-width: 820px)") : null;

  function syncSidebarInert() {
    if (!sidebarRef) return;
    const isMobile = Boolean(mobileDrawerMedia && mobileDrawerMedia.matches);
    const isOpen = sidebarRef.classList.contains("open");
    sidebarRef.inert = isMobile && !isOpen;
  }

  function closeSidebar(restoreFocus) {
    if (!sidebarRef) return;
    const wasOpen = sidebarRef.classList.contains("open");
    sidebarRef.classList.remove("open");
    if (menuBtnRef) menuBtnRef.setAttribute("aria-expanded", "false");
    syncSidebarInert();
    if (restoreFocus && wasOpen && menuBtnRef) menuBtnRef.focus();
  }

  if (pageType === "docs" && window.WAYSLATE_DOCS_NAV && window.WAYSLATE_DOCS_PAGES) {
    const sidebar = document.getElementById("docsSidebar");
    const content = document.getElementById("docContent");
    const tocList = document.getElementById("docToc");
    const menuBtn = document.getElementById("menuToggle");
    const topNavLinks = Array.from(document.querySelectorAll(".topbar-nav .nav-link"));
    let currentPageId = null;
    sidebarRef = sidebar;
    menuBtnRef = menuBtn;

    sidebar.innerHTML = window.WAYSLATE_DOCS_NAV.map(sec => `
      <div class="side-group">
        <div class="side-group-title">${sec.group}</div>
        <ul class="side-list">
          ${sec.items.map(it => `<li class="side-item"><a href="#${it.id}" data-doc="${it.id}">${it.title}</a></li>`).join("")}
        </ul>
      </div>
    `).join("");

    syncSidebarInert();
    if (mobileDrawerMedia && typeof mobileDrawerMedia.addEventListener === "function") {
      mobileDrawerMedia.addEventListener("change", () => {
        if (mobileDrawerMedia.matches && sidebar.contains(document.activeElement)) {
          menuBtn.focus();
        }
        closeSidebar(false);
      });
    }

    if (menuBtn) {
      menuBtn.setAttribute("aria-expanded", "false");
      menuBtn.addEventListener("click", e => {
        e.stopPropagation();
        const isOpen = sidebar.classList.toggle("open");
        menuBtn.setAttribute("aria-expanded", String(isOpen));
        syncSidebarInert();
        if (isOpen) {
          const activeLink = sidebar.querySelector("a.active") || sidebar.querySelector("a[data-doc]");
          if (activeLink) activeLink.focus();
        }
      });
    }

    document.addEventListener("focusin", e => {
      if (sidebar.classList.contains("open") && !sidebar.contains(e.target) &&
          e.target !== menuBtn && !isModalOpen()) closeSidebar(false);
    });
    sidebar.addEventListener("click", e => {
      if (e.target.closest("a[data-doc]")) closeSidebar(false);
    });
    document.addEventListener("click", e => {
      if (sidebar.classList.contains("open") && !sidebar.contains(e.target) && e.target !== menuBtn) {
        closeSidebar(false);
      }
    });

    let currentTocId = null;
    let activeHeadings = [];

    function slugify(str) {
      return str.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/(^-|-$)/g, "");
    }

    function setActiveToc(hid) {
      if (currentTocId === hid) return;
      currentTocId = hid;
      tocList.querySelectorAll("a").forEach(a => {
        const active = a.dataset.toc === hid;
        a.classList.toggle("active", active);
        if (active) a.setAttribute("aria-current", "location");
        else a.removeAttribute("aria-current");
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

    function renderDoc(id, sectionSlug, moveFocus) {
      const pageId = Object.hasOwn(window.WAYSLATE_DOCS_PAGES, id) ? id : "start-with-ai";
      const page = window.WAYSLATE_DOCS_PAGES[pageId];
      currentPageId = pageId;
      document.title = `${page.title}: WAYSLATE Docs`;
      syncTopNav(pageId);

      const idx = flatItems.findIndex(x => x.id === pageId);
      const prev = idx > 0 ? flatItems[idx - 1] : null;
      const next = idx >= 0 && idx < flatItems.length - 1 ? flatItems[idx + 1] : null;

      content.innerHTML = `
        <div class="doc-breadcrumb">${page.group} // ${pageId.toUpperCase()}</div>
        <h1 tabindex="-1">${page.title}</h1>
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
        const isActive = a.dataset.doc === pageId;
        a.classList.toggle("active", isActive);
        if (isActive) a.setAttribute("aria-current", "page");
        else a.removeAttribute("aria-current");
      });
      closeSidebar(false);

      currentTocId = null;
      const headings = Array.from(content.querySelectorAll("h2, h3"));
      activeHeadings = headings;
      const usedIds = new Set();
      headings.forEach(h => {
        let hid = slugify(h.textContent);
        if (usedIds.has(hid)) hid += "-" + usedIds.size;
        usedIds.add(hid);
        h.id = "sec-" + hid;
      });
      tocList.innerHTML = headings.map(h => {
        const slug = h.id.replace(/^sec-/, "");
        return `<li><a href="#${pageId}/${slug}" class="${h.tagName === "H3" ? "sub" : ""}" data-toc="${h.id}">${h.textContent}</a></li>`;
      }).join("");

      tocList.querySelectorAll("a[data-toc]").forEach(a => {
        a.addEventListener("click", e => {
          e.preventDefault();
          const el = document.getElementById(a.dataset.toc);
          if (el) {
            const targetHash = a.getAttribute("href");
            if (targetHash && history.replaceState) {
              history.replaceState(null, "", targetHash);
            }
            el.scrollIntoView({ behavior: scrollBehavior });
            setActiveToc(a.dataset.toc);
          }
        });
      });

      if (headings.length) setActiveToc(headings[0].id);

      if (sectionSlug) {
        const targetId = sectionSlug.startsWith("sec-") ? sectionSlug : "sec-" + sectionSlug;
        const targetEl = document.getElementById(targetId);
        if (targetEl) {
          targetEl.scrollIntoView({ behavior: "instant" });
          setActiveToc(targetId);
          return;
        }
      }

      window.scrollTo({ top: 0, behavior: "instant" });
      const pb = document.getElementById("scrollProgress");
      if (pb) pb.style.width = "0%";
      if (moveFocus) {
        const h1 = content.querySelector("h1");
        if (h1) h1.focus({ preventScroll: true });
      }
    }

    window.addEventListener("scroll", () => {
      if (!activeHeadings.length) return;
      const atEnd = window.innerHeight + window.scrollY >= root.scrollHeight - 4;
      const heading = atEnd ? activeHeadings.at(-1) :
        activeHeadings.findLast(h => h.getBoundingClientRect().top <= 100);
      setActiveToc((heading || activeHeadings[0]).id);
    }, { passive: true });

    function handleHash(isUserNav) {
      const raw = (location.hash || "#start-with-ai").slice(1);
      if (raw.includes("/")) {
        const [pagePart, secPart] = raw.split("/", 2);
        if (currentPageId === pagePart && secPart) {
          const targetId = secPart.startsWith("sec-") ? secPart : "sec-" + secPart;
          const el = document.getElementById(targetId);
          if (el) {
            el.scrollIntoView({ behavior: scrollBehavior });
            setActiveToc(targetId);
            return;
          }
        }
        renderDoc(pagePart, secPart, isUserNav);
        return;
      }
      if (raw.startsWith("sec-")) {
        const el = document.getElementById(raw);
        if (el) {
          el.scrollIntoView({ behavior: scrollBehavior });
          setActiveToc(raw);
          return;
        }
        // A bare #sec-* bookmark has no page id on a fresh load.
        const owner = flatItems.find(item => {
          const template = document.createElement("template");
          template.innerHTML = window.WAYSLATE_DOCS_PAGES[item.id].html;
          return Array.from(template.content.querySelectorAll("h2, h3"))
            .some(h => "sec-" + slugify(h.textContent) === raw);
        });
        renderDoc(owner?.id || "start-with-ai", raw, isUserNav);
        return;
      }
      renderDoc(raw, null, isUserNav);
    }

    window.addEventListener("hashchange", () => handleHash(true));
    handleHash(false);
  }

  /* 5. GLOBAL SEARCH DIALOG (Ctrl+K / /) */
  const modal = document.getElementById("searchModal");
  const openSearchBtn = document.getElementById("openSearch");
  const closeSearchBtn = document.getElementById("closeSearch");
  const searchInput = document.getElementById("searchInput");
  const searchResults = document.getElementById("searchResults");
  const searchStatus = document.getElementById("searchStatus");

  const searchIndex = flatItems.map(item => {
    const p = window.WAYSLATE_DOCS_PAGES[item.id];
    const tmp = document.createElement("div");
    tmp.innerHTML = p ? p.html : "";
    const text = (tmp.textContent || "").replace(/\s+/g, " ").trim();
    const codeTokens = Array.from(tmp.querySelectorAll("code"))
      .map(el => (el.textContent || "").trim().toLowerCase())
      .join(" ");
    return {
      id: item.id,
      group: item.group,
      title: item.title,
      titleLower: item.title.toLowerCase(),
      idLower: item.id.toLowerCase(),
      lead: p ? p.lead : "",
      leadLower: (p ? p.lead : "").toLowerCase(),
      codeTokens,
      haystack: `${item.id} ${item.group} ${item.title} ${p ? p.lead : ""} ${text}`.toLowerCase()
    };
  });

  let selectedIdx = 0;
  let currentMatches = [];
  let lastTriggerEl = null;

  function scoreMatch(entry, q) {
    if (!entry.haystack.includes(q)) return 0;
    let score = 1;
    if (entry.idLower === q || entry.titleLower === q) score += 100;
    if (entry.titleLower.includes(q)) score += 40;
    if (entry.codeTokens.includes(`wayslate ${q}`) || entry.codeTokens.includes(q)) score += 35;
    if (entry.leadLower.includes(q)) score += 15;
    return score;
  }

  function renderSearch(query) {
    const q = query.trim().toLowerCase();
    currentMatches = q
      ? searchIndex
          .map(entry => ({ entry, score: scoreMatch(entry, q) }))
          .filter(x => x.score > 0)
          .sort((a, b) => b.score - a.score)
          .slice(0, 10)
          .map(x => x.entry)
      : searchIndex.slice(0, 8);
    selectedIdx = 0;

    searchResults.textContent = "";
    searchResults.scrollTop = 0;
    if (currentMatches.length === 0) {
      const li = document.createElement("li");
      li.style.cssText = "padding:16px;font-family:var(--font-mono);font-size:0.8rem;color:var(--ink-dim)";
      li.textContent = `NO MATCHES FOR "${query}"`;
      searchResults.appendChild(li);
      if (searchInput) searchInput.removeAttribute("aria-activedescendant");
      if (searchStatus) searchStatus.textContent = `0 results for ${query}`;
      return;
    }

    searchResults.innerHTML = currentMatches.map((m, i) => `
      <li role="presentation">
        <a href="docs.html#${m.id}" id="sr-opt-${i}" role="option" aria-selected="${i === 0 ? "true" : "false"}" class="${i === 0 ? "selected" : ""}" data-idx="${i}">
          <div class="sr-group">${m.group}</div>
          <div class="sr-title">${m.title}</div>
          <div class="sr-snippet">${m.lead}</div>
        </a>
      </li>
    `).join("");

    if (searchInput) searchInput.setAttribute("aria-activedescendant", "sr-opt-0");
    if (searchStatus) {
      searchStatus.textContent = `${currentMatches.length} result${currentMatches.length === 1 ? "" : "s"}`;
    }

    searchResults.querySelectorAll("a").forEach(a => {
      a.addEventListener("click", () => closeSearch(false));
    });
  }

  function isModalOpen() {
    if (!modal) return false;
    return typeof modal.open === "boolean" ? modal.open : modal.classList.contains("open");
  }

  function openSearch() {
    if (!modal || isModalOpen()) return;
    lastTriggerEl = document.activeElement instanceof HTMLElement ? document.activeElement : openSearchBtn;
    if (typeof modal.showModal === "function") modal.showModal();
    else modal.classList.add("open");
    searchInput.value = "";
    renderSearch("");
    searchInput.focus();
  }

  function closeSearch(restoreFocus = true) {
    if (!modal || !isModalOpen()) return;
    if (typeof modal.close === "function") modal.close();
    else modal.classList.remove("open");
    if (restoreFocus && lastTriggerEl && typeof lastTriggerEl.focus === "function") {
      lastTriggerEl.focus();
    }
  }

  if (openSearchBtn) openSearchBtn.addEventListener("click", openSearch);
  if (closeSearchBtn) closeSearchBtn.addEventListener("click", () => closeSearch(true));
  if (modal) {
    modal.addEventListener("click", e => {
      if (e.target === modal) closeSearch(true);
    });
    modal.addEventListener("cancel", e => {
      e.preventDefault();
      closeSearch(true);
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
        closeSearch(false);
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
      const sel = i === selectedIdx;
      a.classList.toggle("selected", sel);
      a.setAttribute("aria-selected", String(sel));
      if (sel) {
        a.scrollIntoView({ block: "nearest", behavior: "instant" });
        if (searchInput) searchInput.setAttribute("aria-activedescendant", a.id);
      }
    });
  }

  window.addEventListener("keydown", e => {
    if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
      e.preventDefault();
      if (isModalOpen()) closeSearch(true);
      else openSearch();
    } else if (e.key === "Escape") {
      if (isModalOpen()) closeSearch(true);
      else closeSidebar(true);
    } else if (e.key === "/" && !isModalOpen() &&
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
