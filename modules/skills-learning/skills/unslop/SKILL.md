---
name: unslop
description: Clean up technical prose, READMEs, notes and PR descriptions by removing typical AI filler and tics, preserving code, paths, numbers and tone, in whatever language the text is written. Run manually for "clean up this text" or /unslop.
disable-model-invocation: true
---

# Unslop

Rewrite the text to be direct, concrete and verifiable, without altering code, paths, proper names or technical claims. Keep the text's own language.

## What to remove

- Filler or courtesy openers ("Great question!", "It's important to note that...", "Hope this helps").
- Inflated AI vocabulary (*crucial*, *key*, *robust*, *comprehensive*, *landscape*, *leverage*, *empower*, *ecosystem*, *synergy*, and their equivalents in other languages) and abstract metaphors instead of the concrete mechanism.
- False contrasts ("it's not just X, it's Y") and forced lists of three.
- Bold labels that repeat the sentence that follows ("**Performance:** Performance improved...").
- Decorative emojis, unnecessary em dashes and passive hedging: use active voice, one name per concept and one idea per sentence.
- Vague claims ("an improvement is expected"): cite the real number, file or source, or cut it.
- Colloquial phrases copied verbatim from the chat and defensive privacy/NDA disclaimers in public texts (portfolio, CV, README): rephrase in a sober tone and leave sensitive data out silently, without announcing it was omitted.

Adapted from `unslop` (cursor/plugins, pstack, MIT).
