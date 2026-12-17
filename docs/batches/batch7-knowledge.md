# Batch 7 · F-038 knowledge retrieval

Owner repositories hold the documents, skills and applied lessons. The SQLite database and last-pack receipts live under the ignored home state directory. The knowledge module handles extraction, relation resolution and retrieval. The CLI handles requester identity, receipts and lesson capture.

| Design constraint | Implementation and verification |
| --- | --- |
| Rebuildable provenance | Each chunk carries a root, relative path, line range, content digest, Git base, revision, mtime, evidence class and visibility. Deleting and rebuilding the database reproduced the synthetic pack. |
| Explicit relations | Local paths, links, unique lesson and skill identifiers, and scoped citations create directed edges. A duplicate lesson identifier removed its edge. An explicit line reference selected the second paragraph of its target. |
| Bounded retrieval | SQLite FTS5 and Python BM25 both found the entry document and its linked map. The map's own destination stayed outside the one-hop pack. An eight-unit evidence budget returned no chunks. |
| Access and portability | The synthetic shared JSON pack compared equal before and after removing the private root. Changing its owner invalidated the old configuration. Text and JSON packs can be consumed without an index or a model endpoint. |
| Evidence boundaries | The checker binds each citation to an emitted current range and reuses the synthetic gate's guarded source reader. It rejects ungrounded citation syntax, changed bytes and rewritten Git history. Semantic support requires review. |
| Learning | Apply and learn refresh the derived index. A failed refresh preserved the captured lesson and the prior transaction. Feedback and citation failures created deduplicated inbox candidates. The existing secret filter rejected a synthetic credential assignment. |

## Comparison with deterministic routing

On the fabricated Compass fixture, the existing router selected the registered manual project. Lexical lookup returned the entry document and one explicitly linked map. An unknown term produced no route and an empty pack. A duplicate registered alias produced an ambiguous route. In the relation fixture, an ambiguous lesson identifier produced no neighbor. These checks measure selection behavior on fixtures. Production latency and large-corpus relevance remain unmeasured.

## Verification

| Command | Result |
| --- | --- |
| `python3 -m unittest discover -s tests` | 270 discovered, including one opt-in real-model skip |
| `python3 -m unittest discover -s modules/team/tests` | 30 passed |
| `python3 -m unittest discover -s modules/knowledge/tests` | 12 passed |
| `python3 tools/manifest_check.py` | `OK: 14 surfaces, 57 gen10 dispositions, 0 problems` |

## Integration decisions

The CLI uses a conservative byte-based evidence budget across model tokenizers. Uncommitted content has a digest-qualified worktree citation. Concurrent questions for the same requester and audience share the most recent receipt. A future decision on named receipts would support interleaved checks. This batch supplies a branch implementation for owner review. Generic adoption and publication remain owner decisions.
