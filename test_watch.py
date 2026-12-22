import unittest
from unittest.mock import patch
import watch

class WatchTests(unittest.TestCase):
    def test_canonical_zenodo(self):
        self.assertEqual(watch.canonical("https://zenodo.org/records/123/"),watch.canonical("https://doi.org/10.5281/zenodo.123"))
    def test_canonical_arxiv(self):
        self.assertEqual(watch.canonical("https://arxiv.org/pdf/2612.12345v2.pdf"),watch.canonical("https://arxiv.org/abs/2612.12345v1"))
    def test_scope(self):
        r=watch.candidate("hexagon","Odd distinct covering systems","https://hexagonmath.org/abs/test")
        self.assertIn("restricted", r["scope_hint"])
        self.assertIsNone(watch.candidate("github","Unrelated","https://github.com/example/thing"))
    def test_already_linked(self):
        r=watch.candidate("github","covering systems","https://github.com/a/b")
        self.assertTrue(watch.linked(r,["github.com/a/b/blob/main/readme.md"]))
        self.assertFalse(watch.linked(r,["github.com/a/bb"]))
    def test_partial_error_and_dedup(self):
        hit=watch.candidate("hexagon","Minimum modulus","https://hexagonmath.org/abs/1")
        def hits():
            yield "query",2,False,[hit,hit]
            raise OSError("network unavailable")
        with patch.object(watch,"tao_index",side_effect=OSError("index unavailable")),patch.object(watch,"hexagon",hits):
            r=watch.collect(["hexagon"])
        self.assertEqual(len(r["candidates"]),1)
        self.assertEqual(r["candidates"][0]["tao_link_check"],"index unavailable")
        self.assertEqual(r["source_status"][-1]["status"],"failed-or-partial")
        self.assertIn("network unavailable",watch.report(r))

if __name__=="__main__":
    unittest.main()
