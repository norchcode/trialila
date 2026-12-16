---
name: alien-idea-search
description: Find overlooked but workable ideas, research directions or product concepts in any field, using the "Alien Space of Science" method (coherent but cognitively unavailable combinations). Use when the user asks for unusual, non-obvious, novel or cross-field ideas, research directions, hypotheses or concepts for a topic, product or problem. Claude writes the proposals itself, so no model API key or paid API call is needed.
---

# Alien idea search

Based on "The Alien Space of Science" (arXiv 2603.01092; code at github.com/alejandrohdez00/alien-space-of-science, MIT). The best overlooked ideas are combinations of known pieces that fit together but that no existing community is set up to combine. Models asked for "novel ideas" drift to popular, obvious combinations, so in this skill **the model never chooses the combinations**. A script samples them, Claude only judges fit and writes up.

Everything here runs inside the session: the script is standard-library Python on CPU, and **Claude writes the proposals itself**. No API key, no external model calls, no extra bill.

## Pick a route

1. **Lacuna (LLM / ML research only):** if Lacuna research tools are connected (the authors' production version over 2M+ papers), use them first and skip the rest.
2. **Paper's own models (LLM / ML research only):** the repo's trained models cover 16,068 LLM papers from before 2025. Sampling runs on CPU; Claude writes the proposals. Needs downloads and, in a cloud session, network access to GitHub, PyPI and Hugging Face. Follow `references/paper-models.md`.
3. **Any field (default):** build a small catalogue from sources Claude collects, then run the steps below.

Ask which route only if the topic is LLM/ML research and the user hasn't said; otherwise use route 3.

## Workflow (route 3)

Work in a `work/` folder next to where you run the script. Prompts are in `references/prompts.md`.

**1. Frame the question.** One line: what the ideas are for, and any hard constraints (budget, parts, skills, time). Name the target field and 2-4 neighbouring fields whose pieces might transfer.

**2. Collect 20-60 sources.** Papers, patents, products, standards, practitioner write-ups. Tag each with the **community** that produced it (a field or subfield, e.g. "hearing aids DSP", "bird acoustics"). Add authors when known; `score --unit author` can use them. Aim for at least 4 communities, none holding more than about 40% of sources.

**3. Turn sources into idea atoms.** For each source: summarize mechanism-only (prompt 1), extract atoms (prompt 2), rate and repair (prompt 3). Then merge duplicates across sources (prompt 5, naming merged atoms with prompt 4) and keep the union of their source ids. Target 25-60 atoms. Write `work/catalogue.json`:

```json
{"question": "...",
 "sources": [{"id": "s1", "title": "...", "community": "...", "authors": [], "year": 2024, "url": "..."}],
 "atoms":   [{"id": "a1", "text": "self-contained atom", "sources": ["s1", "s7"]}]}
```

**4. Sample combinations.**

```bash
python3 scripts/alien_sample.py sample work/catalogue.json --k 3 --n 200 --seed 42
```

Writes `work/candidates.json` and `work/fit_sheet.md`. Combinations that already sit inside one source are dropped. Use `--exhaustive` for small catalogues.

**5. Score fit, blind.** Read `work/fit_sheet.md` and score every candidate 0-10 with the fit rubric (prompt 6). The sheet shows atom texts only; don't look up communities while scoring and never reward novelty here. Write `work/fit.json` as `{"c0001": 7, ...}`. For large sheets, split into batches but keep one rubric.

**6. Rank.**

```bash
python3 scripts/alien_sample.py score work/catalogue.json work/candidates.json work/fit.json --beta 0.7
```

Adds availability (how much of the combination one community already holds, and which pairs already appear together) and ranks by the paper's formula `(1 - beta) * z(fit) + beta * z(unavailability)`, with z over the whole pool. Candidates below the fit floor (default 5) never rank. Higher beta favours less obvious combinations; offer 0.5 if the top results feel too far-fetched.

**7. Check prior art on the top 10.** Search for each combination (the mechanisms together, in plain words and field terms). Note the closest existing work in `work/prior_art.json` as `{"c0012": "closest: ..."}`. Drop any combination that already exists as described, and move up the next one.

**8. Write the proposals yourself.**

```bash
python3 scripts/alien_sample.py brief work/ranked.json work/catalogue.json --top 5 --prior-art work/prior_art.json
```

`work/briefs.md` holds one filled write-up prompt per combination (prompt 8, adapted from the paper's own write-up prompt). Claude writes each proposal directly from its brief, following every requirement in it. Where subagents are available, write each proposal in a fresh subagent so they don't borrow from each other; that mirrors the paper's one-call-per-proposal setup. Save them as `work/proposals/<id>.md`.

**9. Report.** Lead with the best 3-5 ideas: a one-line pitch each, the cheapest first test, the main risk, and which communities hold which pieces. Then one short paragraph on method limits from `references/method.md` (stand-in scores, source coverage). Attach or link the proposal files.

## Rules

- Never pick, add or swap combinations by hand. If the user wants a specific combination written up, do it, but say it wasn't sampled.
- Keep fit scoring blind to communities and novelty.
- Every proposal states its prior-art finding. Never call an idea new without the search in step 7.
- Don't invent numbers, datasets or product names in proposals.
- Say in the report that fit and availability are stand-ins for the paper's trained models, so the paper's evaluation results don't automatically carry over.

## Files

- `scripts/alien_sample.py`: `sample`, `score`, `brief`, `brief-paper`. Standard library only; `python3 scripts/alien_sample.py <cmd> --help`.
- `references/prompts.md`: the paper's prompts (verbatim) plus the fit rubric and the any-field write-up prompt.
- `references/method.md`: how each step maps to the paper, and limits.
- `references/paper-models.md`: running the paper's own models on CPU, downloads and cloud network needs.
- `NOTICE.md`: credit and the repository's MIT licence.
