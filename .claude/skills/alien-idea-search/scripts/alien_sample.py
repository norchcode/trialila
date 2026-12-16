#!/usr/bin/env python3
"""Sampling, ranking and write-up briefs for the alien-idea-search skill.

Plain Python 3.9+, standard library only. No network, no API keys, CPU only.

Subcommands
  sample   catalogue.json -> candidates.json + fit_sheet.md
           Draws random k-atom combinations (or all of them with --exhaustive).
  score    catalogue.json + candidates.json + fit.json -> ranked.json
           Adds availability from who-holds-what metadata and ranks with the
           paper's formula: (1 - beta) * z(fit) + beta * z(unavailability).
  brief    ranked.json + catalogue.json -> briefs.md
           Fills the write-up prompt for the top combinations so Claude can
           write each proposal itself, in the session.
  brief-paper  results.json + clusters_80.json -> briefs.md
           Same, for output of the original repo's `alien.py sample`
           (paper's own models). Uses the paper's prompt verbatim.

Catalogue format (catalogue.json)
  {
    "question": "what the user wants ideas for",
    "sources": [
      {"id": "s1", "title": "...", "community": "audio DSP",
       "authors": ["optional", "names"], "year": 2024, "url": "optional"}
    ],
    "atoms": [
      {"id": "a1", "text": "self-contained idea atom", "sources": ["s1", "s4"]}
    ]
  }

fit.json maps candidate id -> fit score (0-10), e.g. {"c0001": 7, "c0002": 3}.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import random
import statistics
import sys
from pathlib import Path

PROMPTS_FILE = Path(__file__).resolve().parent.parent / "references" / "prompts.md"


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

def load_json(path: str | Path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def dump_json(obj, path: str | Path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, indent=2, ensure_ascii=False)
        f.write("\n")


def die(msg: str) -> None:
    sys.stderr.write(f"error: {msg}\n")
    raise SystemExit(2)


def zscore(values: list[float]) -> list[float]:
    """Population z-score over the whole candidate pool, as in the paper."""
    if not values:
        return []
    mean = statistics.fmean(values)
    std = statistics.pstdev(values)
    if std <= 0:
        return [0.0 for _ in values]
    return [(v - mean) / std for v in values]


def validate_catalogue(cat: dict) -> tuple[dict, dict]:
    if not isinstance(cat, dict) or "atoms" not in cat or "sources" not in cat:
        die("catalogue needs 'sources' and 'atoms' lists")
    sources = {}
    for s in cat["sources"]:
        sid = str(s.get("id", "")).strip()
        if not sid:
            die("every source needs an 'id'")
        if sid in sources:
            die(f"duplicate source id {sid}")
        if not str(s.get("community", "")).strip():
            die(f"source {sid} has no 'community'")
        sources[sid] = s
    atoms = {}
    for a in cat["atoms"]:
        aid = str(a.get("id", "")).strip()
        if not aid:
            die("every atom needs an 'id'")
        if aid in atoms:
            die(f"duplicate atom id {aid}")
        if not str(a.get("text", "")).strip():
            die(f"atom {aid} has no 'text'")
        srcs = [str(x) for x in a.get("sources", [])]
        if not srcs:
            die(f"atom {aid} lists no sources")
        for sid in srcs:
            if sid not in sources:
                die(f"atom {aid} cites unknown source {sid}")
        atoms[aid] = {**a, "id": aid, "sources": srcs}
    return sources, atoms


def holders_for(sources: dict, atoms: dict, unit: str) -> dict[str, set[str]]:
    """Repertoire of each holder: the atoms that appear in its sources.

    unit='community' groups by source community; unit='author' by author name
    (falls back to community for sources without authors).
    """
    rep: dict[str, set[str]] = {}
    for aid, a in atoms.items():
        for sid in a["sources"]:
            s = sources[sid]
            names = []
            if unit == "author" and s.get("authors"):
                names = [f"author:{n}" for n in s["authors"]]
            else:
                names = [f"community:{s['community']}"]
            for n in names:
                rep.setdefault(n, set()).add(aid)
    return rep


# --------------------------------------------------------------------------
# sample
# --------------------------------------------------------------------------

def cmd_sample(args) -> None:
    cat = load_json(args.catalogue)
    sources, atoms = validate_catalogue(cat)
    ids = sorted(atoms)
    k = args.k
    if len(ids) < k:
        die(f"need at least {k} atoms, catalogue has {len(ids)}")
    total = math.comb(len(ids), k)
    rng = random.Random(args.seed)

    # Skip combinations that one single source already contains: those are
    # existing work, not candidates.
    def inside_one_source(combo) -> bool:
        common = set(atoms[combo[0]]["sources"])
        for aid in combo[1:]:
            common &= set(atoms[aid]["sources"])
        return bool(common)

    combos: list[tuple[str, ...]] = []
    if args.exhaustive or total <= args.n:
        combos = [c for c in itertools.combinations(ids, k) if not inside_one_source(c)]
        rng.shuffle(combos)
        combos = combos[: args.n] if not args.exhaustive else combos
    else:
        seen = set()
        tries = 0
        while len(combos) < args.n and tries < args.n * 50:
            tries += 1
            c = tuple(sorted(rng.sample(ids, k)))
            if c in seen or inside_one_source(c):
                continue
            seen.add(c)
            combos.append(c)
    if not combos:
        die("no candidate combinations left (every combination sits inside one source)")

    width = max(4, len(str(len(combos))))
    candidates = [
        {"id": f"c{i:0{width}d}", "atoms": list(c)} for i, c in enumerate(combos, start=1)
    ]
    out = {
        "question": cat.get("question", ""),
        "k": k,
        "seed": args.seed,
        "possible_combinations": total,
        "candidates": candidates,
    }
    dump_json(out, args.out)

    # Fit sheet: atom texts only, no community or novelty hints, so the fit
    # judgement stays blind to availability (as in the paper's coherence model).
    lines = [
        "# Fit scoring sheet",
        "",
        "Score each combination 0-10 for FIT ONLY: could one coherent piece of work",
        "use all of these pieces together, each doing a real job? Do not reward or",
        "punish novelty, popularity, or which field a piece comes from.",
        "Use the rubric in references/prompts.md (Fit rubric).",
        "",
        "Write the scores to fit.json as {\"c0001\": 7, ...}.",
        "",
    ]
    for c in candidates:
        lines.append(f"## {c['id']}")
        for aid in c["atoms"]:
            lines.append(f"- {atoms[aid]['text']}")
        lines.append("")
    Path(args.sheet).write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(candidates)} candidates (of {total} possible) -> {args.out}")
    print(f"fit sheet -> {args.sheet}")


# --------------------------------------------------------------------------
# score
# --------------------------------------------------------------------------

def availability(combo: list[str], atoms: dict, rep: dict[str, set[str]], top_t: int) -> dict:
    """Stand-in for the paper's availability model.

    Paper: availability = median of the top-10 author cosine similarities to
    the atom set. Here each holder (community or author) gets a coverage score,
    the share of the combination it already holds; we take the median of the
    top-t coverages. A second term counts how many atom pairs already appear
    together in one source. Higher = more available (more obvious).
    """
    k = len(combo)
    cover = sorted((len(set(combo) & atoms_held) / k for atoms_held in rep.values()), reverse=True)
    top = cover[:top_t] if cover else [0.0]
    holder_cov = statistics.median(top)
    pairs = list(itertools.combinations(combo, 2))
    together = sum(
        1 for a, b in pairs if set(atoms[a]["sources"]) & set(atoms[b]["sources"])
    )
    pair_cooc = together / len(pairs) if pairs else 0.0
    best = cover[0] if cover else 0.0
    return {
        "availability": 0.7 * holder_cov + 0.3 * pair_cooc,
        "holder_coverage_median": holder_cov,
        "best_holder_coverage": best,
        "pairs_seen_together": together,
        "pairs_total": len(pairs),
    }


def cmd_score(args) -> None:
    cat = load_json(args.catalogue)
    sources, atoms = validate_catalogue(cat)
    cand = load_json(args.candidates)
    fit = load_json(args.fit)
    if not 0 <= args.beta <= 1:
        die("beta must be between 0 and 1")
    rep = holders_for(sources, atoms, args.unit)

    rows = []
    missing = []
    for c in cand["candidates"]:
        if c["id"] not in fit:
            missing.append(c["id"])
            continue
        f = float(fit[c["id"]])
        if not 0 <= f <= 10:
            die(f"fit score for {c['id']} must be 0-10")
        av = availability(c["atoms"], atoms, rep, args.top_t)
        rows.append({"id": c["id"], "atoms": c["atoms"], "fit": f, **av})
    if missing:
        sys.stderr.write(
            f"warning: {len(missing)} candidates have no fit score and were left out "
            f"(first: {', '.join(missing[:5])})\n"
        )
    if not rows:
        die("no scored candidates")

    z_fit = zscore([r["fit"] for r in rows])
    z_unav = zscore([-r["availability"] for r in rows])
    for r, zf, zu in zip(rows, z_fit, z_unav):
        r["z_fit"] = zf
        r["z_unavailability"] = zu
        r["fusion"] = (1 - args.beta) * zf + args.beta * zu
        if r["fit"] < args.min_fit:
            r["fusion"] = float("-inf")  # hard floor: incoherent sets never rank
    rows.sort(key=lambda r: (-r["fusion"], r["id"]))
    for i, r in enumerate(rows, start=1):
        r["rank"] = i
        if r["fusion"] == float("-inf"):
            r["fusion"] = None

    # Which holders own which pieces, for the write-up.
    def who_holds(aid: str) -> list[str]:
        return sorted({sources[s]["community"] for s in atoms[aid]["sources"]})

    for r in rows:
        r["holders"] = {aid: who_holds(aid) for aid in r["atoms"]}

    out = {
        "question": cand.get("question", cat.get("question", "")),
        "config": {
            "beta": args.beta,
            "fusion_formula": "(1 - beta) * z(fit) + beta * z(unavailability)",
            "availability_unit": args.unit,
            "top_t": args.top_t,
            "min_fit": args.min_fit,
            "pool_size": len(rows),
            "note": "Fit = Claude's blind judgement; availability = stand-in from source metadata, not the paper's trained models.",
        },
        "ranked": rows,
    }
    dump_json(out, args.out)
    print(f"ranked {len(rows)} candidates at beta={args.beta} -> {args.out}")
    for r in rows[: min(10, len(rows))]:
        fus = "below fit floor" if r["fusion"] is None else f"{r['fusion']:+.2f}"
        print(f"  #{r['rank']:>3} {r['id']} fit={r['fit']:.0f} avail={r['availability']:.2f} score={fus}")


# --------------------------------------------------------------------------
# write-up briefs (Claude writes the proposals; no API call)
# --------------------------------------------------------------------------

def read_prompt(name: str) -> str:
    """Pull a fenced prompt block from references/prompts.md by its marker."""
    text = PROMPTS_FILE.read_text(encoding="utf-8")
    start_marker = f"<!-- prompt:{name} -->"
    i = text.find(start_marker)
    if i < 0:
        die(f"prompt {name} not found in {PROMPTS_FILE}")
    j = text.find("```", i)
    j = text.find("\n", j) + 1
    end = text.find("\n```", j)
    return text[j:end]


def cmd_brief(args) -> None:
    cat = load_json(args.catalogue)
    sources, atoms = validate_catalogue(cat)
    ranked = load_json(args.ranked)
    template = read_prompt("field-proposal")
    picks = [r for r in ranked["ranked"] if r.get("fusion") is not None][: args.top]
    if args.ids:
        wanted = set(args.ids)
        picks = [r for r in ranked["ranked"] if r["id"] in wanted]
    if not picks:
        die("nothing to brief")
    question = ranked.get("question") or cat.get("question", "")
    parts = [
        "# Write-up briefs",
        "",
        "Claude writes each proposal itself from the brief below. One proposal per",
        "brief, ideally each in a fresh subagent so they don't borrow from each other.",
        "",
    ]
    for r in picks:
        atom_lines = []
        for n, aid in enumerate(r["atoms"], start=1):
            held = ", ".join(r["holders"].get(aid, []))
            atom_lines.append(f"{n}. {atoms[aid]['text']}  [held by: {held}]")
        prior = ""
        if args.prior_art:
            notes = load_json(args.prior_art)
            prior = notes.get(r["id"], "")
        filled = (
            template.replace("{question}", question or "(not given)")
            .replace("{atoms_text}", "\n".join(atom_lines))
            .replace("{prior_art}", prior or "(none recorded)")
        )
        parts += [
            f"## Brief {r['id']} (rank {r['rank']}, fit {r['fit']:.0f}, availability {r['availability']:.2f})",
            "",
            filled,
            "",
        ]
    Path(args.out).write_text("\n".join(parts), encoding="utf-8")
    print(f"{len(picks)} briefs -> {args.out}")


def cmd_brief_paper(args) -> None:
    res = load_json(args.results)
    clusters = load_json(args.clusters).get("clusters", {})
    template = read_prompt("paper-reconstruction")
    seqs = res.get("top_k_sequences", [])[: args.top]
    if not seqs:
        die("results.json has no top_k_sequences")
    parts = [
        "# Write-up briefs (paper's own prompt, verbatim)",
        "",
        "Claude writes each methodology sketch itself, one per brief, ideally each in",
        "a fresh subagent. The prompt text is the repository's RECONSTRUCTION_PROMPT.",
        "",
    ]
    for s in seqs:
        names = []
        for cid in s["cluster_ids"]:
            meta = clusters.get(str(cid))
            if meta is None:
                die(f"cluster {cid} not in clusters file")
            names.append(meta.get("name", ""))
        # Same formatting as generation/reconstruct.py format_super_atoms.
        atoms_text = "\n".join(f"{i}. {n}" for i, n in enumerate(names, 1))
        filled = template.replace("{super_atoms_text}", atoms_text)
        parts += [
            f"## Brief rank {s.get('rank_fused', '?')}: atoms {s['cluster_ids']} "
            f"(coherence z {s.get('z_coherence', 0):+.2f}, unavailability z {s.get('z_availability', 0):+.2f})",
            "",
            filled,
            "",
        ]
    Path(args.out).write_text("\n".join(parts), encoding="utf-8")
    print(f"{len(seqs)} briefs -> {args.out}")


# --------------------------------------------------------------------------

def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("sample", help="draw candidate combinations")
    s.add_argument("catalogue")
    s.add_argument("--k", type=int, default=3)
    s.add_argument("--n", type=int, default=200, help="candidates to draw (default 200)")
    s.add_argument("--exhaustive", action="store_true", help="keep every combination")
    s.add_argument("--seed", type=int, default=42)
    s.add_argument("--out", default="work/candidates.json")
    s.add_argument("--sheet", default="work/fit_sheet.md")
    s.set_defaults(func=cmd_sample)

    s = sub.add_parser("score", help="add availability and rank")
    s.add_argument("catalogue")
    s.add_argument("candidates")
    s.add_argument("fit")
    s.add_argument("--beta", type=float, default=0.7)
    s.add_argument("--unit", choices=["community", "author"], default="community")
    s.add_argument("--top-t", type=int, default=10, help="holders in the median (paper: 10)")
    s.add_argument("--min-fit", type=float, default=5, help="fit floor (default 5)")
    s.add_argument("--out", default="work/ranked.json")
    s.set_defaults(func=cmd_score)

    s = sub.add_parser("brief", help="fill the write-up prompt for top combinations")
    s.add_argument("ranked")
    s.add_argument("catalogue")
    s.add_argument("--top", type=int, default=5)
    s.add_argument("--ids", nargs="*", help="brief these candidate ids instead")
    s.add_argument("--prior-art", help="JSON {candidate id: prior-art notes}")
    s.add_argument("--out", default="work/briefs.md")
    s.set_defaults(func=cmd_brief)

    s = sub.add_parser("brief-paper", help="briefs from the repo's results.json")
    s.add_argument("results")
    s.add_argument("clusters", help="papers/clusters_80.json from the paper's data")
    s.add_argument("--top", type=int, default=3)
    s.add_argument("--out", default="work/briefs.md")
    s.set_defaults(func=cmd_brief_paper)

    args = p.parse_args()
    if getattr(args, "k", 3) not in (2, 3, 4):
        die("k must be 2, 3 or 4")
    args.func(args)


if __name__ == "__main__":
    main()
