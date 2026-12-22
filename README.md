# C90 literature watch

A reproducible discovery workflow for the [maximum minimum modulus of a distinct covering system](https://teorth.github.io/optimizationproblems/constants/90a.html) (Tao's optimization problems, C90).

A finite distinct covering system is a finite family of residue classes with pairwise distinct integer moduli greater than 1 whose union is all of Z. The constant maximizes the minimum modulus over these systems. We are interested in **general upper and lower bounds**, including historically important superseded bounds. Search hits are not new results, proofs, or priority claims.

## Run

Requires Python 3.9+ (standard library only).

```sh
python -m unittest -v
python watch.py --out reports
python watch.py --sources hexagon github --out reports
```

For the GitHub API, optionally set a read-only `GITHUB_TOKEN` in your environment to increase the rate limit. Never commit a token. The script makes public read-only metadata requests, does not execute retrieved code, and does not submit anything to upstream.

The GitHub Actions workflow runs daily and can also be launched manually. Download the `c90-candidates` artifact on each run for a Markdown table and structured JSON. See the source health log: errors and truncations are explicit, not interpreted as zero results.

## Sources and coverage

| Source | Method |
|---|---|
| arXiv | [Atom API](https://info.arxiv.org/help/api/index.html), covering-system and minimum-modulus keywords, up to 100 recent hits |
| Zenodo and DOI literature | [DataCite REST API](https://api.datacite.org/) title queries, up to 5 pages of 100; Zenodo DOI hits identified explicitly |
| GitHub | Repository search (name, description, README), up to 100 per query |
| Hexagon | [Public works API](https://hexagonmath.org/api/v1), several topical keyword queries |
| aiXiv | [Public papers API](https://aixiv.online/about/api), several topical keyword queries |
| Tao index | Current 90a page and public open PR descriptions; URL-based possible-match labels |

For a full review, also use [Palomar](https://palomar-registry.org/), [viXra](https://vixra.org/), publisher searches, author websites, GitHub releases, and backward/forward citation tracing. These are manual follow-ups in this initial script; a repository result may contain several bound versions. The registry data endpoint was not accessible during initial development. The arXiv API may rate-limit requests; DataCite provides a separate DOI index, not equivalent coverage. A cap or source outage must not be interpreted as absence of results.

## Human review protocol

1. Compare the candidate against the current C90 table and open PRs; don't infer novelty solely from a URL match or mismatch. Deduplicate cross-postings, different versions, and already-reviewed candidates.
2. Read the primary theorem or Lean statement. Does it quantify over the general finite distinct integer covering systems? Exclude results only for odd, squarefree, prime-restricted, finite-height, or bounded reciprocal-sum families from the general bounds table.
3. Record the number and direction exactly, including strict vs. non-strict bounds (e.g., excluding all minimum moduli at least 14501 implies an integer upper bound of 14500).
4. Distinguish the date of first public availability, a timestamp on a manuscript, and later revisions. For historical entries, place them by their publication date without claiming unsupported priority.
5. Record proof status: refereed publication, preprint, self-archived artifact, formalized statement and axioms, registry decision, and any truly independent replay. Do not equate a repository's claim of verification with an independently completed check.
6. Record only substantive additions (new records or meaningful historical records), citing the original paper, theorem, DOI or pinned commit. Follow [upstream contribution guidelines](https://github.com/teorth/optimizationproblems/blob/main/CONTRIBUTING.md). For proposed edits, preserve the existing best bounds and asterisks unless supported by new evidence.
7. Have a human review the sources and proposed changes; disclose AI assistance. Never auto-open a pull request, post comments, or merge from the discovery workflow.

## Known examples for checking discovery

- MacKenzie: claimed upper bound 14500, [Lean source and paper](https://github.com/gr-mk/min-modulus-lean/tree/c4e4f0dd777335e584d916e5e88f9ea08fffac50).
- Uyar: claimed upper bound 13224, [Zenodo first version](https://doi.org/10.5281/zenodo.24852171), [Lean version](https://doi.org/10.5281/zenodo.24908412).

These are example search targets, not assertions of independent correctness. Check the latest upstream record rather than hard-coding a best bound.

The initial search tooling and documentation were AI-assisted. No mathematical discovery or independent proof verification is claimed by this repository.
