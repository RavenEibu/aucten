/* ============================================================================
   WAYSLATE DOCUMENTATION CORPUS
   Grounded in Wayslate 0.16.1 (CLI, MCP server, wayslate.pyz) + BYO-Storage Connectors.
   ============================================================================ */

window.WAYSLATE_DOCS_NAV = [
  {
    group: "GETTING STARTED",
    items: [
      { id: "start-with-ai", title: "Get started in a chat" },
      { id: "about", title: "About & Origin" },
      { id: "quickstart", title: "CLI Quickstart (1 Minute)" },
      { id: "installation", title: "Installation & Home Layout" },
      { id: "examples", title: "Example Workspaces & Templates" }
    ]
  },
  {
    group: "CORE CONCEPTS",
    items: [
      { id: "proactive-loop", title: "Per-Turn Loop & Auto-Skills" },
      { id: "execution-modes", title: "Execution Modes & Privacy" },
      { id: "core-rules", title: "Core Rules vs. User Rules" },
      { id: "routing", title: "Deterministic Routing" },
      { id: "gates", title: "Authority, Evidence & Gates" },
      { id: "learning", title: "Self-Learning & Promotion" }
    ]
  },
  {
    group: "SKILLS SYSTEM",
    items: [
      { id: "skills-overview", title: "How Skills Work" },
      { id: "skills-active", title: "Active Skills Guide (35)" },
      { id: "skills-catalog", title: "Inactive MIT Catalog (99)" }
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
      { id: "gen11-compiler", title: "Gen11 Compiler & Slicing" },
      { id: "team-mode", title: "Team Cooperative Mode" },
      { id: "privacy", title: "Private State & Privacy" },
      { id: "threads-handoffs", title: "Threads, Handoffs & Replay" },
      { id: "fleet-rollout", title: "Host Awareness, Fleet & Rollout" },
      { id: "i18n", title: "Multi-Language (i18n)" }
    ]
  },
  {
    group: "REFERENCE",
    items: [
      { id: "cli-reference", title: "CLI Command Reference (33)" },
      { id: "mcp-integration", title: "MCP Server & AI Clients" },
      { id: "tools-reference", title: "Deterministic Tools & Guards" },
      { id: "configuration", title: "Configuration Files" },
      { id: "schemas", title: "JSON Schemas & Contracts (24)" },
      { id: "brand", title: "Brand & Visual Identity" }
    ]
  }
];

window.WAYSLATE_DOCS_PAGES = {
  "start-with-ai": {
    group: "GETTING STARTED",
    title: "Get started in a chat",
    lead: "Give your AI a folder for project rules, decisions and next steps. You can pick up the work in a different chat without copying the conversation.",
    html: `
      <h2 data-slug="step-1-paste-the-general-purpose-5-url-prompt-in-your-language">1. Paste the setup prompt</h2>
      <p>Choose a chat that can open the five public links below. They point to Wayslate’s instructions and list of skills. You can start without installing anything.</p>
      <div class="setup-prompt"></div>

      <h2 data-slug="step-2-full-framework-read-minimal-questions">2. Choose where to save your work</h2>
      <p>Tell the assistant your project’s name and where to keep the files. Give it access to that folder or share the files manually. If it can’t write to the folder, save the suggested changes yourself.</p>

      <h2 data-slug="step-3-the-ai-creates-5-populated-native-items-no-empty-stubs">3. Check your workspace</h2>
      <p>Look for these five items in your folder. Depending on your storage, they may be files, pages or folders.</p>
      <ul>
        <li><code>AI_BOOTSTRAP</code> tells the next assistant where to begin.</li>
        <li><code>RULES</code> holds the preferences you’ve approved.</li>
        <li><code>CONTEXT</code> records decisions, open questions and next steps.</li>
        <li><code>SKILLS</code> describes how to repeat a task.</li>
        <li><code>PROPOSALS</code> keeps suggested changes for your review.</li>
      </ul>

      <h2 data-slug="step-4-continue-from-any-chat-or-ai-later">4. Resume in a new chat</h2>
      <p>Share the same workspace with the assistant you choose. Try asking it to pick up the project.</p>
      <div class="code-block prompt-block">
        <div class="code-head"><span>Resume work</span><button class="copy-mini" data-copy aria-live="polite">Copy prompt</button></div>
        <pre><code>Read AI_BOOTSTRAP in my project folder and follow its instructions. What did we decide last time, and what should we do next?</code></pre>
      </div>

      <h2>Growing to multiple tasks and teammates</h2>
      <ul>
        <li>Keep separate notes for each task and link the active ones from <code>CONTEXT</code>.</li>
        <li>Keep personal notes separate from shared files. Ask your team to review changes to shared rules before adopting them. See the <a href="#team-mode">team guide</a>.</li>
      </ul>

      <h2 data-slug="when-you-want-more-optional">Optional tools</h2>
      <p>For offline search and checks, use the <a href="#quickstart">command-line tools</a>, the portable <code>wayslate.pyz</code> file or an MCP client with the same workspace.</p>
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

      <h2>The 5-level discovery ladder</h2>
      <p>Specified in <code>core/DISCOVERY_ROUTING.md</code>, Wayslate follows <code>ROUTE BEFORE SEARCH &rarr; KNOWN ROUTE BEFORE DISCOVERY &rarr; NARROW BEFORE BROAD &rarr; RUNTIME LAST</code>:</p>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Level</th><th>Scope</th><th>Stop Condition</th></tr></thead>
          <tbody>
            <tr><td><strong>Level 0</strong></td><td>Fact already grounded in current context</td><td>Identity and authority are already proven.</td></tr>
            <tr><td><strong>Level 1</strong></td><td>Exact registered document, route, or index</td><td><code>CONTEXT.toml</code> route answers the question.</td></tr>
            <tr><td><strong>Level 2</strong></td><td>Exact-key search inside the owning surface</td><td>Symbol, config key, or exact ID found.</td></tr>
            <tr><td><strong>Level 3</strong></td><td>Narrow structural discovery</td><td>Directory, include chain, or config relation resolved.</td></tr>
            <tr><td><strong>Level 4</strong></td><td>Bounded read-only runtime/source corroboration</td><td>Used only when static source cannot answer runtime state.</td></tr>
            <tr><td><strong>Level 5</strong></td><td>Broad discovery</td><td>Last resort when Levels 0-4 cannot resolve the question.</td></tr>
          </tbody>
        </table>
      </div>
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

      <h2>Freshness gate &amp; freshness classes</h2>
      <p>Before applying a change or declaring current state, Wayslate compares the expected revision token (<code>git_commit_sha</code>, <code>drive_revision_id</code>, <code>http_etag</code>, <code>s3_version_id</code>, or <code>content_sha256</code>) against live storage. Any mismatch returns <code>STALE_EXTERNAL_AUTHORITY</code> and blocks the write. Durable facts are tagged into four freshness classes:</p>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Class</th><th>Examples</th><th>Verification Rule</th></tr></thead>
          <tbody>
            <tr><td><code>STABLE</code></td><td>Standing rules, architecture contracts, JSON schemas</td><td>Valid until explicitly superseded.</td></tr>
            <tr><td><code>REVISION_BOUND</code></td><td>Code behavior, docs, index chunks</td><td>Bound to exact commit SHA or <code>@worktree-&lt;sha256&gt;</code>.</td></tr>
            <tr><td><code>RUNTIME_SNAPSHOT</code></td><td>Process state, deployment version, service health</td><td>Valid only for the observed timestamp and host.</td></tr>
            <tr><td><code>VOLATILE</code></td><td>Mutable queues, live balances, external APIs</td><td>Fails closed without a current identity-bound observation.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>Evidence claim gate &amp; factual domain separation</h2>
      <p>Wayslate enforces strict separation across six factual domains: <code>REQUIREMENT != SOURCE != GIT_BRANCH != DEPLOYMENT != ACTIVE_RUNTIME != OBSERVED_EFFECT</code>. It blocks promoting a weaker claim (such as an administrative deployment report) to a stronger claim (such as active runtime verification) until direct readback evidence exists. Missing evidence layers are listed explicitly. See <a class="inline-link" href="#threads-handoffs">Threads, Handoffs &amp; Replay</a> for all 8 replay invariants.</p>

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
    lead: "Git storage with commit SHA provenance, companion vs. inline layouts, patch proposals, cooperative user branches, and human PR merges.",
    html: `
      <h2>When to use Git</h2>
      <p>Use the <code>git</code> backend for software repositories, infrastructure-as-code, technical specs, and multi-user team documentation where line-by-line diffs, branches, hooks, and pull requests fit naturally.</p>

      <h2>Companion vs. Inline layout</h2>
      <p>When you run <code>wayslate start ~/my-repo</code> on a code repository (detected via <code>src/</code>, <code>package.json</code>, <code>pyproject.toml</code>, <code>Cargo.toml</code>, <code>go.mod</code>, etc.), Wayslate offers two layouts:</p>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Layout</th><th>Structure</th><th>Best for</th></tr></thead>
          <tbody>
            <tr><td><strong>Companion (default for code)</strong></td><td>Separate <code>&lt;project&gt;-context</code> repository linked via <code>[[sources]]</code> in <code>CONTEXT.toml</code>.</td><td>Keeping application Git history clean while evolving decisions, tasks, and notes freely.</td></tr>
            <tr><td><strong>Inline (default for non-code)</strong></td><td><code>AI_BOOTSTRAP.md</code>, thin adapters (<code>AGENTS.md</code>, <code>CLAUDE.md</code>, <code>GEMINI.md</code>), <code>CONTEXT.toml</code>, and <code>context.md</code> inside the same repo.</td><td>Personal repos, docs-only repos, or teams that want context versioned atomically with code.</td></tr>
          </tbody>
        </table>
      </div>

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

      <h2>Git safety &amp; team workflow</h2>
      <ul>
        <li><strong>Thin provider adapters:</strong> <code>AGENTS.md</code>, <code>CLAUDE.md</code>, and <code>GEMINI.md</code> each contain one line pointing to <code>AI_BOOTSTRAP.md</code> so rules never duplicate or drift across providers.</li>
        <li><strong>Revision-bound citations:</strong> Committed files cite <code>repo:path:L4-L6@&lt;commit&gt;</code>; dirty or untracked files cite <code>@worktree-&lt;sha256&gt;</code> so stale reads fail closed.</li>
        <li><strong>Cooperative branches:</strong> In team mode, each contributor works on <code>user/&lt;login&gt;</code> guarded by <code>modules/team/tools/cooperative_branch_guard.py</code> and clone-local hooks. See <a class="inline-link" href="#team-mode">Team Cooperative Mode</a>.</li>
      </ul>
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
    lead: "Run Wayslate over plain local directories, Obsidian vaults, CAD studios, Nextcloud/WebDAV, or versioned S3 buckets without Git.",
    html: `
      <h2>Choosing a non-Git storage backend</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Backend Type</th><th>Freshness Token</th><th>Approval Mode</th><th>Best For</th></tr></thead>
          <tbody>
            <tr><td><code>local_fs</code> / <code>obsidian_vault</code></td><td><code>mtime_and_sha256</code></td><td><code>human_diff_review</code></td><td>Local writing folders, Obsidian vaults, CAD/architecture studios, air-gapped hosts.</td></tr>
            <tr><td><code>nextcloud_webdav</code></td><td><code>http_etag</code></td><td><code>versioned_snapshot</code></td><td>Self-hosted NAS or family/team Nextcloud servers.</td></tr>
            <tr><td><code>s3_compatible</code></td><td><code>s3_version_id</code></td><td><code>proposal_folder</code></td><td>AWS S3, MinIO, or Cloudflare R2 buckets with object versioning enabled.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>Example: Local folder or Obsidian vault</h2>
      <p>Single-user folders and Obsidian vaults need zero authentication (<code>auth.mode: "none"</code>). Wayslate hashes file bytes with SHA-256 so stale reads are still detected without Git:</p>
      <div class="code-block">
        <div class="code-head"><span>JSON // studio-local.connector.json</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>{
  "schema_version": "wayslate-storage-connector/v1",
  "connector_id": "studio-local",
  "backend_type": "local_fs",
  "domain": "architecture",
  "root_locator": "~/Documents/studio-context",
  "approval_mode": "human_diff_review",
  "write_policy": "propose_only",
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

      <h2>Validating any connector manifest</h2>
      <div class="code-block">
        <div class="code-head"><span>SHELL</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>python3 tools/storage_connector.py studio-local.connector.json
wayslate doctor ~/Documents/studio-context</code></pre>
      </div>
      <p><strong>Security note:</strong> Never embed passwords, WebDAV tokens, or S3 secret keys inside <code>storage-connector.json</code>. Reference an OS keyring entry or environment variable via <code>auth.credential_ref</code>; inline secrets fail <code>wayslate doctor</code> automatically.</p>
    `
  },

  knowledge: {
    group: "MODULES & ARCHITECTURE",
    title: "Cited Retrieval (wayslate ask)",
    lead: "Local SQLite FTS5 / BM25 index that builds visibility-filtered, byte-budgeted context packs with exact file citations and zero external model calls.",
    html: `
      <h2>1. Configure source roots (<code>knowledge.toml</code>)</h2>
      <p>Run <code>wayslate init-home</code> and edit <code>$WAYSLATE_HOME/config/knowledge.toml</code>. Give each repository a stable name for citations and declare its visibility policy (<code>shared</code> vs. <code>private</code>):</p>
      <div class="code-block">
        <div class="code-head"><span>TOML // ~/.wayslate/config/knowledge.toml</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>[roots.manual]
path = "../manual"
visibility = "shared"
include = ["*.md", "specs/*.txt"]
exclude = ["drafts/*"]

[roots.notes]
path = "../notes"
visibility = "private"
owner = "seat-a"</code></pre>
      </div>
      <p>Wayslate takes identity from the OS login running the CLI (session display names and model prompts cannot grant access). The built-in private root automatically indexes <code>skills/</code>, <code>learning/applied/</code>, and <code>library.md</code> under <code>$WAYSLATE_HOME</code>.</p>

      <h2>2. Build, query, and check answers</h2>
      <div class="code-block">
        <div class="code-head"><span>SHELL // Complete retrieval workflow</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code># Build or incrementally refresh the disposable SQLite FTS5 index
wayslate index build
wayslate index stats
wayslate index update

# Assemble a byte-budgeted context pack (text or JSON, 100% offline)
wayslate ask "How are references checked?" --budget 4096
wayslate ask "How are references checked?" --shared --json &gt; pack.json

# Verify that an answer's citations match the latest pack receipt and are not STALE
wayslate ask --shared --check answer.txt

# Record a retrieval miss into the secret-filtered learning inbox
wayslate ask --feedback miss "Where are the reference rules?"</code></pre>
      </div>

      <h2>3. How chunking, ranking, and 1-hop expansion work</h2>
      <ul>
        <li><strong>Disposable index:</strong> Stored in gitignored <code>.wayslate-state/index.sqlite</code>. Delete it anytime and run <code>wayslate index build</code> to reconstruct it atomically.</li>
        <li><strong>Chunking rules:</strong> Hidden paths, symlinks, binary files, and files over 2,000,000 bytes are skipped. Headings and blank lines delimit chunks; each chunk carries a 1-based line range, mtime, base Git commit, visibility, and evidence class.</li>
        <li><strong>Ranker &amp; 1-hop graph expansion:</strong> Uses SQLite FTS5 BM25 (with a stdlib Python BM25 fallback). Restricted searches build a temporary visible FTS corpus so private term frequencies never leak into shared rankings. For up to 20 lexical hits, expansion follows explicit outgoing Markdown links, file paths, and line citations by one hop (<code>relation: EXPLICIT</code>).</li>
        <li><strong>Byte budget:</strong> Charges 1 unit per UTF-8 byte of each serialized chunk (including citation and provenance), working deterministically without a model tokenizer.</li>
      </ul>

      <h2>4. Citations, staleness, and answer checking</h2>
      <p>Committed files produce citations like <code>manual:guide.md:L4-L6@&lt;commit&gt;</code>. Dirty, untracked, or non-Git files use <code>@worktree-&lt;sha256&gt;</code>. If a file changes on disk or its base commit becomes unreachable, the chunk is marked <code>STALE</code>. When checking an answer with <code>--check</code>, write one claim per sentence with its exact citation in square brackets before the period, or <code>UNKNOWN</code> alone when evidence is insufficient.</p>
    `
  },

  "gen11-compiler": {
    group: "MODULES & ARCHITECTURE",
    title: "Gen11 Compiler & Slicing",
    lead: "Pure, non-authorizing adaptive context compiler (tools/context_compiler.py), Context Epochs, and deterministic Markdown slicing (wayslate slice) built for 27B local models up to cloud models.",
    html: `
      <h2>1. Gen11 Adaptive Context Compiler (<code>tools/context_compiler.py</code>)</h2>
      <p>Specified in <code>core/CONTEXT_COMPILER.md</code>, the Gen11 Context Compiler is a pure, side-effect-free context planner over host-bound snapshots (zero filesystem I/O, network calls, or subprocesses). It takes logical source handles (<code>scope</code>, <code>key</code>, <code>revision</code>, <code>sha256</code>) and compiles an immutable <code>ContextPlan</code>:</p>
      <ul>
        <li><strong>Mandatory closure:</strong> Closes <code>registry.kernel</code>, <code>intent.required</code>, and <code>explicit</code> modules in deterministic topological order. Any missing, stale, digest-mismatched, or out-of-scope required source fails closed with <code>status="BLOCKED"</code>.</li>
        <li><strong>Atomic optional selection:</strong> Optional dependency groups are evaluated atomically; if a group exceeds the budget or fails scope checks, the entire group is deferred with a diagnostic reason.</li>
        <li><strong>Budget envelope:</strong> Supports exact UTF-8 framed byte mode (<code>utf8-framed-v1</code>) or host-supplied token counters, bounded by local safety caps (<code>MAX_BYTES = 2,000,000</code>, <code>MAX_CONTEXT_BYTES = 8,000,000</code>).</li>
        <li><strong>Contextual Rule Cards &amp; Rules-Only Recovery:</strong> Declarative <code>RuleCard</code> constraints are filtered by intent and ordered by <code>(priority, id)</code>. If mandatory context overflows the budget, the compiler still returns <code>BLOCKED</code> (<code>BUDGET_INSUFFICIENT</code>) and can render <code>recovery_rule_cards</code> via <code>materialize_recovery()</code> to guide narrowing without ever advancing a blocked operation.</li>
      </ul>

      <h2>2. Deterministic Markdown Slicing (<code>wayslate slice</code>)</h2>
      <p>When working with long specs or on a 27B local model with a tight context window, never dump an entire file into the prompt. <code>wayslate slice</code> gives you a read-only outline first, then extracts exact literal sections or line ranges with SHA-256 digests. If <code>--max-bytes</code> is exceeded, it fails closed (exit code <code>3</code>) with a sub-outline instead of silently truncating:</p>
      <div class="code-block">
        <div class="code-head"><span>SHELL // Outline and slice a long document</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code># 1. Inspect headings, line ranges, and byte sizes
wayslate slice START_WITH_AI.md --outline

# 2. Extract exact literal sections by title, slug, 'Parent &gt; Child', or #index
wayslate slice context.md --section GOAL --section NEXT
wayslate slice START_WITH_AI.md --section "#3" --max-bytes 2000

# 3. Extract an exact 1-based line range or stop before child subheadings
wayslate slice context.md --lines 1:35
wayslate slice docs/cli.md --section "Installation" --shallow --json</code></pre>
      </div>

      <h2>3. Context Epochs (<code>tools/context_epoch.py</code>)</h2>
      <p><code>tools/context_epoch.py</code> stamps active <code>WorkContext</code> snapshots with a monotonic <code>uint64</code> semantic epoch. Subagent outputs or stale chat summaries generated against an earlier epoch are flagged before they can overwrite newer decisions.</p>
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
    lead: "Keep personal state isolated from shared roots, enforce OS-login ACLs, record append-only WAL receipts, and redact sensitive locators while preserving cryptographic hashes.",
    html: `
      <h2>1. Optional private-state adapter (<code>modules/private-state/</code>)</h2>
      <p>Default <code>INDIVIDUAL_WORK</code> and <code>GIT_REVIEWED_TEAM</code> modes do not require a private-state server. When you want isolated per-user working state (personal agenda pointers, local host references, private promotion candidates), <code>modules/private-state/</code> provides three optional building blocks:</p>
      <ul>
        <li><code>seat-context.schema.json</code>: JSON Schema (Draft 2020-12) for a user's private <code>SeatContext</code> snapshot.</li>
        <li><code>reconcile.py</code> (<code>F-021</code>): Optimistic multi-writer reconciliation (<code>STALE_BASE</code> -&gt; disjoint auto-reconcile or explicit <code>STALE_BASE_CONFLICT</code>).</li>
        <li><code>acl_gateway.py</code> (<code>F-022</code>): Provider-neutral Identity/ACL/Gateway interface enforcing <code>CROSS_USER_PRIVATE_ISOLATION</code>.</li>
      </ul>
      <p>Every material transition in private seat state follows a strict write-ahead log (WAL) order under <code>seat/wal/</code>: <code>validate delta -&gt; append receipt -&gt; fsync -&gt; atomically replace snapshot</code>. Unavailability of private state never blocks reading shared project context.</p>

      <h2>2. Provenance-preserving privacy projection (<code>wayslate privacy-check</code>)</h2>
      <p>When exporting evidence from private environments to shared or public repositories, blind redaction destroys auditability. <code>wayslate privacy-check</code> (powered by <code>tools/privacy_project.py</code>) keeps immutable commit SHAs and content digests intact while aliasing private hostnames, local paths, and credentials:</p>
      <div class="code-block">
        <div class="code-head"><span>SHELL</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>wayslate privacy-check --input evidence.json --policy projection-policy.json</code></pre>
      </div>

      <h2>3. Shared retrieval &amp; commit-time secret scanning</h2>
      <ul>
        <li><strong><code>wayslate ask --shared</code>:</strong> Strips private roots and any chunk referencing inaccessible roots, using a temporary visible FTS corpus so private term frequencies never affect shared ranking.</li>
        <li><strong><code>wayslate learn</code>:</strong> Scans stdin for API keys, tokens, and private markers; fails closed with exit code <code>3</code> and line numbers.</li>
        <li><strong><code>python3 tools/manifest_check.py</code>:</strong> Scans the entire repository tree for secrets or private markers before every commit.</li>
      </ul>
    `
  },

  i18n: {
    group: "MODULES & ARCHITECTURE",
    title: "Multi-Language (Auto-Detect)",
    lead: "Global English core rules, automatic per-user language detection, CLI resolution order, and untouched project languages.",
    html: `
      <h2>1. Three-layer language separation</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Layer</th><th>Language Rule</th><th>Why</th></tr></thead>
          <tbody>
            <tr><td><strong>Framework Core</strong></td><td>Always English (<code>core/</code>, <code>contracts/</code>, <code>skills/</code>, CLI messages)</td><td>Updates, skills, and schemas remain 100% portable across people, teams, and AI models.</td></tr>
            <tr><td><strong>Human Conversation</strong></td><td>Defaults to <code>auto</code> (reply in whatever language the human writes)</td><td>Zero configuration required; works in Spanish, English, Chinese, Japanese, French, Portuguese, German, etc.</td></tr>
            <tr><td><strong>Project Files</strong></td><td>Project's own language (declared in <code>CONTEXT.toml</code> / <code>deployment.json</code>)</td><td>Wayslate never forces a repository to translate its documentation or notes.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>2. Configuring per-user preferences (<code>humans.toml</code>)</h2>
      <p>Set any BCP 47 tag (such as <code>en-US</code>, <code>es-AR</code>, <code>zh-CN</code>, <code>ja</code>) or keep <code>auto</code> in <code>$WAYSLATE_HOME/config/humans.toml</code>:</p>
      <div class="code-block">
        <div class="code-head"><span>TOML // ~/.wayslate/config/humans.toml</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>[default]
language = "auto"

[humans.sam]
name = "Sam"
language = "es-AR"</code></pre>
      </div>

      <h2>3. CLI resolution precedence (<code>wayslate lang</code>)</h2>
      <p><code>wayslate lang [--human LOGIN] [--json]</code> resolves the active human in strict order:</p>
      <ol>
        <li>Explicit <code>--human LOGIN</code> flag</li>
        <li><code>WAYSLATE_HUMAN</code> environment variable</li>
        <li><code>AGENT_HUMAN</code> environment variable</li>
        <li>Current OS login</li>
        <li>Fallback to <code>[default].language</code> in <code>humans.toml</code>, and finally <code>auto</code></li>
      </ol>
      <div class="code-block">
        <div class="code-head"><span>SHELL</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>wayslate lang
wayslate lang --human sam --json</code></pre>
      </div>
    `
  },

  "cli-reference": {
    group: "REFERENCE",
    title: "CLI & MCP Reference (33 Commands)",
    lead: "All 33 top-level CLI commands (8 Everyday, 14 Setup & Team, 10 Governance under gov, plus gov itself) and the built-in MCP server.",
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
            <tr><td><code>wayslate rollout</code></td><td>Propagate a Wayslate release across allowlisted consumer repositories (<code>--registry</code>, <code>--dry-run</code>, <code>--update-registry</code>).</td></tr>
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
    lead: "Complete reference of every declarative TOML and JSON configuration file in a Wayslate workspace and $WAYSLATE_HOME.",
    html: `
      <h2>Where configuration lives</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>File</th><th>Location</th><th>Purpose</th></tr></thead>
          <tbody>
            <tr><td><code>CONTEXT.toml</code></td><td>Project root</td><td>Machine-readable project identity, aliases, entry files, registered routes, and linked <code>[[sources]]</code>.</td></tr>
            <tr><td><code>storage-connector.json</code></td><td>Project root</td><td>BYO-Storage backend descriptor (<code>wayslate-storage-connector/v1</code>).</td></tr>
            <tr><td><code>deployment.json</code></td><td>Project root</td><td>Deployment topology (<code>INDIVIDUAL_WORK</code> vs. <code>GIT_REVIEWED_TEAM</code>) and per-user language settings.</td></tr>
            <tr><td><code>config/knowledge.toml</code></td><td><code>$WAYSLATE_HOME</code></td><td>Indexed repository roots, glob includes/excludes, and <code>shared</code>/<code>private</code> visibility.</td></tr>
            <tr><td><code>config/humans.toml</code></td><td><code>$WAYSLATE_HOME</code></td><td>Per-user language preferences (<code>auto</code> or BCP 47 tag).</td></tr>
            <tr><td><code>config/providers.toml</code></td><td><code>$WAYSLATE_HOME</code></td><td>Per-provider skill symlink directories and session log paths.</td></tr>
            <tr><td><code>config/hosts.toml</code></td><td><code>$WAYSLATE_HOME</code></td><td>Optional user-defined local host probes and peer definitions for <code>wayslate where</code>.</td></tr>
            <tr><td><code>.git/wayslate-team.toml</code></td><td>Git clone-local</td><td>Cooperative team hooks, contributor branch prefix, and single-checkout guard state.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>1. <code>CONTEXT.toml</code> (project routing)</h2>
      <div class="code-block">
        <div class="code-head"><span>TOML // CONTEXT.toml</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>[projects.my-project]
name = "My Project"
owner = "Sam"
language = "auto"
entry = ["AI_BOOTSTRAP.md", "context.md"]
keywords = ["core", "rules", "setup"]

[projects.my-project.routes]
architecture = "docs/architecture.md"
commands = "docs/cli.md"
tasks = "tasks/"</code></pre>
      </div>

      <h2>2. <code>providers.toml</code> (AI client skill mounts)</h2>
      <div class="code-block">
        <div class="code-head"><span>TOML // ~/.wayslate/config/providers.toml</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code># Built-in defaults (override or disable any entry with enabled = false)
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

      <h2>3. <code>knowledge.toml</code> &amp; <code>humans.toml</code></h2>
      <p>See <a class="inline-link" href="#knowledge">Cited Retrieval</a> for full <code>knowledge.toml</code> root configuration and <a class="inline-link" href="#i18n">Multi-Language (i18n)</a> for <code>humans.toml</code> precedence rules.</p>
    `
  },

  schemas: {
    group: "REFERENCE",
    title: "JSON Schemas & Contracts (24)",
    lead: "All 23 JSON Schema (Draft 2020-12) contracts in contracts/ plus the optional private-state seat schema.",
    html: `
      <h2>Validating contracts locally</h2>
      <div class="code-block">
        <div class="code-head"><span>SHELL</span><button class="copy-mini" data-copy>COPY</button></div>
        <pre><code>python3 -m json.tool contracts/storage-connector.schema.json &gt; /dev/null
wayslate replay --json</code></pre>
      </div>

      <h2>1. Core Workspace, Storage &amp; Deployment (8 schemas)</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Schema</th><th>Validates</th></tr></thead>
          <tbody>
            <tr><td><code>work-context.schema.json</code></td><td>Canonical project/task <code>WorkContext</code> state, semantic epoch, freshness policy, capabilities, and active handoffs.</td></tr>
            <tr><td><code>deployment-v2.schema.json</code></td><td>Deployment topology (<code>INDIVIDUAL_WORK</code> or <code>GIT_REVIEWED_TEAM</code>), repositories, <code>project_language</code>, and per-user <code>language</code>.</td></tr>
            <tr><td><code>storage-connector.schema.json</code></td><td>Pluggable BYO-Storage backend mounts, approval/write policy, capabilities, auth references, and <code>storage_boundary</code>.</td></tr>
            <tr><td><code>durable-delta.schema.json</code></td><td>Checkpoint delta records (<code>MATERIAL</code> or <code>NOOP</code>) with CAS base version and authority/freshness metadata.</td></tr>
            <tr><td><code>environment.schema.json</code></td><td>Execution environment records (<code>LOCAL_DEVICE</code>, <code>CLOUD_WORKSPACE</code>, <code>REMOTE_RUNTIME</code>, <code>OTHER</code>) and declared capabilities.</td></tr>
            <tr><td><code>hosts.schema.json</code></td><td>Optional user-configured host/environment awareness (<code>hosts.toml</code> or JSON): local probes and peers.</td></tr>
            <tr><td><code>task-thread.schema.json</code></td><td>Project-bound task thread ledger state (<code>start</code>, <code>pause</code>, <code>resume</code>, <code>fork</code>, <code>join</code>, <code>block</code>, <code>supersede</code>).</td></tr>
            <tr><td><code>ephemeral-workspace.schema.json</code></td><td>Explicit ownership ledger for temporary scratch files cleaned by <code>wayslate clean</code>.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>2. Execution, Handoffs, Evaluation &amp; Replay (6 schemas)</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Schema</th><th>Validates</th></tr></thead>
          <tbody>
            <tr><td><code>execution-policy.schema.json</code></td><td>User-scoped execution policy: preferred backends, cost/scarcity classes, explicit fallback rules, and fan-out bounds.</td></tr>
            <tr><td><code>blocker-packet.schema.json</code></td><td>Structured blocker packet separating query-shape narrowing, execution handoffs, human requests, and terminal safety stops.</td></tr>
            <tr><td><code>execution-handoff.schema.json</code></td><td>Four-part execution handoff manifest (metadata, verbatim payload files, copy-ready runner prompt, expected return contract).</td></tr>
            <tr><td><code>replay-case.schema.json</code></td><td>Sanitized canonical behavioral regression fixtures evaluating structural invariants and fail-closed gates.</td></tr>
            <tr><td><code>benchmark-evaluation.schema.json</code></td><td>Controller-side benchmark evaluation bundle checked against an independent holdout pin.</td></tr>
            <tr><td><code>user-receipt.schema.json</code></td><td>Deterministic per-user team continuity receipt (monotonic <code>epoch</code>, content digest, optional learning pointers).</td></tr>
          </tbody>
        </table>
      </div>

      <h2>3. Governance, Learning, Evolution &amp; Profiles (9 + 1 optional)</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Schema</th><th>Validates</th></tr></thead>
          <tbody>
            <tr><td><code>learning-candidate.schema.json</code></td><td>Governed learning proposals staged in <code>learning/inbox/</code> or <code>candidates/</code> before review.</td></tr>
            <tr><td><code>steward-decision.schema.json</code></td><td>Signed human steward accept/reject receipts bound to a patch digest.</td></tr>
            <tr><td><code>evolution.schema.json</code></td><td>Framework evolution channel metadata, pinned surface blob SHAs, and compatibility class.</td></tr>
            <tr><td><code>upstream-lock.schema.json</code></td><td>Pinned upstream Wayslate version and surface digests inside a consumer repository.</td></tr>
            <tr><td><code>adoption-registry.schema.json</code></td><td>Allowlist registry of consumer repositories managed by <code>wayslate rollout</code>.</td></tr>
            <tr><td><code>work-profile.schema.json</code></td><td>Project/domain work profile metadata.</td></tr>
            <tr><td><code>ai-collaboration-profile.schema.json</code></td><td>Human-AI collaboration preferences and autonomy boundaries.</td></tr>
            <tr><td><code>methodology-profile.schema.json</code></td><td>Declared engineering or domain methodology constraints.</td></tr>
            <tr><td><code>expert-profile.schema.json</code></td><td>Specialist persona/domain profile metadata.</td></tr>
            <tr><td><code>modules/private-state/seat-context.schema.json</code></td><td><em>Optional adapter:</em> per-user private <code>SeatContext</code> snapshot (not required by the core kit).</td></tr>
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
      <h2>Name and motto</h2>
      <ul>
        <li><strong>Name:</strong> <strong>WAYSLATE</strong>, a durable slate for your knowledge, rules, and workflows across every AI session.</li>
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
  },

  "examples": {
    group: "GETTING STARTED",
    title: "Example Workspaces & Templates",
    lead: "Five synthetic, runnable reference workspaces under examples/ plus reusable starter templates under templates/ covering personal, team, creative, and CAD workflows.",
    html: `
      <h2>Why start from an example</h2>
      <p>Every workspace in <code>examples/</code> is synthetic, privacy-clean, and validated by Wayslate's test suite. Inspecting them shows how the exact same core protocol adapts from a zero-CLI Google Drive folder to a multi-user Git team repository with branch guards.</p>

      <h2>The 5 reference workspaces</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Workspace</th><th>Storage</th><th>Target User</th><th>Key Highlights</th></tr></thead>
          <tbody>
            <tr>
              <td><code>examples/personal-gdrive/</code></td>
              <td>Google Drive (non-Git)</td>
              <td>Non-technical &amp; finance/personal users</td>
              <td>Zero-CLI 5-item workspace (<code>AI_BOOTSTRAP.md</code>, <code>RULES.md</code>, <code>CONTEXT.md</code>, <code>SKILLS.md</code>, <code>PROPOSALS.md</code>), a <code>Tasks/2026-q4-tax-prep/</code> folder, and a validated <code>storage-connector.json</code>.</td>
            </tr>
            <tr>
              <td><code>examples/individual/</code></td>
              <td>Git</td>
              <td>Solo developer or maker</td>
              <td>Clean <code>CONTEXT.toml</code> routing, <code>context.md</code> startup capsule, and numbered <code>decisions/001-drip-schedule.md</code> records.</td>
            </tr>
            <tr>
              <td><code>examples/team/</code></td>
              <td>Git (multi-user)</td>
              <td>Engineering &amp; ops teams</td>
              <td>Per-user branches (<code>user/&lt;login&gt;</code>), parallel task folders (<code>tasks/invoice-idempotency/</code>, <code>tasks/webhook-backoff/</code>), candidate proposals, and human merge gates.</td>
            </tr>
            <tr>
              <td><code>examples/creative/</code></td>
              <td>Git</td>
              <td>Writers, musicians, worldbuilders</td>
              <td>Dedicated <code>canon/sonic-palette.md</code> source of truth separated from active working context so creative canon never drifts across AI sessions.</td>
            </tr>
            <tr>
              <td><code>examples/architecture/</code></td>
              <td>Git</td>
              <td>Architects &amp; CAD engineers</td>
              <td>Domain-specific project skill (<code>skills/cad-layer-audit/</code>) demonstrating how non-software domains encode repeatable checklists.</td>
            </tr>
          </tbody>
        </table>
      </div>

      <h2>Try an example locally</h2>
      <div class="code-block">
        <div class="code-head"><span>Inspect and validate an example workspace</span><button class="copy-mini" data-copy aria-live="polite">Copy</button></div>
        <pre><code># Validate a non-Git Google Drive connector manifest
python3 tools/storage_connector.py examples/personal-gdrive/storage-connector.json

# Run semantic diagnostics on the team example
wayslate doctor examples/team

# Test deterministic routing on the individual example
wayslate route --root examples/individual --check</code></pre>
      </div>

      <h2>Starter templates (<code>templates/</code>)</h2>
      <p>When you run <code>wayslate init</code>, Wayslate copies neutral starter templates into your project so every new project or task starts with a consistent, bounded structure:</p>
      <ul>
        <li><code>templates/project-readme.md</code>: Project front door listing purpose, authority boundaries, and entry points.</li>
        <li><code>templates/project-context.md</code>: L1 startup capsule (Goal, Current State, Active Tasks, Decisions, Next Steps).</li>
        <li><code>templates/task-context.md</code>: L2 bounded task capsule for resuming a single task without loading full history.</li>
        <li><code>templates/task-artifacts.md</code>: Index of evidence, diffs, and outputs linked from a task.</li>
      </ul>
    `
  },

  "skills-overview": {
    group: "SKILLS SYSTEM",
    title: "How Skills Work",
    lead: "Skills are portable, plain-Markdown procedures (SKILL.md) that teach any AI assistant how to execute repeatable workflows with consistent rigor.",
    html: `
      <h2>What is a Wayslate skill?</h2>
      <p>A skill is a directory containing a <code>SKILL.md</code> file (plus optional helper scripts or checklists). Unlike ad-hoc prompts buried in chat history, a Wayslate skill is versioned, provider-neutral, and loaded on demand only when the task calls for it.</p>
      <p>Wayslate ships with two tiers:</p>
      <ul>
        <li><strong>Active Skills (35):</strong> Core portable skills under <code>modules/skills-learning/skills/</code> and <code>modules/team/skills/</code>. Linked into your AI providers via <code>wayslate sync</code>. See the <a class="inline-link" href="#skills-active">Active Skills Guide (35)</a>.</li>
        <li><strong>Inactive MIT Catalog (99):</strong> Vendored third-party skills under <code>modules/skills-learning/catalog/</code> (<code>mattpocock/</code> and <code>pstack/</code>). They consume <strong>zero context tokens</strong> until you explicitly activate one. See the <a class="inline-link" href="#skills-catalog">Inactive MIT Catalog (99)</a>.</li>
      </ul>

      <h2>How skills load across environments</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Mode</th><th>How skills are discovered &amp; loaded</th></tr></thead>
          <tbody>
            <tr><td><strong>CLI (<code>pipx</code> / <code>uv</code>)</strong></td><td><code>wayslate init-home</code> seeds skills into <code>$WAYSLATE_HOME/skills/</code>. <code>wayslate sync</code> symlinks them into Claude Code, Codex, and Gemini/Antigravity skill directories.</td></tr>
            <tr><td><strong>MCP Server (<code>wayslate mcp</code>)</strong></td><td>Any MCP client calls <code>wayslate_skills_list</code> to discover skills and <code>wayslate_skill_read</code> to load the exact <code>SKILL.md</code> on demand.</td></tr>
            <tr><td><strong>Portable Zipapp (<code>wayslate.pyz</code>)</strong></td><td>Run <code>python3 wayslate.pyz skills list</code> in sandboxes or air-gapped hosts with zero installation.</td></tr>
            <tr><td><strong>Web Chat (No CLI)</strong></td><td>Paste the 5-URL setup prompt (which includes <code>SKILLS_INDEX.md</code>). When a task needs a specific skill, paste its direct <code>raw.githubusercontent.com</code> URL from <code>SKILLS_INDEX.md</code>.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>Managing skills from the CLI</h2>
      <div class="code-block">
        <div class="code-head"><span>List, measure, activate, and retire skills</span><button class="copy-mini" data-copy aria-live="polite">Copy</button></div>
        <pre><code># List all active skills (add --catalog to include the 99 inactive skills)
wayslate skills list
wayslate skills list --catalog

# Audit which skills were actually used in recent Claude/Codex sessions
wayslate skills usage --days 30

# Propose activating a catalog skill (writes a reviewable patch to learning/proposals/)
wayslate skills activate mattpocock/engineering/code-review --name review-checklist
wayslate apply &lt;printed-patch-filename&gt;

# Propose retiring an unused active skill to catalog/retired/
wayslate skills retire old-skill-name</code></pre>
      </div>

      <h2>Creating your own skills (<code>skill-forge</code> &amp; Auto-Skills)</h2>
      <p>You do not have to write skills from scratch. Under the <a class="inline-link" href="#proactive-loop">Proactive Loop</a>, whenever your AI notices a repeatable workflow (such as reconciling monthly invoices, auditing CAD layers, or running a release checklist), it proposes forging a new skill using <code>skill-forge</code>:</p>
      <ul>
        <li><strong>Solo mode:</strong> Reply "yes" and the AI saves the skill directly into your workspace's <code>SKILLS</code> folder.</li>
        <li><strong>Team mode:</strong> The AI stages the skill in <code>PROPOSALS</code> / <code>learning/proposals/</code> for human review before promotion.</li>
      </ul>
    `
  },

  "skills-active": {
    group: "SKILLS SYSTEM",
    title: "Active Skills Guide (35)",
    lead: "Complete one-by-one guide to all 35 active Wayslate skills: what each skill does, when to use it, and how it fits into daily work.",
    html: `
      <div class="callout tip">
        <div class="callout-title">HOW TO INVOKE ANY SKILL</div>
        <p>In Claude Code, Codex, or Antigravity after <code>wayslate sync</code>, invoke a skill by name or ask your assistant to follow it (for example: "use <code>plan-change</code> before editing"). In MCP clients, call <code>wayslate_skill_read</code>. In web chats, paste its raw URL from <code>SKILLS_INDEX.md</code>.</p>
      </div>

      <h2>1. Planning, Design &amp; Requirements (6 skills)</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Skill</th><th>What it does</th><th>When to use it</th></tr></thead>
          <tbody>
            <tr><td><code>plan-change</code></td><td>Builds a written implementation plan with verified facts, dry-run steps, and a second-look check before modifying files, configs, permissions, or services.</td><td>Before any non-trivial edit, migration, or configuration change.</td></tr>
            <tr><td><code>to-spec</code></td><td>Converts a conversation and codebase findings into a structured written specification (problem statement, solution, user stories, acceptance criteria, implementation plan).</td><td>Before building a new feature or handing work to another engineer or agent.</td></tr>
            <tr><td><code>grill</code></td><td>Interviews you relentlessly about a plan, decision, or idea, resolving design branches one by one until there is shared understanding.</td><td>When requirements feel vague or you want your design stress-tested before coding.</td></tr>
            <tr><td><code>tune-prompt</code></td><td>Deepens and sharpens a rough request using precise technical terminology, the right raw material, and a clear execution method.</td><td>Before sending a complex prompt to an expensive model or subagent.</td></tr>
            <tr><td><code>client-questionnaire</code></td><td>Turns unresolved project questions that only a client, partner, or external stakeholder can answer into a concise, prioritized questionnaire.</td><td>When technical work is blocked on external business or stakeholder decisions.</td></tr>
            <tr><td><code>one-by-one-triage</code></td><td>Resolves everything deterministic first, then triages remaining ambiguous items strictly one per turn with human-readable references.</td><td>When clearing a backlog of mixed issues, alerts, or ambiguous review items.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>2. Engineering, Debugging &amp; Verification (8 skills)</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Skill</th><th>What it does</th><th>When to use it</th></tr></thead>
          <tbody>
            <tr><td><code>tdd</code></td><td>Enforces red-green-refactor test-driven development in vertical slices against public interfaces.</td><td>When implementing features or fixing bugs where behavioral regression matters.</td></tr>
            <tr><td><code>diagnose</code></td><td>Diagnoses bugs or performance regressions by first constructing a reproducible command that fails with the exact symptom before proposing fixes.</td><td>Whenever a bug, flaky test, or latency spike is reported.</td></tr>
            <tr><td><code>blast-radius</code></td><td>Assesses what a change can break outside its diff (beyond simple grep) and proves with executed code the key invariant that makes it safe.</td><td>Before refactoring shared libraries, schemas, APIs, or core configs.</td></tr>
            <tr><td><code>review-change</code></td><td>Reviews a diff, PR, or branch read-only along two separate axes (Specification compliance and Engineering standards), reporting only verified findings.</td><td>Before merging a pull request or accepting work from another agent.</td></tr>
            <tr><td><code>create-verification</code></td><td>Generates a local end-to-end verification skill for a project or service that lacks automated real-behavior tests (startup, health checks, real requests).</td><td>When adopting a legacy service or building a new app without E2E coverage.</td></tr>
            <tr><td><code>benchmark-checklist</code></td><td>Audits a performance measurement or model comparison before reporting or acting on it (bottlenecks, tuning, limits, error bars, holdouts).</td><td>Before publishing benchmark results or switching models/hardware based on speed.</td></tr>
            <tr><td><code>local-model-run</code></td><td>Runs coding and reasoning tasks on small local models (&lt;=27B) using compact P0 prompts, deterministic early exit, and bounded retries.</td><td>When executing on local GPUs (Ollama, llama.cpp, vLLM) with tight context windows.</td></tr>
            <tr><td><code>principles</code></td><td>Provides a compact catalog of core engineering principles (prove it works, subtract before adding, fix root causes, encode lessons in structure).</td><td>During architecture reviews, refactors, or design tie-breakers.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>3. Research, Explanation &amp; Prose Quality (6 skills)</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Skill</th><th>What it does</th><th>When to use it</th></tr></thead>
          <tbody>
            <tr><td><code>deep-research</code></td><td>Runs rigorous, multi-source research across the web, inside a repository or multi-repo codebase, or both, with cited evidence.</td><td>When evaluating technologies, auditing unfamiliar codebases, or writing RFCs.</td></tr>
            <tr><td><code>how</code></td><td>Explains how a subsystem or flow works by reading the real implementation (architecture, data flow, boundaries, and entry points).</td><td>When onboarding to a new module or documenting existing behavior.</td></tr>
            <tr><td><code>why</code></td><td>Reconstructs why a piece of code, configuration, or threshold exists using Git history, commit messages, PRs, and decision records.</td><td>Before deleting or changing mysterious legacy logic or magic numbers.</td></tr>
            <tr><td><code>explain-simply</code></td><td>Default communication baseline: explains plans, findings, and changes in plain everyday language without unnecessary jargon.</td><td>When communicating with non-technical users or summarizing complex changes clearly.</td></tr>
            <tr><td><code>unslop</code></td><td>Cleans up technical prose, READMEs, notes, and PR descriptions by removing AI filler, hedging, and tics while preserving code, paths, and facts.</td><td>Before publishing documentation, READMEs, or pull request descriptions.</td></tr>
            <tr><td><code>claim-calibrate</code></td><td>Audits technical drafts, design docs, and summaries so every material claim stays at or below its supporting evidence layer.</td><td>Before publishing incident reports, deployment claims, or architecture summaries.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>4. Continuity, Handoffs, Privacy &amp; Teams (8 skills)</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Skill</th><th>What it does</th><th>When to use it</th></tr></thead>
          <tbody>
            <tr><td><code>handoff</code></td><td>Compacts the current thread into a structured handoff document so another AI provider or a new session can continue with zero lost state.</td><td>When switching models (e.g., Claude to Codex), hitting context limits, or pausing for the day.</td></tr>
            <tr><td><code>compact-capsule</code></td><td>Compacts overgrown task or project context capsules under semantic compactness laws without losing decision atoms, provenance, or blockers.</td><td>When <code>context.md</code> or a task capsule grows past its byte budget.</td></tr>
            <tr><td><code>unblock-handoff</code></td><td>Treats <code>BLOCKED</code> as an active investigation state: exhausts cheap authorized routes, separates query-shape timeouts from capability gaps, and emits a validated executable handoff.</td><td>Whenever an agent hits an environment, network, or permission blocker.</td></tr>
            <tr><td><code>objective</code></td><td>Works toward a verifiable objective without stopping until the check passes, integrated with <code>wayslate goal</code> stop hooks across Claude, Codex, and Antigravity.</td><td>For long-running autonomous tasks with an automated pass/fail verification command.</td></tr>
            <tr><td><code>privacy-gate</code></td><td>Runs pre-persistence privacy checks: typed privacy projection preserving provenance, multi-source protected-registry union, and secret scanning.</td><td>Before publishing summaries, exporting shared packs, or committing to public repos.</td></tr>
            <tr><td><code>cooperative-sync</code></td><td>Runs read-only peer drift checks across user branches, verifies single-checkout and branch-ownership guards, and prepares exact-head handoffs.</td><td>In multi-user Git team mode before branching, pushing, or requesting review.</td></tr>
            <tr><td><code>workspace-hygiene</code></td><td>Classifies dirty checkouts and temporary scratch before cleanup, promotes durable outputs with readback verification, and removes ephemeral worktrees safely.</td><td>At the end of a sprint or before cleaning up scratch directories and worktrees.</td></tr>
            <tr><td><code>rollout-upgrade</code></td><td>Rolls out a new Wayslate release across registered consumer repositories using an adoption registry with allowlist, conflict detection, and per-repo merge policies.</td><td>When maintaining multiple repositories that consume Wayslate.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>5. Self-Learning, Governance &amp; Orchestration (7 skills)</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Skill</th><th>What it does</th><th>When to use it</th></tr></thead>
          <tbody>
            <tr><td><code>learn</code></td><td>Records reusable lessons from daily work into the secret-scanned inbox so every agent (Claude, Codex, Antigravity) avoids repeating mistakes.</td><td>When closing a task, after fixing your own mistake, or after a user correction.</td></tr>
            <tr><td><code>improve</code></td><td>Distills lessons from <code>$WAYSLATE_HOME/learning/inbox/</code> into proposed patches for active skills and per-provider strength tables.</td><td>Periodically (e.g., weekly) to turn raw lessons into permanent skill upgrades.</td></tr>
            <tr><td><code>skill-forge</code></td><td>Proactively learns, forges, improves, and manages reusable skills across any domain (software, finance, architecture, writing, personal workflows).</td><td>Whenever you repeat a multi-step procedure twice and want to codify it.</td></tr>
            <tr><td><code>promotion-review</code></td><td>Triages reusable learning and knowledge candidates with separate proposer and maintainer/steward views, checking novelty and scope before promotion.</td><td>In team mode when reviewing candidates in <code>learning/proposals/</code>.</td></tr>
            <tr><td><code>epistemic-reconcile</code></td><td>Classifies human corrections, propagates invalidated premises across plans and claims, replays the next action, and detects recurring failure patterns.</td><td>When a user corrects a fundamental assumption mid-task.</td></tr>
            <tr><td><code>agent-retro</code></td><td>Audits agent instructions (<code>AGENTS.md</code>, <code>CLAUDE.md</code>, <code>GEMINI.md</code>, skills, and briefs) to remove duplicates, dead rules, and contradictions.</td><td>Periodically to keep instruction files lean and conflict-free.</td></tr>
            <tr><td><code>providers</code></td><td>Maps available AI providers (Claude Code, Codex, Antigravity), their strengths, and routing triage rules so tasks go to the right model at the right cost.</td><td>Before starting a non-trivial task or delegating work to another agent.</td></tr>
          </tbody>
        </table>
      </div>
    `
  },

  "skills-catalog": {
    group: "SKILLS SYSTEM",
    title: "Inactive MIT Catalog (99)",
    lead: "99 optional, MIT-licensed third-party skills bundled under modules/skills-learning/catalog/ with zero context cost until activated.",
    html: `
      <h2>Zero-cost-until-activated design</h2>
      <p>Loading 100+ skills into every session would bloat context windows and degrade reasoning, especially on 27B local models. Wayslate keeps 99 vendored MIT skills completely <strong>inactive</strong> under <code>modules/skills-learning/catalog/</code>. No agent reads them until you activate a specific skill via <code>wayslate skills activate</code>.</p>

      <h2>Catalog sources</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Source Pack</th><th>Count</th><th>License</th><th>Focus Areas</th></tr></thead>
          <tbody>
            <tr>
              <td><code>mattpocock/</code></td>
              <td>39 skills</td>
              <td>MIT (<code>mattpocock/LICENSE</code>)</td>
              <td>Engineering workflows (20), productivity &amp; interviewing (7), in-progress writing &amp; architecture experiments (9), misc guardrails &amp; scaffolding (3).</td>
            </tr>
            <tr>
              <td><code>pstack/</code></td>
              <td>60 skills</td>
              <td>MIT (<code>pstack/LICENSE</code>)</td>
              <td>24 atomic engineering principles (<code>principle-*</code>), architecture &amp; statecharts, formal &amp; E2E verification, technical writing, TypeScript best practices, and interactive modes.</td>
            </tr>
          </tbody>
        </table>
      </div>

      <h2>Matt Pocock pack (<code>mattpocock/</code> - 39 skills)</h2>
      <ul>
        <li><strong>Engineering (20):</strong> <code>ask-matt</code>, <code>codebase-design</code>, <code>code-review</code>, <code>diagnosing-bugs</code>, <code>domain-modeling</code>, <code>grill-with-docs</code>, <code>implement</code>, <code>implement-spec</code>, <code>improve-codebase-architecture</code>, <code>prototype</code>, <code>pr</code>, <code>research</code>, <code>retro</code>, <code>setup-matt-pocock-skills</code>, <code>tdd</code>, <code>to-spec</code>, <code>to-tickets</code>, <code>triage</code>, <code>wayfinder</code>, <code>wizard</code>.</li>
        <li><strong>Productivity (7):</strong> <code>grilling</code>, <code>grill-me</code>, <code>handoff</code>, <code>teach</code>, <code>to-questionnaire</code>, <code>wait-what</code>, <code>writing-for-agents</code>.</li>
        <li><strong>In-progress (9):</strong> <code>claude-handoff</code>, <code>ea</code>, <code>loop-me</code>, <code>perfect-docs</code>, <code>setup-ts-deep-modules</code>, <code>software-factory</code>, <code>writing-beats</code>, <code>writing-fragments</code>, <code>writing-shape</code>.</li>
        <li><strong>Misc (3):</strong> <code>git-guardrails-claude-code</code>, <code>migrate-to-shoehorn</code>, <code>scaffold-exercises</code>.</li>
      </ul>

      <h2>Pstack pack (<code>pstack/</code> - 60 skills)</h2>
      <ul>
        <li><strong>Engineering &amp; Architecture (19):</strong> <code>architect</code>, <code>arena</code>, <code>automate-me</code>, <code>benchmark-checklist</code>, <code>blast-radius</code>, <code>create-formal-verification-skill</code>, <code>create-verification-skill</code>, <code>maintain-formal-verification-skill</code>, <code>maintain-verification-skill</code>, <code>make-bot-ui</code>, <code>setup-pstack</code>, <code>statechart</code>, <code>swarm</code>, <code>tdd</code>, <code>typescript-best-practices</code>, <code>how</code>, <code>why</code>, <code>recall</code>, <code>reflect</code>.</li>
        <li><strong>Communication &amp; Rigor (17):</strong> <code>bro</code>, <code>correct</code>, <code>figure-it-out</code>, <code>interrogate</code>, <code>in-your-own-words</code>, <code>ketchup</code>, <code>ketchup-video</code>, <code>no-comments</code>, <code>no-prose</code>, <code>poteto-help</code>, <code>poteto-mode</code>, <code>reframe</code>, <code>sharpen</code>, <code>show-me-your-work</code>, <code>teach</code>, <code>technical-writing</code>, <code>unslop</code>.</li>
        <li><strong>Atomic Principles (24):</strong> <code>principle-attack-the-premise</code>, <code>principle-boundary-discipline</code>, <code>principle-build-the-lever</code>, <code>principle-encode-lessons-in-structure</code>, <code>principle-exhaust-the-design-space</code>, <code>principle-experience-first</code>, <code>principle-explain-the-number</code>, <code>principle-fix-root-causes</code>, <code>principle-foundational-thinking</code>, <code>principle-guard-the-context-window</code>, <code>principle-laziness-protocol</code>, <code>principle-make-operations-idempotent</code>, <code>principle-migrate-callers-then-delete-legacy-apis</code>, <code>principle-minimize-reader-load</code>, <code>principle-model-the-domain</code>, <code>principle-never-block-on-the-human</code>, <code>principle-outcome-oriented-execution</code>, <code>principle-prove-it-works</code>, <code>principle-redesign-from-first-principles</code>, <code>principle-separate-before-serializing-shared-state</code>, <code>principle-sequence-verifiable-units</code>, <code>principle-subtract-before-you-add</code>, <code>principle-test-behavior-not-implementation</code>, <code>principle-type-system-discipline</code>.</li>
      </ul>

      <h2>How to activate or retire a catalog skill</h2>
      <div class="code-block">
        <div class="code-head"><span>Activate a skill from the catalog</span><button class="copy-mini" data-copy aria-live="polite">Copy</button></div>
        <pre><code># 1. Browse the catalog
wayslate skills list --catalog

# 2. Generate a proposal patch to copy it into $WAYSLATE_HOME/skills/
wayslate skills activate pstack/statechart --name statechart

# 3. Review and apply the patch (also runs wayslate sync automatically)
wayslate apply &lt;patch-file-from-step-2&gt;</code></pre>
      </div>
    `
  },

  "threads-handoffs": {
    group: "MODULES & ARCHITECTURE",
    title: "Threads, Handoffs & Replay",
    lead: "Project-bound task thread lifecycles, four-part executable blocker handoffs, verifiable stop-hook goals, and the 8 behavioral replay invariants.",
    html: `
      <h2>1. Task Threads (<code>wayslate thread</code>)</h2>
      <p>Long-running projects juggle multiple concurrent workstreams. <code>wayslate thread</code> maintains an atomic, project-bound thread ledger (validated by <code>contracts/task-thread.schema.json</code>) so threads can be started, paused, resumed, forked, joined, blocked, or superseded without corrupting shared project context.</p>
      <div class="code-block">
        <div class="code-head"><span>Manage project task threads</span><button class="copy-mini" data-copy aria-live="polite">Copy</button></div>
        <pre><code>wayslate thread start --id auth-migration --title "Migrate session tokens"
wayslate thread list
wayslate thread pause --id auth-migration --reason "Waiting on staging DB"
wayslate thread resume --id auth-migration
wayslate thread fork --id auth-migration --new-id auth-migration-v2
wayslate thread block --id auth-migration --reason "Needs GPU runner"
wayslate thread supersede --id auth-migration --by auth-migration-v2</code></pre>
      </div>

      <h2>2. Active Blocker Protocol &amp; Handoff Preflight (<code>wayslate handoff-check</code>)</h2>
      <p>Wayslate treats <code>BLOCKED</code> as an active investigation state rather than a dead end. Before handing off a blocked task to another environment or operator, run <code>wayslate handoff-check</code> against an <code>execution-handoff.schema.json</code> manifest. It verifies four mandatory parts:</p>
      <ol>
        <li><strong>Manifest metadata:</strong> Valid handoff ID, logical environment ID, and non-terminal failure class (terminal <code>SAFETY_STOP</code> or final permission denials are refused fail-closed).</li>
        <li><strong>Verbatim payload files:</strong> Every referenced script or input file exists and matches its checksum.</li>
        <li><strong>Copy-ready runner prompt:</strong> Self-contained instructions the target environment can execute without reading prior chat history.</li>
        <li><strong>Expected return contract:</strong> Exact schema or artifact path the runner must produce.</li>
      </ol>
      <div class="code-block">
        <div class="code-head"><span>Validate a handoff manifest before sending</span><button class="copy-mini" data-copy aria-live="polite">Copy</button></div>
        <pre><code>wayslate handoff-check path/to/handoff.json</code></pre>
      </div>

      <h2>3. Verifiable Goals &amp; Stop Hooks (<code>wayslate goal</code>)</h2>
      <p>When running autonomous coding loops (such as <code>/goal</code>), <code>wayslate goal</code> binds a shell verification command to your current worktree so the AI cannot stop prematurely before the objective actually passes:</p>
      <div class="code-block">
        <div class="code-head"><span>Register, check, and wire a goal stop hook</span><button class="copy-mini" data-copy aria-live="polite">Copy</button></div>
        <pre><code># Register a verifiable goal (default: max 8 attempts, 300s timeout)
wayslate goal set "All unit tests pass" --check "python3 -m unittest discover -s tests" --max 8 --timeout 300

# Run manually or inspect state
wayslate goal check
wayslate goal status
wayslate goal clear

# Wire into your AI provider's stop hook
wayslate goal stop-hook --format claude   # or: codex | agy</code></pre>
      </div>
      <p>Exit codes: <code>0</code> when the goal holds, <code>1</code> when the check fails, <code>2</code> when no goal is set. On failure, <code>stop-hook</code> emits <code>{"decision":"continue"}</code> for Antigravity or <code>{"decision":"block"}</code> for Claude and Codex.</p>

      <h2>4. Behavioral Replay Harness (<code>wayslate replay</code>)</h2>
      <p><code>wayslate replay</code> executes 8 canonical sanitized regression fixtures (<code>contracts/replay-case.schema.json</code>) verifying that core structural invariants fail closed with <code>state_mutated: false</code>:</p>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Case</th><th>Invariant Verified</th><th>Fail-Closed Result</th></tr></thead>
          <tbody>
            <tr><td><code>case-01</code></td><td>Authority separation (<code>EVIDENCE != AUTHORIZATION</code>)</td><td>Blocks invalid effect/authority pairs.</td></tr>
            <tr><td><code>case-02</code></td><td>External freshness gate</td><td>Blocks <code>apply_patch</code> on <code>STALE_EXTERNAL_AUTHORITY</code>.</td></tr>
            <tr><td><code>case-03</code></td><td>Evidence claim gate</td><td>Blocks promoting <code>DEPLOYMENT_REPORTED</code> to <code>ACTIVE_IN_TARGET_RUNTIME</code> without runtime proof.</td></tr>
            <tr><td><code>case-04</code></td><td>Privacy boundary &amp; compaction</td><td>Rejects silent truncation and missing exact SHAs/reversible refs.</td></tr>
            <tr><td><code>case-05</code></td><td>Blocker handoff preflight</td><td>Refuses handing off a terminal <code>SAFETY_STOP</code>.</td></tr>
            <tr><td><code>case-06</code></td><td>Execution policy fallback</td><td>Blocks silent escalation from <code>LOW</code> local execution to <code>HIGH</code> remote GPU.</td></tr>
            <tr><td><code>case-07</code></td><td>Optimistic reconcile conflict</td><td>Detects <code>STALE_BASE_CONFLICT</code> on overlapping semantic deltas.</td></tr>
            <tr><td><code>case-08</code></td><td>ACL cross-user isolation</td><td>Denies cross-user private seat reads (<code>CROSS_USER_PRIVATE_ISOLATION</code>).</td></tr>
          </tbody>
        </table>
      </div>
    `
  },

  "fleet-rollout": {
    group: "MODULES & ARCHITECTURE",
    title: "Host Awareness, Fleet & Rollout",
    lead: "Inspect which machine you are running on, diagnose full environments, inventory multi-repo fleets, and roll out Wayslate upgrades safely.",
    html: `
      <h2>1. Host &amp; Environment Awareness (<code>wayslate where</code>)</h2>
      <p>When working across laptops, dev servers, GPU boxes, or remote containers, never assume which machine an agent is running on. Configure <code>$WAYSLATE_HOME/config/hosts.toml</code> (validated by <code>contracts/hosts.schema.json</code>) and run <code>wayslate where</code> to inspect local probes, OS identity, capabilities, and peer reachability:</p>
      <div class="code-block">
        <div class="code-head"><span>Check current host and peer capabilities</span><button class="copy-mini" data-copy aria-live="polite">Copy</button></div>
        <pre><code>wayslate where
wayslate where --json</code></pre>
      </div>

      <h2>2. Full-Environment Diagnostics (<code>wayslate doctor</code> &amp; <code>check</code>)</h2>
      <p><code>wayslate doctor</code> is a read-only semantic analyzer that catches drift before it breaks a session. It checks dangling links (excluding vendored third-party catalogs), duplicate IDs, stale indexes, capsule byte budgets, upstream locks, BYO-Storage connector manifests (and inline secrets), multi-user <code>.git/wayslate-team.toml</code> hooks/branches/worktrees, and UTF-8/LF hygiene.</p>
      <div class="code-block">
        <div class="code-head"><span>Run project and home diagnostics</span><button class="copy-mini" data-copy aria-live="polite">Copy</button></div>
        <pre><code># Diagnose the current repository
wayslate doctor .

# Diagnose both the repository AND $WAYSLATE_HOME (rules, humans.toml, provider symlinks)
wayslate doctor . --home

# Unified read-only gate (manifest + routing + lint + doctor)
wayslate check . --json</code></pre>
      </div>

      <h2>3. Multi-Repo Fleet &amp; Team Status (<code>wayslate fleet</code>, <code>team-status</code>)</h2>
      <ul>
        <li><code>wayslate fleet</code>: Generates a read-only local Git inventory across every repository registered in <code>projects.toml</code> (branch, dirty state, ahead/behind counts).</li>
        <li><code>wayslate team-status --include-remote --remote origin</code>: Compares local and remote-tracking user branches, flags divergent namesakes, and verifies per-user continuity receipts.</li>
      </ul>

      <h2>4. Release Rollouts &amp; Upgrades (<code>wayslate rollout</code>, <code>upgrade</code>)</h2>
      <p>When maintaining multiple consumer repositories on Wayslate, use an <code>adoption-registry.schema.json</code> allowlist to propagate new Wayslate releases safely without overwriting consumer-owned files:</p>
      <div class="code-block">
        <div class="code-head"><span>Preview and execute a fleet rollout</span><button class="copy-mini" data-copy aria-live="polite">Copy</button></div>
        <pre><code># Dry run across all active, non-excluded consumer repos
wayslate rollout --registry adoption-registry.json --dry-run

# Execute rollout and update registry pins
wayslate rollout --registry adoption-registry.json --update-registry

# Upgrade a single repository directly
wayslate upgrade .</code></pre>
      </div>
      <p><code>wayslate rollout</code> collects intermediate <code>CHANGELOG.md</code> upgrade notes, preserves consumer-owned files, flags merge conflicts, respects per-repo <code>merge_policy</code>, and falls back to temporary clones when a local checkout is missing.</p>

      <h2>5. Onboarding &amp; Ephemeral Cleanup (<code>onboard</code>, <code>preflight</code>, <code>clean</code>)</h2>
      <ul>
        <li><code>wayslate onboard</code>: Resumable multi-stage project onboarding emitting <code>deployment-v2</code> and deterministic <code>L0-L4</code> blueprints.</li>
        <li><code>wayslate preflight</code>: Topology-aware readiness check for <code>INDIVIDUAL_WORK</code> and <code>GIT_REVIEWED_TEAM</code>.</li>
        <li><code>wayslate clean --plan</code> / <code>--apply</code>: Explicit exact-file cleanup of ephemeral workspaces with promote-readback verification (never runs blind <code>rm -rf</code> on directory trees).</li>
      </ul>
    `
  },

  "mcp-integration": {
    group: "REFERENCE",
    title: "MCP Server & AI Clients",
    lead: "Connect Claude Desktop, Cursor, Windsurf, Zed, Codex, Copilot, OpenCode, Antigravity, or Open WebUI to Wayslate's 13 deterministic MCP tools and canonical resources.",
    html: `
      <h2>Starting the MCP server</h2>
      <p>Wayslate includes a built-in, zero-dependency Model Context Protocol (MCP) server supporting both local <code>stdio</code> transport and Streamable HTTP:</p>
      <div class="code-block">
        <div class="code-head"><span>Run Wayslate MCP server</span><button class="copy-mini" data-copy aria-live="polite">Copy</button></div>
        <pre><code># Default stdio transport (for desktop and IDE clients)
wayslate mcp

# Streamable HTTP (loopback by default; --token-env required for remote binds)
WAYSLATE_MCP_TOKEN="replace-with-strong-token" wayslate mcp --http 127.0.0.1:8765 --token-env WAYSLATE_MCP_TOKEN</code></pre>
      </div>

      <h2>All 13 MCP tools exposed</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>MCP Tool</th><th>Purpose</th></tr></thead>
          <tbody>
            <tr><td><code>wayslate_ask</code></td><td>Query the local SQLite FTS5 / BM25 index and return a byte-budgeted, cited context pack.</td></tr>
            <tr><td><code>wayslate_ask_check</code></td><td>Verify that an answer's citations match the latest pack receipt and are not stale.</td></tr>
            <tr><td><code>wayslate_slice</code></td><td>Return a Markdown outline or exact literal section/line range with SHA-256 digest (ideal for 27B/local models).</td></tr>
            <tr><td><code>wayslate_route</code></td><td>Resolve a query or project ID deterministically against <code>CONTEXT.toml</code>.</td></tr>
            <tr><td><code>wayslate_check</code></td><td>Run unified read-only checks (manifest, routing, lint, doctor).</td></tr>
            <tr><td><code>wayslate_doctor</code></td><td>Run semantic diagnostics across a repository and optionally <code>$WAYSLATE_HOME</code>.</td></tr>
            <tr><td><code>wayslate_skills_list</code></td><td>List available active skills (and optionally inactive catalog skills).</td></tr>
            <tr><td><code>wayslate_skill_read</code></td><td>Read the full <code>SKILL.md</code> body of a specific skill on demand.</td></tr>
            <tr><td><code>wayslate_learn</code></td><td>Capture a secret-scanned lesson candidate into the learning inbox.</td></tr>
            <tr><td><code>wayslate_replay</code></td><td>Run the 8 canonical behavioral replay invariants.</td></tr>
            <tr><td><code>wayslate_where</code></td><td>Report current host probes, OS identity, and configured peer reachability.</td></tr>
            <tr><td><code>wayslate_fleet</code></td><td>Return read-only Git inventory across registered repositories.</td></tr>
            <tr><td><code>wayslate_team_status</code></td><td>Compare local and remote-tracking user branches and team continuity receipts.</td></tr>
          </tbody>
        </table>
      </div>
      <p>In addition to tools, the server exposes canonical read-only MCP resources under <code>wayslate://core/*</code> and <code>wayslate://skills/*</code>.</p>

      <h2>Client configuration example (JSON)</h2>
      <div class="code-block">
        <div class="code-head"><span>Claude Desktop / Cursor / Windsurf / Zed MCP config</span><button class="copy-mini" data-copy aria-live="polite">Copy</button></div>
        <pre><code>{
  "mcpServers": {
    "wayslate": {
      "command": "wayslate",
      "args": ["mcp"]
    }
  }
}</code></pre>
      </div>

      <h2>Optional Terminal Client: GenX (<code>clients/genx/</code>)</h2>
      <p><code>clients/genx</code> is an optional terminal client implementing the Generation 10 <code>PreDisplayController</code>. Every model answer is published only after a verified compare-and-swap (CAS) checkpoint and readback, or after verifying that the turn requires no writes.</p>
      <div class="code-block">
        <div class="code-head"><span>GenX basic commands</span><button class="copy-mini" data-copy aria-live="polite">Copy</button></div>
        <pre><code># Default adapter is Claude Code; set GENX_ADAPTER=codex for Codex
clients/genx/genx init --scope sandbox-demo
clients/genx/genx ask "What is recorded for this scope?"
clients/genx/genx chat
clients/genx/genx grant work off     # revoke write grant while preserving stored context
clients/genx/genx reconcile          # complete partial write after restoring grant</code></pre>
      </div>
    `
  },

  "tools-reference": {
    group: "REFERENCE",
    title: "Deterministic Tools & Guards",
    lead: "Complete catalog of all 36 deterministic Python engines in tools/ and 10 cooperative Git guards in modules/team/tools/.",
    html: `
      <h2>Why deterministic tools instead of prompts?</h2>
      <p>Prompts are advisory; models forget rules under long context windows. Wayslate puts every critical invariant (routing, freshness, secret scanning, privacy projection, slicing, citation checking, and Git branch ownership) into zero-dependency Python modules that fail closed.</p>

      <h2>1. Routing, Discovery &amp; Context Compilation (<code>tools/</code>)</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Tool</th><th>Purpose</th></tr></thead>
          <tbody>
            <tr><td><code>route_context.py</code></td><td>Deterministic project and task routing against <code>CONTEXT.toml</code>.</td></tr>
            <tr><td><code>bounded_discovery.py</code></td><td>Read-only enrollment hints from one explicitly approved directory.</td></tr>
            <tr><td><code>context_compiler.py</code></td><td>Gen11 adaptive context compiler: pure, non-authorizing planning over host-bound snapshots.</td></tr>
            <tr><td><code>context_slice.py</code></td><td>Deterministic, literal Markdown capsule slicer with verified line bounds and SHA-256 digests.</td></tr>
            <tr><td><code>phase_context_plan.py</code></td><td>Phase-scoped section pointer planner for bounded-context runs.</td></tr>
            <tr><td><code>output_profile.py</code></td><td>Output token profiles and delta-first compaction verifier (forbids silent truncation).</td></tr>
            <tr><td><code>partition_evidence.py</code></td><td>Partitions JSON arrays or JSONL streams into byte-bounded chunks.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>2. Authority, Evidence, Freshness &amp; Privacy Gates (<code>tools/</code>)</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Tool</th><th>Purpose</th></tr></thead>
          <tbody>
            <tr><td><code>authority_workspace.py</code></td><td>Authority-first routing and operator-selected executors.</td></tr>
            <tr><td><code>evidence_claim_gate.py</code></td><td>Fail-closed gate preventing promotion of administrative reports into runtime claims.</td></tr>
            <tr><td><code>evidence_contracts.py</code></td><td>Validates bounded evidence contracts using built-in read-only local probes.</td></tr>
            <tr><td><code>work_context_freshness.py</code></td><td>Provider-neutral <code>WorkContext</code> freshness gate (<code>STABLE</code>, <code>REVISION_BOUND</code>, <code>RUNTIME_SNAPSHOT</code>, <code>VOLATILE</code>).</td></tr>
            <tr><td><code>source_coherence.py</code></td><td>Inspects Git source/remote topology and gates material source actions.</td></tr>
            <tr><td><code>response_checkpoint.py</code></td><td>Deterministic response checkpoint independent of provider or topology.</td></tr>
            <tr><td><code>context_epoch.py</code></td><td>Pure <code>uint64</code> context epoch codec and monotonic transition verifier.</td></tr>
            <tr><td><code>privacy_project.py</code></td><td>Projects structured JSON without rewriting immutable commit/hash provenance.</td></tr>
            <tr><td><code>synthetic_answer_citation_gate.py</code></td><td>Literal citation coverage and staleness checker for retrieved answers.</td></tr>
            <tr><td><code>eval_integrity.py</code></td><td>Checks evaluation bundles against independent holdout pins.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>3. Diagnostics, Hygiene, Packaging &amp; Lifecycle (<code>tools/</code>)</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Tool</th><th>Purpose</th></tr></thead>
          <tbody>
            <tr><td><code>manifest_check.py</code></td><td>Validates <code>MANIFEST.toml</code> and scans the tree for secrets or private markers. Run before every commit.</td></tr>
            <tr><td><code>context_doctor.py</code></td><td>Read-only semantic diagnostics for projects, storage connectors, team state, and <code>$WAYSLATE_HOME</code>.</td></tr>
            <tr><td><code>context_lint.py</code></td><td>Read-only mechanical checks for context repositories.</td></tr>
            <tr><td><code>structured_index_check.py</code></td><td>Verifies declared structured-index row counts in <code>CONTEXT.toml</code>.</td></tr>
            <tr><td><code>storage_connector.py</code></td><td>Stdlib validator for <code>wayslate-storage-connector/v1</code> manifests.</td></tr>
            <tr><td><code>replay_harness.py</code></td><td>Runs the 8 canonical behavioral regression invariants.</td></tr>
            <tr><td><code>task_threads.py</code></td><td>Atomic project/<code>WorkContext</code> task thread ledger.</td></tr>
            <tr><td><code>handoff_preflight.py</code></td><td>Four-part Active Blocker Protocol and handoff manifest verifier.</td></tr>
            <tr><td><code>execution_plan.py</code></td><td>Lowest-sufficient execution plan and policy composer without mandatory <code>SeatContext</code>.</td></tr>
            <tr><td><code>onboarding.py</code></td><td>Resumable first-run onboarding and deterministic <code>L0-L4</code> blueprint generator.</td></tr>
            <tr><td><code>ephemeral_workspace.py</code></td><td>Explicit cleanup of individually owned scratch files (never blind directory trees).</td></tr>
            <tr><td><code>host_awareness.py</code></td><td>Reports configured local host observations and peer reachability.</td></tr>
            <tr><td><code>fleet_dashboard.py</code></td><td>Read-only local Git inventory from a <code>projects.toml</code> registry.</td></tr>
            <tr><td><code>peer_drift.py</code></td><td>Pure, read-only classification of peer Git drift evidence.</td></tr>
            <tr><td><code>framework_evolution.py</code></td><td>Observes and classifies semantic framework evolution channels.</td></tr>
            <tr><td><code>rollout_upgrade.py</code></td><td>Release rollout engine for registered consumer repositories.</td></tr>
            <tr><td><code>build_skills_index.py</code></td><td>Generates <code>SKILLS_INDEX.md</code> with direct raw GitHub URLs.</td></tr>
            <tr><td><code>build_zipapp.py</code></td><td>Builds the self-contained single-file <code>wayslate.pyz</code> zipapp.</td></tr>
            <tr><td><code>wayslate_http.py</code></td><td>Sends private request bodies and credentials strictly to the configured endpoint.</td></tr>
          </tbody>
        </table>
      </div>

      <h2>4. Cooperative Team Guards (<code>modules/team/tools/</code>)</h2>
      <div class="doc-table-wrap">
        <table>
          <thead><tr><th>Tool</th><th>Purpose</th></tr></thead>
          <tbody>
            <tr><td><code>cooperative_branch_guard.py</code></td><td>Checks single-checkout, provider identity, and contributor <code>user/&lt;login&gt;</code> branch ownership.</td></tr>
            <tr><td><code>cooperative_mr.py</code></td><td>Previews and creates draft PRs/MRs and verifies exact-commit human review evidence.</td></tr>
            <tr><td><code>forge.py</code></td><td>Authenticated GitHub and GitLab REST operations for team workflows.</td></tr>
            <tr><td><code>goal_check.py</code></td><td>Tracks bounded goals through declarative local file checks.</td></tr>
            <tr><td><code>install_cooperative_hooks.py</code></td><td>Installs clone-local Git hooks backed by a committed tool snapshot.</td></tr>
            <tr><td><code>pre_push_check.py</code></td><td>Guards Git pushes and reports task and receipt advisories for the pushed commit.</td></tr>
            <tr><td><code>single_checkout.py</code></td><td>Verifies the repository has exactly one registered primary checkout.</td></tr>
            <tr><td><code>team_common.py</code></td><td>Shared configuration, Git inspection, and local state helpers.</td></tr>
            <tr><td><code>team_receipt.py</code></td><td>Publishes optional, self-reported continuity receipts for the authenticated contributor.</td></tr>
            <tr><td><code>write_authorization_check.py</code></td><td>Evaluates a bounded repository write intent against a human approval record.</td></tr>
          </tbody>
        </table>
      </div>
    `
  }
};
