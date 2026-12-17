import json
import tempfile
import unittest
from pathlib import Path

from app import auth
from app.config import Settings
from app.ingestion.chunker import split_text
from app.ingestion.loaders import SUPPORTED, load_file
from app.ingestion.pipeline import run_ingest
from app.retrieval.chunk_store import ChunkStore
from app.retrieval.retriever import Retriever
from app.retrieval.text import detect_lang, tokenize
from scripts import make_sample_data
from scripts.eval_retrieval import evaluate


class TextTests(unittest.TestCase):
    def test_lang(self):
        self.assertEqual(detect_lang("Ai là chủ tịch ngân hàng?"), "vi")
        self.assertEqual(detect_lang("Who is the chairman?"), "en")
        self.assertEqual(detect_lang("ປະທານສະພາບໍລິຫານແມ່ນໃຜ"), "lo")

    def test_tokenize_accent_and_lao(self):
        self.assertIn("lai", tokenize("Lãi suất"))
        self.assertTrue(any(len(t) == 2 and "\u0e80" <= t[0] <= "\u0eff" for t in tokenize("ປະທານ")))


class ChunkerTests(unittest.TestCase):
    def test_small_text_single_chunk(self):
        self.assertEqual(split_text("abc", 100, 10), ["abc"])

    def test_respects_limit_and_overlap(self):
        text = "\n\n".join(f"Đoạn số {i}. " + "nội dung " * 20 for i in range(12))
        chunks = split_text(text, 500, 120)
        self.assertGreater(len(chunks), 3)
        self.assertTrue(all(len(c) <= 500 + 20 for c in chunks))

    def test_table_rows_not_split_midway(self):
        rows = [f"Mã: KH{i:04d} | Tên: Khách {i}" for i in range(80)]
        chunks = split_text("\n".join(rows), 300, 100, table=True)
        self.assertEqual(sum(c.count("\n") + 1 for c in chunks), 80)  # không trùng, không mất dòng

    def test_lao_without_spaces_hard_split(self):
        chunks = split_text("ກ" * 2500, 900, 0)
        self.assertTrue(all(len(c) <= 900 for c in chunks))


class AuthTests(unittest.TestCase):
    def test_password_and_token(self):
        rec = auth.hash_password("s3cret")
        self.assertTrue(auth.verify_password("s3cret", rec))
        self.assertFalse(auth.verify_password("wrong", rec))
        tok = auth.make_token("k", "u", "hr", "U", 1)
        self.assertEqual(auth.read_token("k", tok)["role"], "hr")
        self.assertIsNone(auth.read_token("other-key", tok))
        self.assertIsNone(auth.read_token("k", tok[:-2] + "xx"))


class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = Path(cls.tmp.name)
        import sys
        sys.argv = ["x", "--out", str(root / "data"), "--no-users"]
        make_sample_data.main()
        cls.s = Settings(data_dir=root / "data", storage_dir=root / "storage", retrieval_mode="lexical")
        cls.chunks = ChunkStore(cls.s.storage_dir / "chunks.jsonl")
        cls.report = run_ingest(cls.s, cls.chunks)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_every_format_loads(self):
        self.assertEqual(self.report["errors"], [])
        for ext in (".md", ".txt", ".csv", ".json", ".html", ".xlsx", ".docx", ".pdf", ".pptx"):
            self.assertIn(ext, self.report["formats"], ext)
        self.assertTrue(set(self.report["formats"]) <= SUPPORTED)

    def test_access_levels_from_folder(self):
        by_access = {r["access"] for r in self.chunks.chunks.values()}
        self.assertEqual(by_access, {"public", "internal", "hr", "customers"})

    def test_incremental_ingest(self):
        rep = run_ingest(self.s, self.chunks)
        self.assertEqual(rep["added"] + rep["updated"], [])
        f = self.s.data_dir / "public" / "tam_thoi.txt"   # file riêng, không đụng dữ liệu của test khác
        f.write_text("Thông báo tạm thời để test nạp tăng dần.", encoding="utf-8")
        rep = run_ingest(self.s, self.chunks)
        self.assertEqual(len(rep["added"]), 1)
        f.write_text(f.read_text(encoding="utf-8") + "\nThêm dòng mới.", encoding="utf-8")
        rep = run_ingest(self.s, self.chunks)
        self.assertEqual(len(rep["updated"]), 1)
        f.unlink()
        rep = run_ingest(self.s, self.chunks)
        self.assertEqual(rep["removed"], ["public/tam_thoi.txt"])

    def test_retrieval_and_permissions(self):
        questions = json.loads((Path(__file__).parent / "eval_questions.json").read_text(encoding="utf-8"))
        r = Retriever(self.s, self.chunks)
        ok, n = evaluate(self.s, r, questions, verbose=True)
        self.assertEqual(ok, n)


if __name__ == "__main__":
    unittest.main()
