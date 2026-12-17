"""Unit tests for the turbopuffer vector store."""

from typing import TYPE_CHECKING, Any, cast

from langchain_core.embeddings import Embeddings

from langchain_turbopuffer import TurbopufferVectorStore

if TYPE_CHECKING:
    from turbopuffer.resources import NamespacesResource


class _FakeEmbeddings(Embeddings):
    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [[float(i), float(i)] for i in range(len(texts))]

    def embed_query(self, text: str) -> list[float]:
        return [0.0, 0.0]


class _FakeNamespace:
    def __init__(self) -> None:
        self.writes: list[dict[str, Any]] = []

    def write(self, **kwargs: Any) -> None:
        self.writes.append(kwargs)


def _store() -> tuple[TurbopufferVectorStore, _FakeNamespace]:
    namespace = _FakeNamespace()
    store = TurbopufferVectorStore(
        embedding=_FakeEmbeddings(),
        namespace=cast("NamespacesResource", namespace),
    )
    return store, namespace


def test_add_texts_accepts_an_iterable_of_texts() -> None:
    store, namespace = _store()

    ids = store.add_texts(text for text in ["alpha", "beta"])

    assert len(ids) == 2
    rows = namespace.writes[0]["upsert_rows"]
    assert [row["id"] for row in rows] == ids
    assert [row["content"] for row in rows] == ["alpha", "beta"]


def test_add_texts_pairs_metadata_with_an_iterable_of_texts() -> None:
    store, namespace = _store()

    ids = store.add_texts(
        (text for text in ["alpha", "beta"]),
        metadatas=[{"lang": "en"}, {"lang": "fr"}],
    )

    assert len(ids) == 2
    rows = namespace.writes[0]["upsert_rows"]
    assert [row["lang"] for row in rows] == ["en", "fr"]
