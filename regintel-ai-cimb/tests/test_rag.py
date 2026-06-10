"""RAG tests."""
from src.rag.retriever import PolicyRetriever
from src.rag.embedder import TextEmbedder

class TestRetriever:
    def test_retrieve(self):
        r = PolicyRetriever()
        results = r.retrieve("KYC")
        assert isinstance(results, list)

class TestEmbedder:
    def test_embed(self):
        e = TextEmbedder()
        v = e.embed("test")
        assert isinstance(v, list)
