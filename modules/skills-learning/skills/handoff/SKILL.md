---
name: handoff
description: Compact the current thread into a handoff document so another agent or a new session can continue. Use when cutting a long thread (around 500 messages), when switching agents or for "write the handoff".
---

# Handoff

Write a document that lets a new agent continue without rereading the thread.

- **Destination.** A file, never just the chat or `/tmp`. By default `$WAYSLATE_HOME/handoffs/<project>/YYYYMMDD-<topic>.md` (or another directory outside project repositories so it does not reach Git by accident). If the project defines its own place for drafts or handoffs, use that.
- **Content.** Goal and state in one line with an absolute date; decisions taken and by whom (the user's decisions are not reopened); what is missing and what blocks, with the next concrete step; what is verified and what is an assumption.
- **References, not copies.** Paths, commit hashes, issues, MRs and existing documents. Do not repeat what another artifact already captures.
- **Suggested skills.** A section with the skills the next agent should invoke.
- **Cautions.** Uncommitted work, branches, running processes and what must not be touched.
- **Redaction.** Remove keys, tokens, passwords, internal addresses and personal data. Check with `grep -nEi '(password|passwd|token|secret|api[_-]?key)' <file>` before handing it over.
- **Language.** Write it in the language the next reader needs: English for agents, the human's language (`wayslate lang`) if a person will read it.
- If the user says what the next session will focus on, aim the document at that.

Output: path, size and the lines the next agent should read first.

Adapted from `handoff` (mattpocock/skills, MIT).
