# Third-Party Notices

Wayslate bundles zero third-party runtime Python dependencies (Python 3.11+ standard library only).

The repository vendors an inactive optional skill catalog under `modules/skills-learning/catalog/` and includes adapted active skills under `modules/skills-learning/skills/` derived from the MIT-licensed upstream projects below. All original copyright notices and MIT license terms are preserved in full.

## Summary

| Component | Local Path | Upstream Repository | Pinned Commit | Copyright | License |
|---|---|---|---|---|---|
| `mattpocock/skills` | `modules/skills-learning/catalog/mattpocock/` | https://github.com/mattpocock/skills | `0cf239c83ccd814b53e8d526dd7bef0e9a49aca3` | Copyright (c) 2026 Matt Pocock | MIT ([`LICENSE`](modules/skills-learning/catalog/mattpocock/LICENSE)) |
| `cursor/plugins` (`pstack`) | `modules/skills-learning/catalog/pstack/` | https://github.com/cursor/plugins | `21fd23b108e61ccfbc99f48a07a3168dbec8e052` | Copyright (c) 2026 Lauren Tan | MIT ([`LICENSE`](modules/skills-learning/catalog/pstack/LICENSE)) |

## Adapted Active Skills Attribution

The following active skills in `modules/skills-learning/skills/` incorporate or adapt concepts from the MIT-licensed upstream works above:

- **Adapted from `mattpocock/skills` (MIT, Copyright (c) 2026 Matt Pocock):**
  `diagnose`, `tdd`, `review-change`, `agent-retro`, `handoff`, `grill`, `to-spec`.
- **Adapted from `cursor/plugins` `pstack` (MIT, Copyright (c) 2026 Lauren Tan):**
  `benchmark-checklist`, `blast-radius`, `how`, `why`, `unslop`, `create-verification`, `tune-prompt`, `review-change`, `agent-retro`, `principles`, `tdd`.

---

## Verbatim Third-Party Licenses

### 1. `mattpocock/skills` (MIT License)

```text
MIT License

Copyright (c) 2026 Matt Pocock

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### 2. `cursor/plugins` `pstack` (MIT License)

```text
MIT License

Copyright (c) 2026 Lauren Tan

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
