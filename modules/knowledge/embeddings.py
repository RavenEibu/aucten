"""Optional local endpoint adapter contract. Lexical retrieval needs no provider."""
from typing import Protocol, Sequence


class LocalEmbeddings(Protocol):
    """Adapters own local endpoint transport and return one vector per input."""

    def embed(self, texts: Sequence[str]) -> Sequence[Sequence[float]]:
        ...
