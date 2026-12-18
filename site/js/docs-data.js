/* ============================================================================
   WAYSLATE DOCUMENTATION CORPUS
   Grounded in Wayslate 0.16.1 (CLI, MCP server, wayslate.pyz) + BYO-Storage Connectors.
   ============================================================================ */

window.WAYSLATE_HERO_DEMOS = {
  nextday: {
    cmd: "Continue from AI_BOOTSTRAP in my workspace folder.",
    copyLabel: "COPY PROMPT",
    meta: "DAY 2 · SWITCHED FROM CLAUDE TO CODEX · PER-TURN CONTEXT + AUTO-SKILL",
    html: `<span class="t-amber">USER (next day, new session in Codex after working in Claude):</span>
<span class="t-cmd">"Continue from AI_BOOTSTRAP in my workspace folder."</span>

<span class="t-dim">[entry]</span> Read AI_BOOTSTRAP + RULES + CONTEXT <span class="t-ok">(yesterday's last turn loaded)</span>
<span class="t-dim">[lang]</span>  Detected user language: <span class="t-cyan">auto</span> (global rules stay in English)
<span class="t-dim">[work]</span>  Completed monthly receipt check against live sheet (rev_94812)

<span class="t-ok">CONTEXT UPDATED (material turn delta):</span>
  Next step -&gt; Review annual insurance renewal before Friday.

<span class="t-amber">PROACTIVE AGENT SUGGESTION:</span>
  1. You corrected tax-category mapping twice. Save it to <span class="t-cmd">RULES</span>?
  2. This monthly reconciliation ran twice. Forge a reusable
     <span class="t-cmd">monthly-reconcile</span> skill in <span class="t-cmd">SKILLS/</span>?

<span class="t-cyan">USER:</span> "Yes, save both." <span class="t-ok">OK Saved &amp; active for future sessions.</span>`
  },
  chat: {
    cmd: "Read these Wayslate files and set up my workspace (ask me for the topic and storage if I did not specify them):\nhttps://raw.githubusercontent.com/RavenEibu/wayslate/main/START_WITH_AI.md\nhttps://raw.githubusercontent.com/RavenEibu/wayslate/main/core/CORE_RULES.md\nhttps://raw.githubusercontent.com/RavenEibu/wayslate/main/core/PROACTIVE_LOOP.md\nhttps://raw.githubusercontent.com/RavenEibu/wayslate/main/core/STORAGE_CONNECTORS.md\nhttps://raw.githubusercontent.com/RavenEibu/wayslate/main/SKILLS_INDEX.md",
    copyLabel: "COPY PROMPT",
    meta: "LEVEL 1 · ANY WEB AI · ANY TOPIC · ANY STORAGE · AUTO LANGUAGE",
    html: `<span class="t-amber">YOU · ANY WEB AI CONNECTED TO YOUR STORAGE</span>
<span class="t-cmd">"Read these Wayslate files and set up my workspace (ask me for the topic and storage if I did not specify them):</span>
<span class="t-cmd">https://raw.githubusercontent.com/RavenEibu/wayslate/main/START_WITH_AI.md</span>
<span class="t-cmd">https://raw.githubusercontent.com/RavenEibu/wayslate/main/core/CORE_RULES.md</span>
<span class="t-cmd">https://raw.githubusercontent.com/RavenEibu/wayslate/main/core/PROACTIVE_LOOP.md</span>
<span class="t-cmd">https://raw.githubusercontent.com/RavenEibu/wayslate/main/core/STORAGE_CONNECTORS.md</span>
<span class="t-cmd">https://raw.githubusercontent.com/RavenEibu/wayslate/main/SKILLS_INDEX.md"</span>

<span class="t-dim">[ai]</span> Read all 5 raw Wayslate files (core protocol + 31-skill index).
<span class="t-dim">[ai]</span> Language detected: <span class="t-cyan">auto (matches your messages)</span>
<span class="t-dim">[ai]</span> Topic &amp; storage: <span class="t-cyan">asks once if omitted, then adapts to your domain</span>

<span class="t-ok">CREATED IN YOUR CHOSEN STORAGE</span>
  <span class="t-box">├── AI_BOOTSTRAP</span>  <span class="t-dim">(Entry rules + raw upstream &amp; skill index links)</span>
  <span class="t-box">├── RULES</span>         <span class="t-dim">(Domain standing rules, owner-approved)</span>
  <span class="t-box">├── CONTEXT</span>       <span class="t-dim">(Living state + active tracks)</span>
  <span class="t-box">├── Skills/</span>       <span class="t-dim">(INDEX + 1 domain starter skill)</span>
  <span class="t-box">└── Proposals/</span>    <span class="t-dim">(QUEUE log for drafts &amp; live-file edits)</span>

<span class="t-ok">READY.</span> <span class="t-dim">Tomorrow in any other AI, just point it to AI_BOOTSTRAP.</span>
<span class="t-dim">Need deterministic gates? Connect via wayslate mcp, wayslate.pyz, or CLI.</span>`
  },
  ask: {
    cmd: "pipx install wayslate && wayslate start ~/my-project",
    copyLabel: "COPY INSTALL CMD",
    meta: "LEVEL 2 · OPTIONAL CLI · ZERO DEPS · CITED OFFLINE SEARCH",
    html: `<span class="t-prompt">$</span> <span class="t-cmd">pipx install wayslate &amp;&amp; wayslate start ~/my-project</span>
<span class="t-ok">installed package wayslate 0.16.1</span> <span class="t-dim">(0 runtime dependencies)</span>
<span class="t-dim">[start]</span> wrote AI_BOOTSTRAP.md, AGENTS.md, CLAUDE.md, GEMINI.md, CONTEXT.toml
<span class="t-dim">[index]</span> SQLite FTS5 rebuilt in 0.14s (local cache, offline)
<span class="t-ok">WAYSLATE_CHECK=PASS</span> <span class="t-dim">(wayslate doctor . -&gt; 0 findings)</span>

<span class="t-prompt">$</span> <span class="t-cmd">wayslate ask "What are our deployment invariants?"</span>
<span class="t-cyan">PACK STATUS:</span> <span class="t-ok">CURRENT</span> (SHA-256 verified citations)
  <span class="t-amber">[C1]</span> core/FRAMEWORK.md#L30-L44       (sha256:2f71c4a9)
       MODEL_MEMORY != PROJECT_MEMORY; CLAIM_STRENGTH &lt;= EVIDENCE_STRENGTH
  <span class="t-amber">[C2]</span> core/CORE_RULES.md#L19-L24      (sha256:9b1e02d1)
       Start technical work in MODE = AUDIT; persist before claiming done.

<span class="t-prompt">$</span> <span class="t-cmd">wayslate ask --check draft-answer.md</span>
<span class="t-ok">EVIDENCE_GATE=PASS</span> <span class="t-dim">(citation coverage verified against CURRENT sources)</span>`
  },
  team: {
    cmd: "wayslate check . && wayslate replay",
    copyLabel: "COPY CMD",
    meta: "LEVEL 3 · TEAMS & PROMOTION · DETERMINISTIC GATES & REPLAY",
    html: `<span class="t-prompt">$</span> <span class="t-cmd">wayslate check . && wayslate replay</span>
<span class="t-ok">WAYSLATE_CHECK=PASS</span> (4 checks)
  - manifest_check.py : <span class="t-ok">OK</span> (31 surfaces, 57 dispositions, 0 leaks)
  - route_context.py  : <span class="t-ok">OK</span> (CONTEXT.toml deterministic)
  - context_lint.py   : <span class="t-ok">OK</span> (headers, markers, UTF-8/LF clean)
  - context_doctor.py : <span class="t-ok">OK</span> (0 dangling links, 0 stale epochs)

<span class="t-dim">[replay]</span> Running 8 canonical adversarial invariants...
  case-01 authority_separation       <span class="t-ok">PASS</span>
  case-02 freshness_stale_external   <span class="t-ok">PASS</span>
  case-03 evidence_claim_gate        <span class="t-ok">PASS</span>
  case-04 privacy_boundary           <span class="t-ok">PASS</span>
  case-08 acl_cross_user_isolation   <span class="t-ok">PASS</span>
<span class="t-ok">OK: 8/8 replay cases passed</span>`
  }
};

window.WAYSLATE_DOCS_NAV = [
  {
    group: "GETTING STARTED",
    items: [
      { id: "start-with-ai", title: "Start with Any AI (No CLI)" },
      { id: "about", title: "About & Origin" },
      { id: "quickstart", title: "CLI Quickstart (1 Minute)" },
      { id: "installation", title: "Installation & Home Layout" }
    ]
  },
  {
    group: "CORE CONCEPTS",
    items: [
      { id: "proactive-loop", title: "Per-Turn Loop & Auto-Skills" },
      { id: "execution-modes", title: "Execution Modes & Privacy" },
      { id: "core-rules", title: "Core Rules vs. User Rules" },
      { id: "routing", title: "Deterministic Routing" },
      { id: "gates", title: "Evidence & Freshness Gates" },
      { id: "learning", title: "Self-Learning & Promotion" }
    ]
  },
  {
    group: "STORAGE CONNECTORS",
    items: [
      { id: "storage-overview", title: "BYO-Storage Overview" },
      { id: "storage-git", title: "Git Backend (Reference)" },
      { id: "storage-gdrive", title: "Google Drive (Finance & Docs)" },
      { id: "storage-local", title: "Local Folders, NAS & S3" }
    ]
  },
  {
    group: "MODULES & ARCHITECTURE",
    items: [
      { id: "knowledge", title: "Cited Retrieval (wayslate ask)" },
      { id: "gen11-compiler", title: "Gen11 Context Compiler" },
      { id: "team-mode", title: "Team Cooperative Mode" },
      { id: "privacy", title: "Private State & Privacy" },
      { id: "i18n", title: "Multi-Language (i18n)" }
    ]
  },
  {
    group: "REFERENCE",
    items: [
      { id: "cli-reference", title: "CLI Command Reference" },
      { id: "configuration", title: "Configuration Files" },
      { id: "schemas", title: "JSON Schemas & Contracts" },
      { id: "brand", title: "Brand & Visual Identity" }
    ]
  }
];

window.WAYSLATE_DOCS_PAGES = {
  "start-with-ai": {
    group: "GETTING STARTED",
    title: "Start with Any AI (No CLI)",
    lead: "Give your AI a folder for project rules, decisions and next steps. You can pick up the work in a different chat without copying the conversation.",
    html: `
      <div class="callout invariant">
        <div class="callout-title">HOW WAYSLATE RUNS EVERYWHERE (SAME 5 FILES)</div>
        <p>In a pure web chat without CLI or MCP, Wayslate runs in <strong>portable protocol mode</strong> (same 5 surfaces, rules, proactive loop, and direct raw URLs to all 35 active skills via <code>SKILLS_INDEX.md</code>). Whenever you want deterministic code gates (offline SQLite FTS5 <code>ask</code>, literal <code>slice</code>, HMAC <code>privacy-check</code>, <code>replay</code>), connect via <code>wayslate mcp</code>, run the single-file <code>wayslate.pyz</code> zipapp, or install the local CLI with zero migration.</p>
      </div>

      <h2>Step 1: Paste the general-purpose 5-URL prompt in your language</h2>
      <p>Open ChatGPT, Gemini, or Claude connected to your chosen storage (Google Drive, Notion, Dropbox, or a folder). You can mention your topic and storage right away or let the AI ask you. Keep all five raw links so your AI can open each file directly.</p>
      <div class="code-block prompt-block">
        <div class="code-head"><span>English // General-purpose (any topic, any storage)</span><button class="copy-mini" data-copy aria-live="polite">Copy prompt</button></div>
        <pre><code>Read these Wayslate files and set up my workspace (ask me for the topic and storage if I did not specify them):
https://raw.githubusercontent.com/RavenEibu/wayslate/main/START_WITH_AI.md
https://raw.githubusercontent.com/RavenEibu/wayslate/main/core/CORE_RULES.md
https://raw.githubusercontent.com/RavenEibu/wayslate/main/core/PROACTIVE_LOOP.md
https://raw.githubusercontent.com/RavenEibu/wayslate/main/core/STORAGE_CONNECTORS.md
https://raw.githubusercontent.com/RavenEibu/wayslate/main/SKILLS_INDEX.md</code></pre>
      </div>
      <div class="code-block prompt-block">
        <div class="code-head"><span>Español // Generalista (cualquier tema, cualquier storage)</span><button class="copy-mini" data-copy aria-live="polite">Copy prompt</button></div>
        <pre><code>Leé estos archivos de Wayslate y armame mi espacio de trabajo (preguntame el tema y dónde guardarlo si no te lo dije):
https://raw.githubusercontent.com/RavenEibu/wayslate/main/START_WITH_AI.md
https://raw.githubusercontent.com/RavenEibu/wayslate/main/core/CORE_RULES.md
https://raw.githubusercontent.com/RavenEibu/wayslate/main/core/PROACTIVE_LOOP.md
https://raw.githubusercontent.com/RavenEibu/wayslate/main/core/STORAGE_CONNECTORS.md
https://raw.githubusercontent.com/RavenEibu/wayslate/main/SKILLS_INDEX.md</code></pre>
      </div>
      <div class="callout tip">
        <div class="callout-title">Using another language?</div>
        <p>Write the first line in your own language. Wayslate follows the language you use in chat.</p>
      </div>

      <h2>Step 2: Full framework read, minimal questions</h2>
      <p>The AI fetches the canonical raw core files (<code>CORE_RULES.md</code>, <code>PROACTIVE_LOOP.md</code>, <code>STORAGE_CONNECTORS.md</code>), detects your language automatically, and asks only what you did not already specify. If you already named your topic and storage, it creates the workspace right away.</p>

      <h2>Step 3: The AI creates 5 populated native items (no empty stubs)</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Item</th><th>Google Drive / Notion / Folder</th><th>Role</th></tr></thead>
          <tbody>
            <tr><td><code>AI_BOOTSTRAP</code></td><td>Google Doc / Notion page / <code>AI_BOOTSTRAP.md</code></td><td>Complete entry contract, folder routing map, and raw Wayslate reference links.</td></tr>
            <tr><td><code>RULES</code></td><td>Google Doc / Notion page / <code>RULES.md</code></td><td>Domain-tailored standing rules, updated proactively when you confirm.</td></tr>
            <tr><td><code>CONTEXT</code></td><td>Google Doc / Notion page / <code>CONTEXT.md</code></td><td>Living snapshot with active tracks, sources, blockers, and next step updated per material turn.</td></tr>
            <tr><td><code>SKILLS</code></td><td>Subfolder <code>Skills/</code> + <code>INDEX</code> + 1 starter skill</td><td>Reusable workflows seeded with one concrete domain skill and improved as tasks repeat.</td></tr>
            <tr><td><code>PROPOSALS</code></td><td>Subfolder <code>Proposals/</code> + <code>QUEUE</code> log</td><td>Working staging queue for drafts, live-file edits, or team promotion candidates.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>Step 4: Continue from any chat or AI later</h2>
      <p>When you open a new chat tomorrow (even in a different provider), point it to <code>AI_BOOTSTRAP</code> in that folder. Your rules, decisions, and links to live spreadsheets are already there.</p>

      <h2>Growing to multiple tasks and teammates</h2>
      <ul>
        <li><strong>Multiple tasks in one workspace:</strong> Add a <code>Tasks/</code> folder (or child pages in Notion / Docs in Drive) with one compact capsule per task and list only active task links inside <code>CONTEXT</code>. The AI loads only the active task and never mixes state across tasks.</li>
        <li><strong>Sharing with teammates:</strong> Keep shared team truth in the shared folder or repository and personal notes/credentials in each person&rsquo;s own private space. Rule edits and live changes go through <code>PROPOSALS</code> (or per-user PR/MR branches in Git) before becoming team truth.</li>
      </ul>

      <h2>When you want more (optional)</h2>
      <ul>
        <li><strong>Level 2 (CLI):</strong> Run <code>wayslate start</code> to add local offline search (<code>wayslate ask</code>), secret scanning on lessons (<code>wayslate learn</code>), and 35 active skills + 99 catalog skills.</li>
        <li><strong>Level 3 (Power &amp; Teams):</strong> Enable deterministic <code>CONTEXT.toml</code> routing, cooperative Git branches, privacy projection, and 8 replay invariants.</li>
      </ul>
    `
  },

  about: {
    group: "GETTING STARTED",
    title: "About & Origin",
    lead: "Wayslate is a provider-neutral, storage-agnostic context and learning framework built so value accumulates in your system instead of disappearing when a chat ends.",
    html: `
      <div class="callout invariant">
        <div class="callout-title">MOTTO // TUA SCIENTIA &middot; TUAE LEGES &middot; QUAVIS MENTE</div>
        <p><strong>Your knowledge &middot; Your laws &middot; With any mind.</strong> The value accumulates in your durable system, never inside a single model session.</p>
      </div>

      <h2>The original problem Wayslate solved</h2>
      <p>Wayslate started from a concrete recurring failure in day-to-day AI work: using chat history as project memory breaks as soon as you switch threads, models, or devices. New chats forgot active state, reopened already-resolved decisions, scanned whole repositories blindly, and mixed unverified guesses with live facts.</p>
      <p>The first solution was simple context compression: one compact index and a handful of structured files per project with an explicit source priority (<code>LIVE_SOURCE &gt; NOTES &gt; SUMMARY &gt; CHAT_HISTORY</code>). Over real pressure-testing across engineering operations, non-developer analysis, creative projects, personal organization, and local 27B models, those simple files evolved into a full set of deterministic invariants:</p>
      <div class="code-block">
        <div class="code-head"><span>LINEAGE // CORE INVARIANTS</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>MODEL_MEMORY != PROJECT_MEMORY
CHAT_HISTORY != CURRENT_WORK_STATE
EVIDENCE != AUTHORIZATION
CAPABILITY != AUTHORITY
STATED_BY_OWNER != INFERRED
SHADOW != HIDDEN
AUTOLEARNING != ACCUMULATE_DATA</code></pre>
      </div>

      <h2>One framework across every domain</h2>
      <ul>
        <li><strong>Personal &amp; everyday life:</strong> Budgets, study notes, and life projects where owner statements become <code>CURRENT</code> and AI inferences stay <code>CANDIDATE</code> until confirmed in natural conversation.</li>
        <li><strong>Analysis &amp; business work:</strong> Data, reconciliation, and stakeholder requirements where source records outrank chat memory and learning stays transparent (<code>INTERESTING != LEARNING</code>).</li>
        <li><strong>Creative &amp; authorial projects:</strong> Writing, music, and design where authorial decisions outrank AI drafts (<code>EXPERIMENT != ACCEPTED_CANON</code>).</li>
        <li><strong>Software, infrastructure &amp; teams:</strong> Deterministic routing, cooperative branches, privacy projection, local executors, and verified readback.</li>
      </ul>

      <h2>Status and licensing</h2>
      <p>Wayslate is at <strong><code>0.16.1</code> (CLI with companion <code>&lt;project&gt;-context</code> layout for code repos, workstation-path privacy lint, passive update detection, <code>wayslate rollout</code>, hardened MCP <code>2025-03-26</code> server, executable BYO-Storage drivers, and portable <code>wayslate.pyz</code>)</strong>, published under the <strong>Apache License 2.0</strong> (<code>LICENSE</code> / <code>NOTICE.md</code>). Commercial team/enterprise support and curated domain skill packs are offered separately.</p>

      <h2>Support and enterprise contact</h2>
      <ul>
        <li><strong>Support development:</strong> <a class="inline-link" href="https://ko-fi.com/raveneibu" target="_blank" rel="noopener">Ko-fi (USD / International)</a> and <a class="inline-link" href="https://cafecito.app/raveneibu" target="_blank" rel="noopener">Cafecito (ARS / Argentina)</a>.</li>
        <li><strong>Enterprise and team licensing:</strong> For commercial licensing, custom storage connectors, team rollout, or domain skill packs, email <a class="inline-link" href="mailto:arcemartinez.agustin@gmail.com?subject=Wayslate%20Enterprise%20Inquiry">arcemartinez.agustin@gmail.com</a>.</li>
      </ul>
    `
  },

  quickstart: {
    group: "GETTING STARTED",
    title: "Quickstart (1 Minute)",
    lead: "One command sets up your personal home, universal core rules, personal rules file, skills, and project adapters.",
    html: `
      <h2>Prerequisites</h2>
      <ul>
        <li><strong>Python 3.11+:</strong> The CLI, governance tools, and retrieval index use only the Python standard library.</li>
        <li><strong>Git:</strong> Optional for local-only or Google Drive workflows; required for applying patches and PR-reviewed team mode.</li>
      </ul>

      <h2>1. Install the CLI</h2>
      <p>Install directly from PyPI with zero runtime dependencies (no cloning required):</p>
      <div class="code-block">
        <div class="code-head"><span>PIPX (RECOMMENDED)</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>pipx install wayslate</code></pre>
      </div>
      <div class="code-block">
        <div class="code-head"><span>UV TOOL</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>uv tool install wayslate</code></pre>
      </div>
      <div class="code-block">
        <div class="code-head"><span>EDITABLE / DIRECT FROM CHECKOUT</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>pip install -e .
./tools/bin/wayslate --help</code></pre>
      </div>

      <h2>2. Run the guided wizard</h2>
      <div class="code-block">
        <div class="code-head"><span>SHELL</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>wayslate start ~/my-project</code></pre>
      </div>
      <p>The wizard asks up to five questions: your name, your preferred language (<code>auto</code> replies in the language you write), your project name, solo or team mode, and (when a code repository is detected) whether to keep context in a separate <code>&lt;project&gt;-context</code> folder or inline. In one pass it performs four steps:</p>
      <ol>
        <li>Creates <code>~/.wayslate</code> with universal <code>rules/core.md</code>, your personal <code>rules/user.md</code>, 35 active skills, and a 99-skill MIT catalog.</li>
        <li>Symlinks active skills into your configured AI clients (customizable in <code>config/providers.toml</code>).</li>
        <li>Writes <code>AI_BOOTSTRAP.md</code>, provider adapters (<code>AGENTS.md</code>, <code>CLAUDE.md</code>, <code>GEMINI.md</code>), <code>CONTEXT.toml</code>, <code>context.md</code>, and <code>deployment.json</code> into the target context workspace (a separate sibling <code>&lt;project&gt;-context</code> folder for code repositories, or inline for personal/non-code folders).</li>
        <li>Builds the local SQLite FTS5 knowledge index and verifies the layout with <code>wayslate check</code>.</li>
      </ol>

      <h2>Non-interactive setup</h2>
      <div class="code-block">
        <div class="code-head"><span>SHELL</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>wayslate start ~/my-project --yes --owner "Sam" --name "My Project" --language auto --mode solo</code></pre>
      </div>

      <h2>The four daily commands</h2>
      <p>Open your preferred AI client or local model in your project folder after setup. Day-to-day work uses four commands:</p>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Command</th><th>What it does</th></tr></thead>
          <tbody>
            <tr><td><code>wayslate start [DIR]</code></td><td>Initialize your personal home and attach Wayslate to a project or folder.</td></tr>
            <tr><td><code>wayslate ask "question"</code></td><td>Build a cited, freshness-checked context pack from your storage.</td></tr>
            <tr><td><code>wayslate learn slug &lt; note.md</code></td><td>Save a verified lesson into <code>learning/inbox/</code> without auto-applying it.</td></tr>
            <tr><td><code>wayslate check [DIR]</code></td><td>Run read-only manifest, routing, lint, and semantic doctor checks.</td></tr>
          </tbody>
        </table>
      </div>
    `
  },

  installation: {
    group: "GETTING STARTED",
    title: "Installation & Home Layout",
    lead: "Where Wayslate stores rules, active skills, the inactive catalog, lessons, and rebuildable caches.",
    html: `
      <h2>Setting WAYSLATE_HOME</h2>
      <p>Install the stdlib-only package directly from PyPI with <code>pipx install wayslate</code> or <code>uv tool install wayslate</code> (bundles core rules, contracts, templates, skills, and replay fixtures), or run <code>pip install -e .</code> inside a local clone for development. Your personal hub defaults to <code>~/.wayslate</code>; point <code>WAYSLATE_HOME</code> to any directory (Git repo, NAS mount, or cloud-synced folder).</p>
      <div class="code-block">
        <div class="code-head"><span>SHELL</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>export WAYSLATE_HOME="$HOME/.wayslate"
wayslate init-home
wayslate sync --dry-run
wayslate doctor . --home</code></pre>
      </div>

      <h2>Home directory structure</h2>
      <div class="code-block">
        <div class="code-head"><span>LAYOUT</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>~/.wayslate/
├── config/
│   ├── humans.toml          # Optional language override (default: auto)
│   ├── providers.toml       # Skill directories and session log paths
│   └── knowledge.toml       # Registered source roots / storage caches
├── rules/
│   ├── core.md              # Universal baseline (portable across updates)
│   ├── user.md              # Personal rules evolved from approved lessons
│   └── AGENTS.md            # Entry adapter referencing core.md + user.md
├── skills/                  # 35 active skills linked into AI providers
├── catalog/                 # 99 inactive MIT skills (activate on demand)
├── learning/
│   ├── inbox/               # Unreviewed lessons from wayslate learn
│   ├── proposals/           # Patches waiting for human approval
│   ├── applied/             # Approved and applied history
│   └── routing.jsonl        # Model routing audit log
└── .wayslate-state/           # Disposable caches &amp; SQLite FTS5 index (gitignored)</code></pre>
      </div>

      <div class="callout tip">
        <div class="callout-title">IDEMPOTENT RE-RUNS</div>
        <p>Re-running <code>wayslate init-home</code> preserves your customized <code>rules/user.md</code> and custom skills. It creates only missing files.</p>
      </div>
    `
  },

  "proactive-loop": {
    group: "CORE CONCEPTS",
    title: "Per-Turn Loop & Auto-Skills",
    lead: "Continue tomorrow in any AI provider, with per-turn context updates, automatic language detection, proactive self-learning, and auto-skills active by default.",
    html: `
      <div class="callout invariant">
        <div class="callout-title">DEFAULT BEHAVIOR // ALWAYS PROACTIVE, ZERO FRICTION</div>
        <p>With Wayslate, you never have to remember special commands or copy summaries between chats. The agent updates <code>CONTEXT</code> on every material turn and proactively offers to save lessons and forge reusable skills whenever patterns repeat.</p>
      </div>

      <h2>How every turn works</h2>
      <div class="code-block">
        <div class="code-head"><span>LOOP // PER-TURN CONTINUITY</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>1. ENTRY       Read AI_BOOTSTRAP + RULES + CONTEXT (only the active scope)
2. LANGUAGE    Detect your language automatically (default: auto); global rules stay in English
3. WORK        Answer or execute using live storage with citations
4. TURN DELTA  Check CONTEXT freshness and update status/blockers/next-step in place.
               If storage is read-only (CHAT_ONLY), emit a copy-ready delta (TASK_CHECKPOINT_BLOCKED).
               If trivial read-only Q&amp;A -&gt; write nothing (NO-OP).
5. PROACTIVE   Notice a correction, preference, or repeated workflow (2+ times)?
   IMPROVE     Offer in plain language to save it to RULES or forge/update a SKILL.</code></pre>
      </div>

      <h2>Real user cases</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Case</th><th>Setup</th><th>How Wayslate behaves</th></tr></thead>
          <tbody>
            <tr><td><strong>Single provider</strong></td><td>One web chat, one IDE assistant, or one local Ollama model</td><td>When a thread hits its limit or you return tomorrow, a new chat reads yesterday&rsquo;s last turn delta from <code>CONTEXT</code> and continues immediately.</td></tr>
            <tr><td><strong>Multiple providers</strong></td><td>Web chat + OpenCode + Copilot + OpenRouter + local 27B model</td><td>Switch providers between morning and afternoon or switch models per task. Every AI loads the exact same <code>AI_BOOTSTRAP</code>, <code>CONTEXT</code>, <code>RULES</code>, and <code>SKILLS</code>.</td></tr>
            <tr><td><strong>Any language</strong></td><td>English, Spanish, Chinese, Japanese, French, or multilingual teams</td><td>Global core rules stay in English. Write in Spanish and the agent works in Spanish; write in Chinese and it works in Chinese, with zero manual setup.</td></tr>
            <tr><td><strong>Easy solo default</strong></td><td>Everyday personal or solo work</td><td>Self-learning and auto-skills run proactively in plain conversation. Saying &ldquo;yes&rdquo; saves the rule or skill immediately.</td></tr>
            <tr><td><strong>Advanced &amp; teams</strong></td><td>Power users, shared repos, or regulated teams</td><td>Turn on promotion gates: candidates enter <code>learning/inbox/</code>, pass steward review or PR (<code>wayslate review</code> / <code>wayslate apply</code>), and can promote into shared or upstream repositories.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>Proactive auto-skills</h2>
      <ul>
        <li><strong>Detect repetition:</strong> When a multi-step task repeats twice (monthly reconciliation, release checks, report formatting), the agent offers to activate a catalog skill or forge a new one.</li>
        <li><strong>Improve on friction:</strong> Right after a skill misses a step or needs a correction, the agent offers to patch that skill so the fix sticks.</li>
        <li><strong>Retire bloat:</strong> Unused skills are proposed for retirement to <code>catalog/retired/</code> so context stays lean.</li>
      </ul>
    `
  },

  "execution-modes": {
    group: "CORE CONCEPTS",
    title: "Execution Modes & Privacy Presets",
    lead: "Wayslate adapts to chat-only users, cloud API routers, local executors, and air-gapped local LLMs under one consistent model.",
    html: `
      <h2>Supported execution modes</h2>
      <p>Every person has a different hardware setup, technical background, and privacy boundary. Wayslate separates durable context from execution backends (<code>core/EXECUTION_TOPOLOGY.md</code>) so the same rules run across all six modes:</p>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Mode</th><th>How it runs</th><th>Best fit</th></tr></thead>
          <tbody>
            <tr><td><code>CHAT_ONLY</code></td><td>Web or app chat with connectors or file upload, zero terminal.</td><td>Everyday personal work, budgets, study notes, Google Docs, Notion.</td></tr>
            <tr><td><code>CLOUD_ONLY</code></td><td>Hosted cloud models or routers (OpenRouter, web chats, IDE agents).</td><td>Fast cloud reasoning with no local GPU required.</td></tr>
            <tr><td><code>CLI_AND_IDE</code></td><td>Local agent CLIs or IDE extensions (OpenCode, Copilot, custom CLIs).</td><td>Code, scripts, and local repository verification.</td></tr>
            <tr><td><code>LOCAL_EXECUTOR</code></td><td>Local deterministic scripts and sandboxes paired with local or cloud reasoning.</td><td>Verified tests, private network checks, and strict execution bounds.</td></tr>
            <tr><td><code>LOCAL_ONLY</code></td><td>Local runtimes (<code>llama.cpp</code>, Ollama, vLLM) tested down to a 27B quantized floor.</td><td>Offline, air-gapped, or zero-cloud-retention environments.</td></tr>
            <tr><td><code>HYBRID</code></td><td>Mix local scripts, small local triage, specialist cloud reasoning, and cross-review.</td><td>Cost-controlled engineering and multi-domain teams.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>Privacy and cost presets</h2>
      <ul>
        <li><code>PRIVACY_FIRST</code>: Zero cloud exposure for sensitive scopes; forces local or air-gapped execution.</li>
        <li><code>LOCAL_FIRST</code>: Prefers local scripts and local models; cloud fallback requires explicit approval.</li>
        <li><code>COST_FIRST</code>: Maximizes deterministic code, local models, and flat-rate tools while capping metered API spend.</li>
        <li><code>BALANCED</code>: Fast/local models for classification and extraction (<code>L2</code>), larger models for complex synthesis (<code>L3</code>).</li>
        <li><code>QUALITY_FIRST</code>: Routes complex <code>L3</code> reasoning to top-tier models regardless of cost plane.</li>
        <li><code>CLOUD_FIRST</code>: Offloads inference completely when local compute is unavailable.</li>
      </ul>

      <h2>Five execution layers</h2>
      <p>Wayslate applies <code>LOWEST_SUFFICIENT_LAYER_WINS</code> so deterministic checks run before invoking larger models:</p>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Layer</th><th>Executor</th><th>Examples</th></tr></thead>
          <tbody>
            <tr><td><strong>L0</strong></td><td>Deterministic code</td><td>Schema checks, hashing, Git, linters, arithmetic, privacy projection.</td></tr>
            <tr><td><strong>L1</strong></td><td>Deterministic scaffold</td><td>Templates, <code>CONTEXT.toml</code> routing, structured generators.</td></tr>
            <tr><td><strong>L2</strong></td><td>Bounded semantics</td><td>Small/local models handling triage, extraction, or scoped edits.</td></tr>
            <tr><td><strong>L3</strong></td><td>Semantic specialist</td><td>Larger reasoning models handling design, synthesis, or hard debugging.</td></tr>
            <tr><td><strong>L4</strong></td><td>Human authority</td><td><code>HUMAN_GATE</code> approvals, rule promotions, canonical merges, releases.</td></tr>
          </tbody>
        </table>
      </div>
    `
  },

  "core-rules": {
    group: "CORE CONCEPTS",
    title: "Core Rules vs. User Rules",
    lead: "A compact universal baseline ships out of the box, while your personal working rules accumulate from approved lessons.",
    html: `
      <h2>Three-tier rule precedence</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Layer</th><th>File</th><th>Owner</th><th>Scope</th></tr></thead>
          <tbody>
            <tr><td><strong>1. Core Rules</strong></td><td><code>$WAYSLATE_HOME/rules/core.md</code></td><td>Wayslate baseline</td><td>Universal invariants for any person, domain, and model.</td></tr>
            <tr><td><strong>2. User Rules</strong></td><td><code>$WAYSLATE_HOME/rules/user.md</code></td><td>You</td><td>Standing habits distilled from verified lessons and approved by you.</td></tr>
            <tr><td><strong>3. Project Rules</strong></td><td><code>AI_BOOTSTRAP.md</code></td><td>Each workspace</td><td>Domain or team constraints. Stricter project rules override lower tiers.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>The 9 universal core rules</h2>
      <ol>
        <li><strong>Language:</strong> Global rules, skills, and inter-agent briefs stay in English. Default to <code>auto</code> language detection so the AI replies in whatever language you write. Leave workspace files in their declared language.</li>
        <li><strong>Route before loading:</strong> Read <code>AI_BOOTSTRAP.md</code> and <code>CONTEXT.toml</code> (or <code>CONTEXT</code>) first, then load the smallest sufficient scope.</li>
        <li><strong>Evidence vs. authorization:</strong> Start technical tasks in <code>MODE = AUDIT</code>. Enter <code>MODE = IMPLEMENT</code> only with bounded human approval, and keep <code>CLAIM_STRENGTH &lt;= EVIDENCE_STRENGTH</code>.</li>
        <li><strong>Plan before state changes:</strong> Verify facts, classify risk, dry-run when possible, and ask for human approval before high-risk or irreversible mutations.</li>
        <li><strong>Proactive turn-by-turn continuity:</strong> On every material turn (decision, status, blocker, artifact, next step), update <code>CONTEXT</code> before closing so tomorrow&rsquo;s chat in any AI resumes cleanly. Write nothing on trivial Q&amp;A.</li>
        <li><strong>Proactive self-learning and auto-skills:</strong> Surface lessons, preferences, and repeated workflows (2+ times) directly in conversation (<code>SHADOW != HIDDEN</code>). In easy solo default, confirm in plain language; in advanced or team mode, stage proposals and apply via <code>wayslate apply</code> or PR.</li>
        <li><strong>Privacy and secret hygiene:</strong> Keep credentials and personal identifiers out of shared or public storage. Run <code>wayslate privacy-check</code> before exporting evidence.</li>
        <li><strong>Independent verification:</strong> Run deterministic tools (<code>wayslate check</code>, <code>wayslate replay</code>, project tests) first, and cross-review changes with an independent model when risk justifies it.</li>
        <li><strong>Model routing discipline:</strong> Pick the lowest sufficient layer and model (<code>wayslate plan</code>). Ask before escalating to a more expensive tier.</li>
      </ol>
    `
  },

  routing: {
    group: "CORE CONCEPTS",
    title: "Deterministic Routing",
    lead: "Resolve projects, storage mounts, and task files offline before an AI starts searching.",
    html: `
      <h2>CONTEXT.toml as an offline router</h2>
      <p>Wayslate uses a declarative <code>CONTEXT.toml</code> registry validated by <code>tools/route_context.py</code> so agents load exact entry files instead of scanning entire trees.</p>
      <div class="code-block">
        <div class="code-head"><span>SHELL</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>wayslate route --root ~/my-project --check
wayslate route --root ~/my-project --project billing
wayslate route --root ~/my-project --query "quarterly tax rules"</code></pre>
      </div>

      <h2>Fail-closed exit codes</h2>
      <div class="callout invariant">
        <div class="callout-title">INVARIANT // NO GUESSING ON UNKNOWN OR AMBIGUOUS NAMES</div>
        <p>When a project ID is unknown or a query matches multiple entries, <code>wayslate route</code> exits with code <code>3</code> and lists the matching candidates.</p>
      </div>

      <h2>Multiple tasks inside one project</h2>
      <p>Each project can declare <code>task_glob</code> (for example <code>projects/ops/tasks/*.md</code> or self-contained <code>projects/ops/tasks/*/current.md</code>). <code>wayslate route</code> matches both numeric tickets (<code>#11208</code>) and alphanumeric task slugs (<code>dns-migration</code>) from frontmatter and loads only that task&rsquo;s canonical capsule, never all tasks at once. For parallel, paused, forked, or merged tasks within one project, use <code>wayslate thread</code> (<code>start</code>, <code>pause</code>, <code>resume</code>, <code>fork</code>, <code>join</code>, <code>block</code>, <code>supersede</code>, <code>list</code>).</p>

      <h2>Bounded discovery</h2>
      <p><code>wayslate discover --root PATH --max-depth 3 --max-files 200</code> scans within explicit limits and emits enrollment candidates only. It never modifies <code>CONTEXT.toml</code> automatically.</p>
    `
  },

  gates: {
    group: "CORE CONCEPTS",
    title: "Evidence & Freshness Gates",
    lead: "Deterministic checks that block stale writes, ungrounded claims, and silent cost escalation.",
    html: `
      <h2>Invariants enforced in code</h2>
      <div class="code-block">
        <div class="code-head"><span>INVARIANTS</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>MODEL_MEMORY != PROJECT_MEMORY
CHAT_HISTORY != CURRENT_WORK_STATE
CLAIM_STRENGTH &lt;= EVIDENCE_STRENGTH
CANDIDATE != ACCEPTED
PUBLISHED != ADOPTED != REPLAY_VERIFIED</code></pre>
      </div>

      <h2>Freshness gate</h2>
      <p>Before applying a change or declaring current state, Wayslate compares the expected revision token (<code>git_commit_sha</code>, <code>drive_revision_id</code>, <code>http_etag</code>, <code>s3_version_id</code>, or <code>content_sha256</code>) against live storage. Any mismatch returns <code>STALE_EXTERNAL_AUTHORITY</code> and blocks the write.</p>

      <h2>Evidence claim gate</h2>
      <p>Wayslate blocks promoting a weaker claim (such as an administrative deployment report) to a stronger claim (such as active runtime verification) until direct readback evidence exists. Missing evidence layers are listed explicitly.</p>

      <h2>Behavioral replay harness</h2>
      <p><code>wayslate replay</code> executes 8 canonical adversarial cases: authority separation, stale external freshness, evidence claim gate, privacy boundary compaction, terminal safety stop handoff, silent expensive fallback block, optimistic reconcile conflict, and cross-user ACL isolation.</p>
      <div class="code-block">
        <div class="code-head"><span>SHELL</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>wayslate replay --json</code></pre>
      </div>
    `
  },

  learning: {
    group: "CORE CONCEPTS",
    title: "Self-Learning & Promotion",
    lead: "Proactive self-learning and auto-skills are on by default for easy everyday use, with opt-in promotion gates for advanced users and teams.",
    html: `
      <h2>Easy default vs. advanced promotion</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Mode</th><th>How learning applies</th><th>Who uses it</th></tr></thead>
          <tbody>
            <tr><td><strong>Default (Easy / Solo)</strong></td><td>Proactive in natural conversation (<code>SHADOW != HIDDEN</code>). The agent spots a lesson, preference, or repeated task and asks in plain language; saying &ldquo;yes&rdquo; saves it to <code>RULES</code> or <code>SKILLS</code>.</td><td>Everyday users, chat-only setups, solo workspaces.</td></tr>
            <tr><td><strong>Advanced / Team (Promotion)</strong></td><td><code>wayslate learn</code> writes to <code>learning/inbox/</code>, <code>wayslate review</code> triages inbox lessons into <code>learning/decisions/</code>, distilled patches enter <code>learning/proposals/*.patch</code>, humans apply via <code>wayslate apply</code> or PR merge, and steward review promotes reusable findings upward.</td><td>Power users, multi-user teams, shared repositories.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>The CLI promotion lifecycle (Advanced)</h2>
      <div class="code-block">
        <div class="code-head"><span>FLOW</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>Work &rarr; wayslate learn &rarr; learning/inbox/
     &rarr; review / distill &rarr; learning/proposals/*.patch
     &rarr; human approval &rarr; wayslate apply &rarr; rules/user.md or skills/
     &rarr; optional promotion &rarr; shared team repo or upstream framework
     &rarr; wayslate skills usage &rarr; retire unused skills to catalog/retired/</code></pre>
      </div>

      <h2>Active skills vs. the 99-skill catalog</h2>
      <p>Wayslate keeps <strong>35 active skills</strong> linked into your AI clients and <strong>99 inactive MIT skills</strong> in <code>catalog/</code>. Measure usage and activate or retire skills through reviewed patches:</p>
      <div class="code-block">
        <div class="code-head"><span>SHELL</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>wayslate skills list
wayslate skills list --catalog
wayslate skills usage --days 30
wayslate skills activate mattpocock/engineering/code-review --name review-checklist
wayslate apply 20261217-activate-review-checklist.patch
wayslate skills retire unused-skill</code></pre>
      </div>

      <h2>Secret scanning on lesson capture</h2>
      <p><code>wayslate learn</code> scans stdin before writing to <code>learning/inbox/</code>. Suspected tokens, API keys, or private keys fail closed with exit code <code>3</code> and line numbers.</p>
    `
  },

  "storage-overview": {
    group: "STORAGE CONNECTORS",
    title: "BYO-Storage Overview",
    lead: "Store Wayslate context, documents, spreadsheets, and rules in any backend supported by a storage connector.",
    html: `
      <div class="callout invariant">
        <div class="callout-title">ARCHITECTURAL PRINCIPLE // BYO-STORAGE</div>
        <p>Git is Wayslate&rsquo;s reference backend for code and pull requests. Personal finance on Google Drive, CAD folders on a local NAS, Obsidian vaults, Dropbox, SharePoint, Notion, Confluence, Airtable, and S3 buckets plug into the same Wayslate core.</p>
      </div>

      <h2>Six connector primitives</h2>
      <p>Every storage backend is declared with <code>contracts/storage-connector.schema.json</code> (<code>wayslate-storage-connector/v1</code>) and maps six deterministic operations:</p>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Primitive</th><th>Responsibility</th><th>Guarantee</th></tr></thead>
          <tbody>
            <tr><td><code>list(root, filter)</code></td><td>Enumerate declared surfaces within explicit bounds.</td><td>No unbounded whole-drive scans.</td></tr>
            <tr><td><code>read(locator)</code></td><td>Read Markdown or structured exports (CSV/Sheet view) with exact locator.</td><td>Citations include locator and revision token.</td></tr>
            <tr><td><code>stat_revision(locator)</code></td><td>Return backend revision token (<code>SHA</code>, <code>revisionId</code>, <code>ETag</code>, <code>sha256</code>).</td><td>Freshness gate blocks stale writes.</td></tr>
            <tr><td><code>stage_proposal(proposal)</code></td><td>Write candidate edits or lessons into a staging surface.</td><td>Live files stay untouched until approved.</td></tr>
            <tr><td><code>commit_approved(id, rev)</code></td><td>Apply a human-approved change with expected revision check and readback.</td><td><code>CLAIM_STRENGTH &lt;= EVIDENCE_STRENGTH</code>.</td></tr>
            <tr><td><code>sync_cache(dir)</code></td><td>Mirror read-only exports into <code>.wayslate-state/</code> for local FTS5 search.</td><td>Derived index stays rebuildable.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>MCP convergence and storage analogues</h2>
      <p>Many modern AI clients (OpenCode, GitHub Copilot, OpenRouter agents, web/desktop chats, IDE assistants, and local MCP hosts) support the <strong>Model Context Protocol (MCP)</strong> alongside local filesystem tools (exact transport and authentication depend on the client and connector). Wayslate uses those existing connectors instead of bundling custom cloud SDKs. Any storage works as long as it maps these six analogues:</p>

      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Wayslate Surface</th><th>Git (Reference)</th><th>Cloud Drives (Drive / Dropbox / SharePoint)</th><th>Wikis (Notion / Confluence)</th><th>Tables (Airtable)</th></tr></thead>
          <tbody>
            <tr><td><strong>Entry</strong></td><td><code>AI_BOOTSTRAP.md</code></td><td><code>AI_BOOTSTRAP.md</code> / pinned Doc</td><td>Pinned root page</td><td><code>meta</code> table</td></tr>
            <tr><td><strong>Router</strong></td><td><code>CONTEXT.toml</code></td><td>Folder index / <code>CONTEXT.toml</code></td><td>Root database / page tree</td><td>Registry table</td></tr>
            <tr><td><strong>Freshness</strong></td><td><code>git_commit_sha</code></td><td><code>drive_revision_id</code> / <code>ETag</code></td><td><code>wiki_page_version</code></td><td><code>record_modified_time</code></td></tr>
            <tr><td><strong>Staging</strong></td><td>Branch + PR / <code>proposals/</code></td><td><code>proposals/</code> folder or draft copy</td><td>Draft page (<code>Candidate</code>)</td><td><code>proposals</code> table</td></tr>
            <tr><td><strong>Human apply</strong></td><td>Merge PR / <code>wayslate apply</code></td><td>Accept or move into live file</td><td>Flip <code>Candidate &rarr; Canonical</code></td><td>Approve row to live table</td></tr>
          </tbody>
        </table>
      </div>

      <h2>Standard connector bindings</h2>
      <ul>
        <li><code>git</code>: Native <code>git</code> CLI and GitHub/GitLab MCP across any client.</li>
        <li><code>google_drive</code>: Official Drive MCP (<code>drivemcp.googleapis.com/mcp/v1</code>) or hosted/stdio Drive connectors.</li>
        <li><code>dropbox</code> and <code>sharepoint_onedrive</code>: Vendor MCP/app connectors (<code>mcp.dropbox.com/mcp</code>, SharePoint connector).</li>
        <li><code>notion</code>, <code>confluence</code>, and <code>airtable</code>: Vendor Streamable HTTP MCP endpoints (<code>mcp.notion.com/mcp</code>, <code>mcp.atlassian.com</code>, <code>mcp.airtable.com/mcp</code>).</li>
        <li><code>local_fs</code>, <code>obsidian_vault</code>, <code>nextcloud_webdav</code>, <code>s3_compatible</code>: Local filesystem tools or stdio MCP servers with SHA-256, ETag, or VersionId checks.</li>
      </ul>
    `
  },

  "storage-git": {
    group: "STORAGE CONNECTORS",
    title: "Git Backend (Reference)",
    lead: "Git storage with commit SHA provenance, patch proposals, cooperative user branches, and PR merges.",
    html: `
      <h2>When to use Git</h2>
      <p>Use the <code>git</code> backend for codebases, infrastructure repositories, and shared team documentation where line diffs, branches, and pull requests fit the workflow.</p>

      <h2>Example connector manifest</h2>
      <div class="code-block">
        <div class="code-head"><span>JSON // storage-connector.json</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>{
  "schema_version": "wayslate-storage-connector/v1",
  "connector_id": "core-git",
  "backend_type": "git",
  "domain": "software",
  "root_locator": "git@example.org:team/project.git",
  "approval_mode": "git_pr",
  "write_policy": "propose_only",
  "freshness_token_kind": "git_commit_sha",
  "capabilities": {
    "versioning": true,
    "atomic_cas": true,
    "offline_cache": true,
    "branch_review": true,
    "binary_attachments": false
  },
  "auth": { "mode": "ssh_agent" }
}</code></pre>
      </div>
    `
  },

  "storage-gdrive": {
    group: "STORAGE CONNECTORS",
    title: "Google Drive (Finance & Docs)",
    lead: "Attach Wayslate to Google Drive for personal finance, spreadsheets, receipts, and documents without Git.",
    html: `
      <h2>Personal finance on Google Drive</h2>
      <p>Monthly budgets, expense sheets, bank CSV exports, tax PDFs, and spending rules usually live in Google Drive so you can edit them from phone or desktop. With the <code>google_drive</code> connector contract, any AI reads those files through Drive MCP under Wayslate&rsquo;s rules, citations, and proposal checks.</p>

      <h2>Example finance connector manifest</h2>
      <div class="code-block">
        <div class="code-head"><span>JSON // finance-gdrive.connector.json</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>{
  "schema_version": "wayslate-storage-connector/v1",
  "connector_id": "finance-gdrive",
  "backend_type": "google_drive",
  "display_name": "Personal Finance (Google Drive)",
  "domain": "finance",
  "root_locator": "gdrive://folder/personal-finance-root",
  "local_cache_dir": "~/.wayslate/.wayslate-state/cache/finance-gdrive",
  "connector_driver": "mcp:google-drive",
  "provider_bindings": {
    "opencode": "mcp:google-drive",
    "copilot": "mcp:google-drive",
    "generic_mcp": "https://drivemcp.googleapis.com/mcp/v1"
  },
  "approval_mode": "proposal_folder",
  "write_policy": "propose_only",
  "freshness_token_kind": "drive_revision_id",
  "capabilities": {
    "versioning": true,
    "atomic_cas": false,
    "offline_cache": true,
    "branch_review": false,
    "binary_attachments": true,
    "change_feed": true
  },
  "auth": {
    "mode": "oauth_external_connector",
    "credential_ref": "keyring:wayslate/finance-gdrive"
  },
  "mounts": [
    { "surface": "bootstrap",      "path": "AI_BOOTSTRAP.md" },
    { "surface": "data_artifacts", "path": "ledgers/", "read_only": true },
    { "surface": "proposals",      "path": "proposals/" }
  ]
}</code></pre>
      </div>

      <h2>Safety without Git branches</h2>
      <ul>
        <li>OAuth tokens stay inside the external Drive MCP runtime or OS keyring (<code>oauth_external_connector</code>). Inline tokens fail schema validation and <code>wayslate doctor</code>.</li>
        <li>Before citing or staging updates against a sheet or Markdown ledger, the connector verifies Google Drive&rsquo;s current <code>revisionId</code>.</li>
        <li>Agents write suggested budget changes, category rules, or lessons into <code>proposals/</code> (or <code>PROPOSALS.md</code>) instead of mutating live spreadsheets directly.</li>
        <li>Read-only CSV and Markdown exports can mirror into <code>.wayslate-state/cache/</code> so <code>wayslate ask</code> answers finance queries offline with file and revision citations.</li>
      </ul>

      <h2>Runnable synthetic example</h2>
      <p>Inspect <code>examples/personal-gdrive/</code> for a complete non-Git workspace with the 5 starter files, a self-contained <code>Tasks/2026-q4-tax-prep/</code> folder, and a validated <code>storage-connector.json</code>:</p>
      <div class="code-block">
        <div class="code-head"><span>SHELL</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>wayslate doctor examples/personal-gdrive
wayslate slice examples/personal-gdrive/CONTEXT.md --outline</code></pre>
      </div>
    `
  },

  "storage-local": {
    group: "STORAGE CONNECTORS",
    title: "Local Folders, NAS & S3",
    lead: "Run Wayslate over plain local directories, Obsidian vaults, CAD studios, Nextcloud/WebDAV, or versioned S3 buckets.",
    html: `
      <h2>Local folder or Obsidian vault</h2>
      <p>Single-user writing folders, CAD studio trees, and Obsidian vaults use <code>local_fs</code> or <code>obsidian_vault</code> with <code>auth.mode: "none"</code>, <code>freshness_token_kind: "mtime_and_sha256"</code>, and <code>approval_mode: "human_diff_review"</code>.</p>
      <div class="code-block">
        <div class="code-head"><span>JSON // studio-local.connector.json</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>{
  "schema_version": "wayslate-storage-connector/v1",
  "connector_id": "studio-local",
  "backend_type": "local_fs",
  "domain": "architecture",
  "root_locator": "~/Documents/studio-context",
  "approval_mode": "human_diff_review",
  "freshness_token_kind": "mtime_and_sha256",
  "capabilities": {
    "versioning": false,
    "atomic_cas": false,
    "offline_cache": true,
    "branch_review": false,
    "binary_attachments": true
  },
  "auth": { "mode": "none" }
}</code></pre>
      </div>

      <h2>Nextcloud, WebDAV, and S3</h2>
      <p>Self-hosted NAS setups (Nextcloud/WebDAV) use <code>http_etag</code> freshness with <code>versioned_snapshot</code> approval. Object stores (AWS S3, MinIO, Cloudflare R2) use <code>s3_version_id</code> with immutable proposal receipts.</p>
    `
  },

  knowledge: {
    group: "MODULES & ARCHITECTURE",
    title: "Cited Retrieval (wayslate ask)",
    lead: "Local SQLite FTS5 / BM25 index that builds visibility-filtered context packs with exact file citations.",
    html: `
      <h2>Disposable derived index (F-038)</h2>
      <p><code>modules/knowledge/</code> builds a local SQLite FTS5 index (with a stdlib BM25 fallback) under <code>.wayslate-state/</code>. Your storage remains the source of truth: delete the database at any time and rebuild it from disk.</p>

      <div class="code-block">
        <div class="code-head"><span>SHELL</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>wayslate index build
wayslate index status
wayslate ask "How are lessons promoted into user rules?"
wayslate ask --check answer.md</code></pre>
      </div>

      <h2>Visibility and staleness checks</h2>
      <ul>
        <li>Private sources are excluded from shared context packs.</li>
        <li>Every returned chunk reports <code>CURRENT</code> or <code>STALE</code> against live file hashes.</li>
        <li><code>wayslate ask --check</code> checks whether a draft answer cites retrieved evidence instead of unverified assumptions.</li>
      </ul>
    `
  },

  "gen11-compiler": {
    group: "MODULES & ARCHITECTURE",
    title: "Gen11 Context Compiler",
    lead: "Adaptive context compilation (#46) and Context Epoch tracking (#33) sized for 27B local models up to cloud models.",
    html: `
      <h2>Budgeted compilation</h2>
      <p><code>tools/context_compiler.py</code> (specified in <code>core/CONTEXT_COMPILER.md</code>) compiles task-scoped bundles inside a declared byte budget while keeping exact SHAs and reversible file locators intact.</p>

      <h2>Context Epochs</h2>
      <p><code>tools/context_epoch.py</code> stamps active WorkContext snapshots with an incrementing semantic epoch. Subagent outputs or old chat summaries from an earlier epoch are flagged before they can overwrite newer decisions.</p>
    `
  },

  "team-mode": {
    group: "MODULES & ARCHITECTURE",
    title: "Team Cooperative Mode",
    lead: "Multi-user, multi-task coordination without central seat servers: separated authority surfaces, one persistent branch per human, self-contained task capsules, and human-approved merges.",
    html: `
      <h2>Four separated authority surfaces</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Surface</th><th>Layout</th><th>Rule</th></tr></thead>
          <tbody>
            <tr><td><strong>Shared accepted truth</strong></td><td><code>system/</code> + <code>general/</code> (or shared <code>RULES</code> + <code>CONTEXT</code>)</td><td>Team rules and accepted reusable knowledge; updated only via human review (PR/MR or steward gate).</td></tr>
            <tr><td><strong>Shared task continuity</strong></td><td><code>tasks/&lt;id&gt;/</code> (<code>current.md</code>, <code>evidence/</code>, <code>history/</code>, <code>candidates/</code>)</td><td>Self-contained per-task capsule with one named owner. Generated indexes are navigation only, never authority.</td></tr>
            <tr><td><strong>Bounded shared evidence</strong></td><td><code>reference/</code></td><td>Catalogs, snapshots, and backlogs. Never overrides live source or deployed runtime.</td></tr>
            <tr><td><strong>Owner-private state</strong></td><td>Separate private repo or folder (<code>modules/private-state/</code>)</td><td>Personal agenda, device setup, and private receipts. Never required to read shared context and never a competing technical authority.</td></tr>
          </tbody>
        </table>
      </div>

      <div class="code-block">
        <div class="code-head"><span>MULTI-USER INVARIANTS</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>TASK FINDING != GENERAL KNOWLEDGE
PRIVATE NOTE != SHARED TECHNICAL AUTHORITY
REFERENCE != CANONICAL TRUTH
GIT / STORAGE ACCESS != RUNTIME AUTHORIZATION</code></pre>
      </div>

      <h2>Cooperative workflow</h2>
      <p><code>modules/team/</code> coordinates shared work using native Git or connector identities (no central seat server required):</p>
      <ul>
        <li>Each contributor works on their persistent <code>user/&lt;login&gt;</code> branch, enforced by <code>cooperative_branch_guard.py</code>. Their agents act inside that contributor&rsquo;s branch and task scope.</li>
        <li><code>single_checkout.py</code> blocks overlapping concurrent writes on the same working tree.</li>
        <li><code>modules/team/tools/pre_push_check.py</code> checks privacy, lint, and hygiene before push and records structured receipts.</li>
        <li>Reusable task findings land in <code>tasks/&lt;id&gt;/candidates/</code> (or <code>learning/inbox/</code>) and promote to shared guidance only after human review.</li>
        <li>Designated maintainers integrate changes through draft PRs or MRs after verifying exact head and base SHAs. Agents never merge protected branches.</li>
      </ul>

      <h2>Verify real cross-user isolation</h2>
      <div class="callout invariant">
        <div class="callout-title">SECURITY REALITY CHECK</div>
        <p>A protected branch or green CI alone does not prove cross-user isolation. Verify provider ACLs and branch permissions using a second non-owner identity before enabling shared multi-user writes, and keep runtime/production credentials independent of context storage permissions.</p>
      </div>

      <h2>Steward review, diagnostics, and handoffs</h2>
      <p><code>wayslate doctor .</code> automatically detects <code>.git/wayslate-team.toml</code> and verifies installed cooperative hooks, contributor branch prefix, and stray extra Git worktrees. <code>wayslate review</code> triages nominated learning candidates with signed steward decisions, and <code>wayslate handoff-check</code> verifies four-part blocker handoff manifests (<code>F-036</code>) before delegating work to another machine or contributor.</p>
      <p>Try the runnable multi-task example under <code>examples/team/</code> (<code>tasks/invoice-idempotency/</code> and <code>tasks/webhook-backoff/</code>):</p>
      <div class="code-block">
        <div class="code-head"><span>SHELL</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>wayslate route --root examples/team --query "invoice-idempotency"
wayslate doctor examples/team</code></pre>
      </div>
    `
  },

  privacy: {
    group: "MODULES & ARCHITECTURE",
    title: "Private State & Privacy Projection",
    lead: "Keep personal state isolated from shared roots and redact sensitive locators while preserving cryptographic hashes.",
    html: `
      <h2>Optional private-state adapter</h2>
      <p><code>modules/private-state/</code> adds an optional adapter (<code>seat-context.schema.json</code>) with optimistic concurrency reconciliation (<code>F-021</code>) and cross-user ACL isolation (<code>F-022</code>). Shared work never reads another contributor&rsquo;s private state.</p>

      <h2>Provenance-preserving privacy projection (#18)</h2>
      <p>When exporting evidence from private environments to shared repositories, <code>wayslate privacy-check</code> preserves commit SHAs and content hashes while aliasing hostnames, paths, and credentials:</p>
      <div class="code-block">
        <div class="code-head"><span>SHELL</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>wayslate privacy-check --input evidence.json --policy projection-policy.json</code></pre>
      </div>
    `
  },

  i18n: {
    group: "MODULES & ARCHITECTURE",
    title: "Multi-Language (Auto-Detect)",
    lead: "Global English core rules, automatic language detection for every human, and untouched workspace languages.",
    html: `
      <h2>How language detection works</h2>
      <ul>
        <li><strong>Global core in English:</strong> Generic framework rules, schemas, skills, CLI help, and inter-agent briefs stay in English so every user worldwide shares one portable core.</li>
        <li><strong>Automatic detection by default (<code>auto</code>):</strong> Write in Spanish and Wayslate detects Spanish and works in Spanish. Write in Chinese (<code>中文</code>) and it detects Chinese and works in Chinese. No manual configuration is required.</li>
        <li><strong>Optional explicit pin:</strong> If you prefer a fixed language regardless of input, set any BCP 47 tag (such as <code>es</code>, <code>zh-CN</code>, <code>ja</code>, <code>fr</code>, or <code>en</code>) in <code>config/humans.toml</code>.</li>
      </ul>
      <div class="code-block">
        <div class="code-head"><span>TOML // ~/.wayslate/config/humans.toml</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>[default]
language = "auto"

# Optional per-user override (omit to keep auto-detection)
[humans.alex]
name = "Alex"
language = "auto"</code></pre>
      </div>
    `
  },

  "cli-reference": {
    group: "REFERENCE",
    title: "CLI & MCP Reference",
    lead: "32 top-level commands, including the gov group and upgrade.",
    html: `
      <h2>Daily &amp; MCP commands</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Command</th><th>Purpose</th></tr></thead>
          <tbody>
            <tr><td><code>wayslate start [REPO]</code></td><td>Guided one-command setup for a new user and project or folder.</td></tr>
            <tr><td><code>wayslate ask QUERY</code></td><td>Assemble a cited context pack from indexed sources (or <code>--check FILE</code>).</td></tr>
            <tr><td><code>wayslate learn SLUG</code></td><td>Save a verified Markdown lesson from stdin (secret-checked).</td></tr>
            <tr><td><code>wayslate check [REPO]</code></td><td>Unified read-only check: manifest, routing, lint, and semantic doctor.</td></tr>
            <tr><td><code>wayslate mcp [--http HOST:PORT]</code></td><td>Stdlib MCP server (stdio or Streamable HTTP with <code>--token-env</code>) exposing deterministic tools and canonical resources to any MCP client.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>Home, skills, and rule governance</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Command</th><th>Purpose</th></tr></thead>
          <tbody>
            <tr><td><code>wayslate init-home</code></td><td>Create <code>$WAYSLATE_HOME</code> layout and seed core rules, user rules, skills, and catalog.</td></tr>
            <tr><td><code>wayslate init REPO</code></td><td>Attach <code>AI_BOOTSTRAP.md</code>, provider adapters, and <code>CONTEXT.toml</code> to a project.</td></tr>
            <tr><td><code>wayslate upgrade</code></td><td>Refresh managed content. Preview changes with <code>--dry-run</code>.</td></tr>
            <tr><td><code>wayslate gov COMMAND</code></td><td>Run a governance command such as <code>gov replay</code>.</td></tr>
            <tr><td><code>wayslate sync</code></td><td>Symlink active skills into configured AI providers (supports <code>--dry-run</code>).</td></tr>
            <tr><td><code>wayslate apply PATCH</code></td><td>Verify and apply a reviewed proposal. Non-interactive runs require <code>--yes</code>.</td></tr>
            <tr><td><code>wayslate skills ...</code></td><td><code>list</code>, <code>usage</code>, <code>activate</code>, and <code>retire</code> active vs. catalog skills.</td></tr>
            <tr><td><code>wayslate lang</code></td><td>Resolve active human&rsquo;s language preference from <code>config/humans.toml</code>.</td></tr>
            <tr><td><code>wayslate goal ...</code></td><td><code>set</code>, <code>check</code>, <code>status</code>, <code>clear</code>, and <code>stop-hook</code> for verified task completion.</td></tr>
            <tr><td><code>wayslate route-log ...</code></td><td><code>log</code> and <code>summary</code> to audit model routing effectiveness over time.</td></tr>
            <tr><td><code>wayslate index ...</code></td><td><code>build</code> and <code>status</code> for the rebuildable local FTS5/BM25 knowledge index.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>Diagnostics, routing, onboarding, and lifecycle</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Command</th><th>Purpose</th></tr></thead>
          <tbody>
            <tr><td><code>wayslate onboard</code></td><td>Resumable multi-stage onboarding emitting <code>deployment-v2</code> and L0&ndash;L4 blueprints.</td></tr>
            <tr><td><code>wayslate preflight</code></td><td>Topology-aware readiness check (<code>INDIVIDUAL_WORK</code> / <code>GIT_REVIEWED_TEAM</code>).</td></tr>
            <tr><td><code>wayslate route</code></td><td>Deterministic <code>CONTEXT.toml</code> project, <code>[[topics]]</code>, <code>[[specialists]]</code>, and task routing (exit 3 on unknown or ambiguous).</td></tr>
            <tr><td><code>wayslate where</code></td><td>Read-only host/environment awareness using optional user-configured <code>hosts.toml</code> probes (no hardcoded hosts or shell commands).</td></tr>
            <tr><td><code>wayslate fleet</code></td><td>Read-only multi-repo dashboard, disk coverage <code>--check</code>, and drift status (<code>FETCH != PULL</code>).</td></tr>
            <tr><td><code>wayslate team-status</code></td><td>Compare local <code>user/*</code> branches against <code>main</code> and verify monotonic per-user receipts (supports <code>{user}</code> placeholder).</td></tr>
            <tr><td><code>wayslate slice</code></td><td>Deterministic Markdown outline and exact literal section/line extraction with fail-closed <code>--max-bytes</code>.</td></tr>
            <tr><td><code>wayslate doctor</code></td><td>Read-only semantic doctor (links, duplicates, storage connectors, team state, <code>--home</code> health, UTF-8/LF).</td></tr>
            <tr><td><code>wayslate discover</code></td><td>Bounded approved-root discovery emitting enrollment candidates only.</td></tr>
            <tr><td><code>wayslate privacy-check</code></td><td>Provenance-preserving privacy projection and redaction check.</td></tr>
            <tr><td><code>wayslate plan</code></td><td>Lowest-sufficient execution plan and worker provenance without mandatory SeatContext.</td></tr>
            <tr><td><code>wayslate handoff-check</code></td><td>Four-part active blocker handoff preflight verification.</td></tr>
            <tr><td><code>wayslate review ...</code></td><td>Steward review triage (<code>list</code>, <code>nominate</code>, <code>decide</code>, <code>history</code>).</td></tr>
            <tr><td><code>wayslate thread ...</code></td><td>Project-bound task thread lifecycle (<code>start</code>, <code>pause</code>, <code>resume</code>, <code>fork</code>, <code>join</code>, <code>block</code>).</td></tr>
            <tr><td><code>wayslate clean</code></td><td>Explicit exact-file ephemeral workspace cleanup (<code>--plan</code> / <code>--apply</code>).</td></tr>
            <tr><td><code>wayslate replay</code></td><td>Behavioral replay harness across all 8 canonical safety invariants.</td></tr>
          </tbody>
        </table>
      </div>
    `
  },

  configuration: {
    group: "REFERENCE",
    title: "Configuration Files",
    lead: "Declarative TOML and JSON files kept human-readable and versionable.",
    html: `
      <h2>CONTEXT.toml (project routing)</h2>
      <div class="code-block">
        <div class="code-head"><span>TOML // CONTEXT.toml</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>[projects.my-project]
name = "My Project"
owner = "Sam"
language = "auto"
entry = ["AI_BOOTSTRAP.md", "context.md"]
keywords = ["core", "rules", "setup"]</code></pre>
      </div>

      <h2>providers.toml (AI client skill mounts)</h2>
      <div class="code-block">
        <div class="code-head"><span>TOML // ~/.wayslate/config/providers.toml</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code># Built-in defaults (override or disable any entry)
[providers.claude]
skills_dir = "~/.claude/skills"
session_log_dirs = ["~/.claude/projects"]

[providers.codex]
skills_dir = "~/.codex/skills"
session_log_dirs = ["~/.codex/sessions"]

[providers.gemini]
skills_dir = "~/.gemini/antigravity-cli/skills"

# Add any other client (OpenCode, Copilot, local MCP host)
[providers.opencode]
skills_dir = "~/.config/opencode/skills"</code></pre>
      </div>
    `
  },

  schemas: {
    group: "REFERENCE",
    title: "JSON Schemas & Contracts",
    lead: "20 JSON Schema contracts in contracts/ governing deployments, storage connectors, work context, and execution.",
    html: `
      <h2>Primary schemas</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Schema</th><th>Purpose</th></tr></thead>
          <tbody>
            <tr><td><code>contracts/storage-connector.schema.json</code></td><td>BYO-Storage backend declaration (Git, Google Drive, Dropbox, SharePoint, Notion, Confluence, Airtable, local folder, WebDAV, S3).</td></tr>
            <tr><td><code>contracts/deployment-v2.schema.json</code></td><td>Manifest-first deployment topology, language preference, and declared surfaces.</td></tr>
            <tr><td><code>contracts/work-context.schema.json</code></td><td>Canonical task truth with semantic <code>epoch</code>, decisions, blockers, and freshness.</td></tr>
            <tr><td><code>contracts/execution-policy.schema.json</code></td><td>Lowest-sufficient execution layer routing and silent escalation prevention.</td></tr>
            <tr><td><code>contracts/execution-handoff.schema.json</code></td><td>Four-part blocker handoff contract across machines or agents.</td></tr>
            <tr><td><code>contracts/learning-candidate.schema.json</code></td><td>Governed learning proposals staged before human review.</td></tr>
            <tr><td><code>contracts/steward-decision.schema.json</code></td><td>Signed human steward accept/reject receipts.</td></tr>
            <tr><td><code>contracts/replay-case.schema.json</code></td><td>Deterministic adversarial replay fixtures.</td></tr>
          </tbody>
        </table>
      </div>
    `
  },

  brand: {
    group: "REFERENCE",
    title: "Brand & Visual Identity",
    lead: "Pure monochrome marks pairing classical serif typography with sharp editorial geometry.",
    html: `
      <h2>Name, etymology, and motto</h2>
      <ul>
        <li><strong>Name:</strong> <strong>WAYSLATE</strong> (pronounced <em>AWK-ten</em>), from Latin <em>auctus / augere</em> (&ldquo;to make grow&rdquo;).</li>
        <li><strong>Motto:</strong> <code>TUA SCIENTIA &middot; TUAE LEGES &middot; QUAVIS MENTE</code> (<em>Your knowledge &middot; Your laws &middot; With any mind</em>).</li>
        <li><strong>Color rule:</strong> Core marks stay pure monochrome (<code>#FFFFFF</code> on <code>#000000</code>, or <code>#000000</code> on <code>#FFFFFF</code>) with no gradients, drop shadows, or accent fills inside the artwork.</li>
      </ul>

      <h2>Two-mark system</h2>
      <div class="brand-grid">
        <div class="brand-box on-dark">
          <img src="assets/brand/wayslate-wordmark-white-transparent.png" alt="Wayslate Primary Wordmark (dark)">
          <span>PRIMARY WORDMARK // DARK</span>
        </div>
        <div class="brand-box on-light">
          <img src="assets/brand/wayslate-wordmark-black-transparent.png" alt="Wayslate Primary Wordmark (light)">
          <span>PRIMARY WORDMARK // LIGHT</span>
        </div>
        <div class="brand-box on-dark">
          <img src="assets/brand/wayslate-emblem-white-transparent.png" alt="Wayslate Institutional Emblem (dark)">
          <span>INSTITUTIONAL EMBLEM // DARK</span>
        </div>
        <div class="brand-box on-light">
          <img src="assets/brand/wayslate-emblem-black-transparent.png" alt="Wayslate Institutional Emblem (light)">
          <span>INSTITUTIONAL EMBLEM // LIGHT</span>
        </div>
      </div>

      <h2>Usage</h2>
      <ul>
        <li>Use the <strong>Primary Wordmark</strong> (condensed uppercase with diagonal branching cut) for repository headers, documentation banners, and landing hero sections.</li>
        <li>Use the <strong>Institutional Emblem</strong> (bold serif with asymmetric half-laurel and crosshair arc) for square avatars, package icons, badges, and footer seals.</li>
      </ul>
    `
  }
};
