# trialila

## Skills

### alien-idea-search

Location: `.claude/skills/alien-idea-search/`

A Claude Code skill that finds overlooked but workable ideas in any field, using the method from "The Alien Space of Science: Sampling Coherent but Cognitively Unavailable Research Directions" (arXiv:2603.01092). Claude writes the proposals itself, so no model API key is needed. See `SKILL.md` in that folder for how it works.

The default route needs no downloads. The optional route that runs the paper's own models downloads them from GitHub, PyPI and Hugging Face, so the cloud environment needs network access to those sites (see `references/paper-models.md`).

## Credits and licences

- **Paper:** Alejandro H. Artiles, Martin Weiss, Levin Brinkmann, Iyad Rahwan, Bernhard Schölkopf, Christopher Pal, Hugo Larochelle, Anirudh Goyal and Nasim Rahaman. https://arxiv.org/abs/2603.01092
- **Code:** https://github.com/alejandrohdez00/alien-space-of-science by Alejandro Hernández Artiles, developed at Tiptree Systems. MIT licence.
- **Models and data** (downloaded only by the optional route): https://huggingface.co/alejandrohdez/alien-models and https://huggingface.co/datasets/alejandrohdez/alien-data. MIT for the authors' contributions; original paper content and other third-party material keep their source terms.

The prompts marked "verbatim" in `references/prompts.md` are copied from the source repository under its MIT licence. The full notice, with the licence text, is in `.claude/skills/alien-idea-search/NOTICE.md`.
