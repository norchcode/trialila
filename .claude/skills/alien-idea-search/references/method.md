# How the skill maps to the paper

Paper: "The Alien Space of Science: Sampling Coherent but Cognitively Unavailable Research Directions" (arXiv 2603.01092). Code: github.com/alejandrohdez00/alien-space-of-science.

## The idea

Good overlooked directions are combinations of known pieces that fit together but that no existing community is set up to combine. Models asked for "novel ideas" drift to popular, obvious combinations. So the model never picks combinations here: a sampler does, and the model only judges fit and writes up.

## Step by step

| Paper | This skill (any field) | Same or stand-in |
|---|---|---|
| 16,068 LLM papers | 20-60 sources Claude collects from the target field and 2-4 neighbours, each tagged with its community | Stand-in, much smaller |
| PDF -> blog -> atoms -> rated/refined atoms | Same three prompts, run by Claude | Same prompts |
| Embedding clustering + LLM-named "super-atoms" | Claude merges duplicates, names them with the paper's naming prompt | Stand-in for the clustering, same naming prompt |
| Coherence transformer (learned which atoms co-occur in real papers) | Claude scores fit 0-10 with a fixed rubric, blind to communities | Stand-in |
| Availability two-tower model (author <-> atom similarity; median of top-10 authors) | Coverage of the combination by each community (or author), median of top-t, plus how many atom pairs already appear together in one source | Stand-in |
| Fusion: (1 - beta) z(coherence) + beta z(unavailability), beta = 0.7, z over the whole pool | Same formula, same default, z over the whole pool | Same |
| Candidate pool: 1,000 draws from the coherence model, or exhaustive | Random draws (default 200) or exhaustive for small catalogues; combinations already inside one source are dropped | Stand-in |
| Write-up: RECONSTRUCTION_PROMPT sent to Gemini via API | Claude writes from the same prompt (paper route) or an adapted version (any field) | Same prompt, different writer, no API |

## What changed in this version

The write-up step no longer assumes any external model API. The script prepares filled briefs (`brief`, `brief-paper`) and Claude writes the proposals in the session. No API key, no extra bill. The paper's write-up prompt is copied verbatim into `references/prompts.md`; the any-field prompt keeps its wording and adds sections.

## Limits to state in every report

- The fit and availability stand-ins were not part of the paper's evaluation, so its results don't automatically carry over.
- Availability only knows the collected sources. A narrow source set makes combinations look more original than they are. The prior-art search is the safeguard, and its findings must appear in the write-up.
- Fit judged by a model can lean towards combinations it finds easy to explain. The rubric and the fit floor limit this but do not remove it.
- Random sampling sees only part of a large space. Re-running with another seed, or `--exhaustive` for catalogues under about 40 atoms (k = 3 gives 9,880 combinations at 40), widens it, at the cost of more fit scoring.
