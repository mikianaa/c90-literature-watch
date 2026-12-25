import unittest
from literature.ledger import fresh, merge

def hit(url, **extra):
    return dict(source="arxiv", title="Covering systems", url=url, published="2026-12-01",
                updated="2026-12-01", authors=["Example"], **extra)

def snap(rows, when="2026-12-25T00:00:00+00:00", health=None):
    return dict(generated_at=when, candidates=rows, source_status=health or [])

class LedgerTests(unittest.TestCase):
    def test_versions_and_idempotence(self):
        row = hit("https://arxiv.org/abs/2612.12345v1")
        l, d = merge(fresh(), snap([row]))
        self.assertEqual(len(d["new_work_ids"]), 1)
        same, delta = merge(l, snap([row]))
        self.assertEqual(l, same)
        self.assertEqual(delta["revised_work_ids"], [])
        v2 = dict(row, url="https://arxiv.org/pdf/2612.12345v2.pdf", updated="2026-12-26")
        nxt, d = merge(l, snap([v2], "2026-12-26T00:00:00+00:00"))
        self.assertEqual(list(l["works"]), list(nxt["works"]))
        self.assertEqual(len(next(iter(nxt["works"].values()))["versions"]), 2)
        self.assertEqual(len(d["revised_work_ids"]), 1)

    def test_explicit_crosspost_and_doi(self):
        one = hit("https://arxiv.org/abs/2612.12345v1")
        two = dict(hit("https://aixiv.online/papers/1", original_url=one["url"]), source="aixiv")
        three = dict(hit("https://zenodo.org/records/123", doi="10.5281/zenodo.123"), source="zenodo")
        four = dict(hit("https://doi.org/10.5281/zenodo.123"), source="datacite")
        l, _ = merge(fresh(), snap([one, two, three, four]))
        self.assertEqual(len(l["works"]), 2)
        self.assertTrue(all(w["status"] == "metadata_only" for w in l["works"].values()))

    def test_explicit_link_merges_preexisting_entries(self):
        a = hit("https://arxiv.org/abs/2612.12345")
        b = hit("https://aixiv.online/papers/1")
        l, _ = merge(fresh(), snap([a,b]))
        self.assertEqual(len(l["works"]), 2)
        l, d = merge(l, snap([dict(b, original_url=a["url"])], "2026-12-26T00:00:00+00:00"))
        self.assertEqual(len(l["works"]), 1)
        self.assertEqual(len(d["merged_work_ids"]), 1)

    def test_partial_search_retains_history(self):
        l, _ = merge(fresh(), snap([hit("https://arxiv.org/abs/2612.12345")]))
        n, d = merge(l, snap([], "2026-12-26T00:00:00+00:00",
                              [{"source": "arxiv", "status": "failed-or-partial"}]))
        self.assertEqual(l["works"], n["works"])
        self.assertEqual(d["source_status"][0]["status"], "failed-or-partial")
        with self.assertRaises(ValueError):
            merge(n, snap([]))

    def test_titles_alone_do_not_merge(self):
        l, _ = merge(fresh(), snap([hit("https://github.com/user/repo"), hit("https://arxiv.org/abs/2612.12345")]))
        self.assertEqual(len(l["works"]), 2)

if __name__ == "__main__":
    unittest.main()
