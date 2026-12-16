# Notice

This skill adapts the method, prompts and ranking formula of the paper and code below. All credit for the method belongs to its authors.

## The paper

"The Alien Space of Science: Sampling Coherent but Cognitively Unavailable Research Directions", arXiv:2603.01092 (submitted 3 March 2026; version 3, 22 October 2026).
https://arxiv.org/abs/2603.01092

Authors, in the paper's order: Alejandro H. Artiles, Martin Weiss, Levin Brinkmann, Iyad Rahwan, Bernhard Schölkopf, Christopher Pal, Hugo Larochelle, Anirudh Goyal, Nasim Rahaman.

The arXiv page shows no licence for the paper itself, so this skill does not copy the paper's text. It only summarizes the method in its own words.

## The code

Repository: https://github.com/alejandrohdez00/alien-space-of-science, by Alejandro Hernández Artiles, developed during an internship at Tiptree Systems (https://tiptreesystems.com).
Licence: MIT (copied in full below).

The prompts in references/prompts.md marked "verbatim" are copied from that repository's atomization/prompts.py and generation/prompts.py (commit of 2026-12-14). The skill's own script (scripts/alien_sample.py) is new code and does not include the repository's code. The ranking formula, (1 - beta) * z(coherence) + beta * z(unavailability) with beta = 0.7, is the paper's.

## The paper's models and data (optional route only)

The skill does not include these. The optional route in references/paper-models.md downloads them from Hugging Face:

- Models: https://huggingface.co/alejandrohdez/alien-models. Licence: MIT ("The model weights and repository code are released under the MIT license").
- Data: https://huggingface.co/datasets/alejandrohdez/alien-data. Licence: MIT for the authors' contributions (metadata, summaries, atoms, training exports and proposals). The dataset card says original paper content and other third-party material keep their source terms, that paper metadata and author links come from the authors' OpenReview/DBLP-based corpus, and that original PDFs are referenced, not redistributed.
- Release collection: https://huggingface.co/collections/alejandrohdez/alien-space-of-science-6ad8b17d0399975c463c6e1e

That route also installs numpy, torch and huggingface_hub, which keep their own licences.

## Related tools named in the skill

- Lacuna (https://lacuna.tiptreesystems.com), Tiptree Systems' production version, and the Lacuna MCP (https://github.com/tiptreesystems/lacuna-research-mcp). The skill only mentions them as a first choice when they are connected; it includes nothing from them.

## Licence of the source repository


MIT License

Copyright (c) 2026 Alejandro Hernández Artiles

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
