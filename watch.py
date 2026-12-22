#!/usr/bin/env python3
"""C90 public metadata discovery. A search hit is not a verified bound."""
import argparse
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

TAO = "https://raw.githubusercontent.com/teorth/optimizationproblems/main/constants/90a.md"
TOPIC = re.compile(r"covering[-\s]+(?:system|congruence|set)s?|distinct[-\s]+covering|(?:minimum|least|smallest)[-\s]+modul(?:us|i)|\bc[_ -]?90a?\b", re.I)
RESTRICTED = re.compile(r"\bodd\b|square[- ]?free|six primes|few prime factors|restricted", re.I)
TERMS = ["covering systems", "minimum modulus", "distinct covering", "covering congruences"]
SOURCES = ("github", "datacite", "arxiv", "hexagon", "aixiv")
NS = {"a": "http://www.w3.org/2005/Atom", "o": "http://a9.com/-/spec/opensearch/1.1/"}

def url(base, **params):
    return base + "?" + urllib.parse.urlencode(params)

def fetch(address):
    req = urllib.request.Request(address, headers={"User-Agent": "c90-literature-watch/0.1 (public metadata)"})
    if urllib.parse.urlsplit(address).netloc == "api.github.com" and os.environ.get("GITHUB_TOKEN"):
        req.add_unredirected_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.read().decode("utf-8")

def read_json(address):
    return json.loads(fetch(address))

def clean(s):
    return " ".join(html.unescape(re.sub(r"<[^>]*>", " ", str(s or ""))).split())

def canonical(address):
    p = urllib.parse.urlsplit(address)
    host, path = p.netloc.lower().removeprefix("www."), p.path.rstrip("/")
    if host in ("arxiv.org", "export.arxiv.org"):
        host = "arxiv.org"
        path = re.sub(r"^/(pdf|html)/", "/abs/", path)
        path = re.sub(r"\.pdf$", "", path)
        path = re.sub(r"v\d+$", "", path)
    if host == "zenodo.org":
        m = re.match(r"/(?:record|records)/(\d+)", path)
        if m:
            host, path = "doi.org", "/10.5281/zenodo." + m.group(1)
    return host + path.lower()

def candidate(source, title, link, published="", updated="", abstract="", authors=(), **extra):
    title, link = clean(title), str(link or "")
    if not title or urllib.parse.urlsplit(link).scheme not in ("http", "https"):
        return None
    if not TOPIC.search(title + " " + clean(abstract)):
        return None
    # A priority hint is based on metadata only; no result is certified or discarded.
    combined = title + " " + clean(abstract)
    direct = bool(re.search(r"covering", combined, re.I) and re.search(r"modul(?:us|i)|congruence", combined, re.I))
    return {"source":source, "title":title, "url":link, "published":str(published or ""),
            "review_priority":"covering/modulus terms" if direct and not RESTRICTED.search(title) else "related or ambiguous",
            "updated":str(updated or ""), "authors":[clean(a) for a in authors if a],
            "scope_hint":"restricted/related — inspect assumptions" if RESTRICTED.search(title) else "unclassified — inspect theorem",
            **extra}

def github():
    for q in ['"covering systems" in:name,description,readme', '"minimum modulus" in:name,description,readme', '"covering congruences" in:name,description,readme', '"least modulus" "covering" in:readme', '"distinct covering" in:name,description,readme']:
        d = read_json(url("https://api.github.com/search/repositories", q=q, sort="updated", order="desc", per_page=100))
        items = [candidate("github", r["full_name"], r["html_url"], r["created_at"], r["updated_at"], r.get("description"), [r["owner"]["login"]])
                 for r in d["items"] if r["full_name"].lower() not in ("teorth/optimizationproblems", "mikianaa/c90-literature-watch")]
        yield q, len(d["items"]), d.get("total_count",0)>len(d["items"]) or d.get("incomplete_results", False), items

def datacite():
    q = " OR ".join('titles.title:"' + t + '"' for t in TERMS + ["least modulus","smallest modulus"])
    address = url("https://api.datacite.org/dois", query=q, **{"page[size]":100})
    for page in range(1,6):
        d = read_json(address)
        items = []
        for r in d["data"]:
            a = r["attributes"]
            doi = a["doi"]
            title = (a.get("titles") or [{}])[0].get("title","")
            issued = next((x.get("date","") for x in a.get("dates",[]) if x.get("dateType")=="Issued"), "")
            items.append(candidate("zenodo" if doi.startswith("10.5281/zenodo.") else "datacite", title, "https://doi.org/"+doi,
                issued or str(a.get("publicationYear","")), a.get("updated"),
                " ".join(x.get("description","") for x in a.get("descriptions",[])), [x.get("name","") for x in a.get("creators",[])], doi=doi))
        nxt = d.get("links",{}).get("next")
        yield f"title query page {page}", len(d["data"]), bool(nxt and page==5), items
        if not nxt:
            break
        if urllib.parse.urlsplit(nxt).netloc != "api.datacite.org":
            raise ValueError("unexpected DataCite pagination host")
        address = nxt

def arxiv():
    q = " OR ".join('all:"'+t+'"' for t in TERMS+["least modulus"])
    d = ET.fromstring(fetch(url("https://export.arxiv.org/api/query",search_query=q,start=0,max_results=100,sortBy="lastUpdatedDate",sortOrder="descending")))
    entries = d.findall("a:entry",NS)
    items = []
    for e in entries:
        field = lambda name: e.findtext("a:"+name,"",NS)
        items.append(candidate("arxiv",field("title"),field("id").replace("http://","https://"),field("published"),field("updated"),field("summary"),[a.findtext("a:name","",NS) for a in e.findall("a:author",NS)]))
    total = int(d.findtext("o:totalResults",str(len(entries)),NS))
    yield q,len(entries),total>len(entries),items

def hexagon():
    for q in TERMS+["least modulus"]:
        d = read_json(url("https://hexagonmath.org/api/v1/works",q=q,limit=100))
        rows = d["works"]
        items = [candidate("hexagon",r["title"],r["links"]["record"],r.get("publishedAt"),r.get("versionCreatedAt"),r.get("abstract"),
                   [a.get("name") for a in r.get("authors",[])],version=r.get("versionNumber"),source_status=r.get("status")) for r in rows]
        yield q,len(rows),bool(d["page"].get("has_more")),items

def aixiv():
    for q in TERMS:
        d = read_json(url("https://aixiv.online/api/v1/papers",q=q,limit=100))
        rows = d["papers"]
        items = [candidate("aixiv",r["title"],r["url"],r.get("published"),r.get("updated_at"),r.get("abstract"),r.get("authors",[]),
                    source_status=r.get("reproduction_status"),withdrawn=r.get("withdrawn",False),original_url=(r.get("source") or {}).get("url")) for r in rows]
        yield q,len(rows),len(rows)>=100,items

def extract_links(s):
    return [canonical(x) for x in re.findall(r"https?://[^\s<>)\]]+",s)]

def tao_index():
    links = extract_links(fetch(TAO))
    prs = read_json(url("https://api.github.com/repos/teorth/optimizationproblems/pulls",state="open",per_page=100))
    related=[]
    for p in prs:
        body = str(p.get("title",""))+"\n"+str(p.get("body") or "")
        if TOPIC.search(body) or re.search(r"\b90a\b", body,re.I):
            related.append({"number":p["number"],"title":p["title"],"url":p["html_url"]})
            links.extend(extract_links(body))
    return links,related,len(prs)>=100

def linked(item, known):
    keys = [canonical(item["url"])]
    if item.get("original_url"):
        keys.append(canonical(item["original_url"]))
    return any(key==ref or (key.startswith("github.com/") and ref.startswith(key+"/")) for key in keys for ref in known)

def collect(sources):
    status,rows=[],{}
    known,related=[],[]
    try:
        known,related,capped=tao_index()
        status.append({"source":"tao-index","status":"ok","capped":capped})
        index_ok=True
    except (OSError,ValueError,KeyError,TypeError) as e:
        status.append({"source":"tao-index","status":"failed","error":str(e)})
        index_ok=False
    for source in sources:
        try:
            for query,raw,capped,items in globals()[source]():
                valid=[x for x in items if x is not None]
                status.append({"source":source,"query":query,"status":"ok","raw":raw,"relevant":len(valid),"capped":capped})
                for item in valid:
                    key=(item["source"],canonical(item["url"]))
                    if key not in rows or item["updated"]>rows[key]["updated"]:
                        rows[key]=item
        except (OSError,ValueError,KeyError,TypeError,ET.ParseError) as e:
            status.append({"source":source,"status":"failed-or-partial","error":str(e)})
    for item in rows.values():
        item["tao_link_check"]=("possible listed/open-PR link" if linked(item,known) else "not matched — manual review") if index_ok else "index unavailable"
    return {"generated_at":dt.datetime.now(dt.timezone.utc).isoformat(),
            "warning":"Search hits only; not verified bounds, historical priority, or a completeness claim.",
            "source_status":status,"related_open_prs":related,
            "candidates":sorted(rows.values(),key=lambda x:(x["review_priority"]=="covering/modulus terms" and x["tao_link_check"]!="possible listed/open-PR link", x["updated"] or x["published"], x["title"]),reverse=True)}

def md(s):
    return clean(s).replace("\\","\\\\").replace("|","\\|").replace("[","\\[").replace("]","\\]").replace(chr(96)," ")

def report(result):
    lines=["# C90 literature discovery — candidates for manual review","","Generated: "+result["generated_at"],"",result["warning"],"","## Source health"]
    for s in result["source_status"]:
        lines.append("- "+md(s["source"])+": "+md(s["status"])+(" (truncated)" if s.get("capped") else "")+("; "+md(s["error"]) if s.get("error") else "")+(" — "+str(s["relevant"])+" candidate hits" if "relevant" in s else ""))
    lines+=["","## Related open PRs"]
    lines+=["- ["+md(p["title"])+"]("+p["url"]+")" for p in result["related_open_prs"]] or ["- None matched by text (not proof of absence)."]
    lines+=["","## Candidates (including possible existing records)","","| Source | Date (metadata) | Title | Metadata priority | Scope hint | Link check |","|---|---|---|---|---|---|"]
    for row in result["candidates"]:
        safe_url=row["url"].replace(" ","%20").replace(")","%29").replace("|","%7C")
        lines.append("| "+md(row["source"])+" | "+md(row["published"] or "unknown")+" | ["+md(row["title"])+"]("+safe_url+") | "+md(row["review_priority"])+" | "+md(row["scope_hint"])+" | "+md(row["tao_link_check"])+" |")
    lines+=["","Manually check [Palomar](https://palomar-registry.org/) and [viXra](https://vixra.org/), publisher sites and citations for missed or updated results. See README for review protocol.",""]
    return "\n".join(lines)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--sources",nargs="+",choices=SOURCES,default=list(SOURCES))
    ap.add_argument("--out",type=Path,default=Path("reports"))
    args=ap.parse_args()
    result=collect(args.sources)
    args.out.mkdir(parents=True,exist_ok=True)
    (args.out/"candidates.json").write_text(json.dumps(result,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    (args.out/"candidates.md").write_text(report(result),encoding="utf-8")
    print(f"{len(result['candidates'])} metadata candidates — {args.out/'candidates.md'}")
    for s in result["source_status"]:
        if s["status"]!="ok":
            print(f"{s['source']}: {s['status']} — {s.get('error','')}",file=sys.stderr)
    return 0 if any(s["status"]=="ok" and s["source"]!="tao-index" for s in result["source_status"]) else 2

if __name__=="__main__":
    sys.exit(main())
