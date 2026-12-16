import unittest

from retrieval import Document, DocumentIndex, chunk_text, load_documents


class ChunkTextTests(unittest.TestCase):
    def test_chunks_overlap_without_losing_lines(self) -> None:
        self.assertEqual(
            chunk_text("one\ntwo\nthree\nfour", max_lines=3, overlap=1),
            ["one\ntwo\nthree", "three\nfour"],
        )

    def test_rejects_invalid_chunk_sizes(self) -> None:
        with self.assertRaises(ValueError):
            chunk_text("text", max_lines=2, overlap=2)


class DocumentIndexTests(unittest.TestCase):
    def test_search_ranks_matching_passages_and_returns_sources(self) -> None:
        index = DocumentIndex(
            [
                Document("sessions.py#chunk-1", "Session state tracks each conversation turn."),
                Document("tools.py#chunk-1", "A tool performs package lookups."),
            ]
        )

        results = index.search("conversation session state")

        self.assertEqual(results[0]["source"], "sessions.py#chunk-1")
        self.assertGreater(results[0]["score"], 0)

    def test_search_returns_no_results_for_empty_or_unmatched_queries(self) -> None:
        index = DocumentIndex([Document("agent.py#chunk-1", "An agent runs tools.")])

        self.assertEqual(index.search("   "), [])
        self.assertEqual(index.search("database schema"), [])

    def test_loader_ignores_rag_package(self) -> None:
        from pathlib import Path

        root = Path(__file__).resolve().parents[1]
        sources = {document.source for document in load_documents(root)}

        self.assertTrue(any(source.startswith("13_integrated_agent/") for source in sources))
        self.assertFalse(any(source.startswith("14_rag_agent/") for source in sources))


if __name__ == "__main__":
    unittest.main()
