# Alien Idea Search

A Claude Code skill that finds overlooked but workable ideas, research directions and product concepts in any field.

Alien Idea Search (`alien-idea-search`) is based on the paper "The Alien Space of Science" (arXiv:2603.01092) and its MIT-licensed code.

## Contents

- [What the skill does](#what-the-skill-does)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [Repository layout](#repository-layout)
- [Credits](#credits)
- [License](#license)

## What the skill does

When people or language models are asked for "novel ideas", they tend to land on popular, obvious combinations. The paper's approach is different: the best overlooked ideas are combinations of known pieces that fit together, but that no single community is set up to combine.

Alien Idea Search follows that approach:

1. Claude collects 20 to 60 sources (papers, patents, products, write-ups) from your field and a few neighbouring fields, and tags each with the community that produced it.
2. It breaks the sources into small, self-contained "idea atoms".
3. A script, not the model, samples combinations of those atoms.
4. Claude scores how well each combination fits, without seeing where the atoms came from.
5. The script ranks combinations with the paper's formula, `(1 - beta) * z(fit) + beta * z(unavailability)` with `beta = 0.7`, so combinations that fit well and that no community already holds rise to the top.
6. Claude searches for prior art on the top picks, drops anything that already exists, and writes a short proposal for each remaining idea, with a cheap first test and the main risk.

It works for any field. Claude writes the proposals itself, so no model API key or paid API call is needed.

For questions about LLM or ML research, there is an optional route that runs the paper's own trained models on CPU. If Lacuna research tools are connected, the skill uses those first for that kind of question.

## Requirements

- [Claude Code](https://code.claude.com/docs/en/overview).
- Python 3.9 or later. The skill's script uses only the standard library, runs on CPU and makes no network calls.

The optional paper-models route also needs `numpy`, `torch` and `huggingface_hub`, about 1 GB of downloads, and network access to GitHub, PyPI and Hugging Face. See [`references/paper-models.md`](.claude/skills/alien-idea-search/references/paper-models.md).

## Installation

**For this repository:** clone it and open Claude Code in the folder. The repository is named `trialila`. Claude Code loads project skills from `.claude/skills/` automatically.

```bash
git clone https://github.com/norchcode/trialila.git
cd trialila
claude
```

**For all your projects:** copy the skill folder into your personal skills folder.

```bash
mkdir -p ~/.claude/skills
cp -r trialila/.claude/skills/alien-idea-search ~/.claude/skills/
```

## Usage

Ask Claude for unusual or non-obvious ideas, and the skill starts on its own. For example:

> Find overlooked ideas for a low-cost hearing aid that could be built from off-the-shelf parts.

> Suggest non-obvious research directions for detecting crop disease early on small farms.

Claude asks which route to use only when the topic is LLM or ML research. It works in a `work/` folder and ends with the 3 to 5 best ideas, each with a one-line pitch, the cheapest first test, the main risk, and which communities hold which pieces. The full proposals are saved in `work/proposals/`.

You can also run the script's steps yourself:

```bash
S=.claude/skills/alien-idea-search/scripts/alien_sample.py

python3 $S sample work/catalogue.json --k 3 --n 200 --seed 42
python3 $S score  work/catalogue.json work/candidates.json work/fit.json --beta 0.7
python3 $S brief  work/ranked.json work/catalogue.json --top 5 --prior-art work/prior_art.json
```

Run `python3 $S --help` for the catalogue format and every option. [`SKILL.md`](.claude/skills/alien-idea-search/SKILL.md) describes the full workflow.

## Repository layout

```
.claude/skills/alien-idea-search/
├── SKILL.md                  Workflow and rules Claude follows
├── NOTICE.md                 Full credits and the source repository's MIT licence
├── scripts/
│   └── alien_sample.py       sample, score, brief and brief-paper commands
└── references/
    ├── prompts.md            The paper's prompts and the skill's fit and write-up prompts
    ├── method.md             How each step maps to the paper, and its limits
    └── paper-models.md       Running the paper's own models (optional route)
```

## Limits

- Fit and availability scores are stand-ins for the paper's trained models, so the paper's evaluation results don't automatically carry over.
- Availability only knows the sources Claude collected. A narrow source set can make ideas look more original than they are, which is why every proposal includes a prior-art search.

## Credits

All credit for the method belongs to the paper's authors.

- **Paper:** "The Alien Space of Science: Sampling Coherent but Cognitively Unavailable Research Directions" by Alejandro H. Artiles, Martin Weiss, Levin Brinkmann, Iyad Rahwan, Bernhard Schölkopf, Christopher Pal, Hugo Larochelle, Anirudh Goyal and Nasim Rahaman. https://arxiv.org/abs/2603.01092
- **Code:** https://github.com/alejandrohdez00/alien-space-of-science by Alejandro Hernández Artiles, developed at Tiptree Systems. MIT licence.
- **Models and data** (downloaded only by the optional route): https://huggingface.co/alejandrohdez/alien-models and https://huggingface.co/datasets/alejandrohdez/alien-data. MIT for the authors' contributions; original paper content and other third-party material keep their source terms.

The prompts marked "verbatim" in [`references/prompts.md`](.claude/skills/alien-idea-search/references/prompts.md) are copied from the source repository under its MIT licence. The full notice, with the licence text, is in [`NOTICE.md`](.claude/skills/alien-idea-search/NOTICE.md).

## License

This repository's own files are released under the MIT licence; see [`LICENSE`](LICENSE).

The material adapted from the source repository, including the prompts marked "verbatim", stays under the MIT licence of Alejandro Hernández Artiles; see [`NOTICE.md`](.claude/skills/alien-idea-search/NOTICE.md).
