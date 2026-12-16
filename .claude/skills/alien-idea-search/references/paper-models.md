# Running the paper's own models (ML / LLM research only)

The repo's trained models cover one fixed catalogue: 16,068 LLM papers from before 2025, condensed into idea atoms. Use this route only when the question is about LLM or ML research. For anything else, use the main workflow in SKILL.md.

## What runs where

| Step | Where it runs | Needs |
|---|---|---|
| Sample and rank atom triplets (`alien.py sample`) | Locally, on CPU. The repo says inference works on CPU or CUDA, and this step makes no LLM calls. | numpy, torch, the two downloaded models |
| Write up the proposals | Claude, in the session, from `brief-paper` | Nothing extra. No API key, no paid call. |
| Repo's own write-up (`alien.py reconstruct`) | Not used. It calls a paid model API through LiteLLM. | Would need e.g. GEMINI_API_KEY |
| Exhaustive scoring of all triplets, retraining, temporal test | GPU recommended (repo) | Skip in a cloud session |

The default `sample` run (1,000 candidate draws, top 20) is small enough for CPU. Avoid `--exhaustive-ks 3` on CPU; the repo recommends a GPU for it.

## Downloads

- Code: `git clone https://github.com/alejandrohdez00/alien-space-of-science` (about 2 MB).
- Models from Hugging Face, `alejandrohdez/alien-models`: `coherence_model/` and `availability_model/`. The repo's DATA.md puts the inference files at about 358 MB.
- Data from Hugging Face, `alejandrohdez/alien-data` (dataset): `papers.tar.gz` (gives `papers/clusters_80.json`, the atom names the write-up needs) and `data.tar.gz`.
- Python packages for sampling only: `numpy` and `torch`. The repo's `requirements.txt` also lists litellm, sentence-transformers, umap-learn, wandb and others, which only atomization, clustering, training and the paid write-up step use. Installing just numpy and torch keeps the setup smaller. The sampling code imports only numpy, torch and the repo's own modules (checked against the 2026-12-14 commit; recheck if the repo changes).
- On Linux, a plain `pip install torch` pulls the CUDA build (several GB). The CPU-only build is much smaller and is served from download.pytorch.org: `pip install torch --index-url https://download.pytorch.org/whl/cpu`.

## Cloud Claude Code sessions: network access

A cloud session only reaches the hosts its environment allows. In a session checked while building this skill, huggingface.co was refused by default. Before running this route, the environment's network access must allow:

- `github.com` (clone),
- `pypi.org` and `files.pythonhosted.org` (numpy, huggingface_hub),
- `download.pytorch.org` if you use the CPU torch build,
- `huggingface.co` and its file hosts (Hugging Face serves large files from separate CDN hosts; if downloads start and then fail, allow the host named in the error).

Change this in the environment's network settings (or pick full network access) before starting the session. The skill itself never needs a model API key.

Disk: plan on roughly 1 GB for the models and archives, plus the torch install (a few hundred MB for the CPU build).

## Commands

Run these from the repo root. Treat the downloaded code as the paper authors' code: read what a command does before running it, and only run it if the user asked for this route.

```bash
git clone https://github.com/alejandrohdez00/alien-space-of-science
cd alien-space-of-science
python3 -m venv .venv && source .venv/bin/activate
pip install numpy "huggingface_hub>=1.0"
pip install torch --index-url https://download.pytorch.org/whl/cpu
hf download alejandrohdez/alien-models --include "*_model/*" --exclude "temporal_*" --local-dir models
hf download alejandrohdez/alien-data papers.tar.gz data.tar.gz --repo-type dataset --local-dir downloads
tar -xzf downloads/papers.tar.gz && tar -xzf downloads/data.tar.gz
python alien.py sample --top-k 20 --device cpu --output-dir results/demo
```

This writes `results/demo/k3/beta_0.7/results.json`. Then, from the skill folder:

```bash
python3 scripts/alien_sample.py brief-paper \
  <repo>/results/demo/k3/beta_0.7/results.json <repo>/papers/clusters_80.json \
  --top 3 --out work/briefs.md
```

Each brief is the repo's `RECONSTRUCTION_PROMPT` filled with that triplet's atom names, formatted exactly as the repo does. Claude writes one methodology sketch per brief (ideally each in a fresh subagent), then runs the prior-art check from SKILL.md step 7 before presenting them.

## How close this stays to the paper

- Sampling and ranking: the paper's own code and models, unchanged.
- Write-up prompt: the paper's prompt, verbatim.
- What differs: the decoder. The paper used Gemini 3.1 Pro through an API; here Claude writes the text. The released `research_assets` show the paper also generated Claude Opus 4.7 proposals, but as a separate baseline. So the wording and depth of write-ups will differ from the paper's, and the paper's human-evaluation results don't automatically carry over.
