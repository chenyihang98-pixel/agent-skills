# Third-party components

doc2site ships two libraries inside `skills/doc2site/scripts/vendor/`. They are used by `build.py` when a page is generated. Neither is included in the generated page.

| Component | Version | License | Source |
|---|---|---|---|
| mistune | 3.1.2 | BSD-3-Clause, Copyright (c) 2014 Hsiaoming Yang | https://github.com/lepture/mistune |
| latex2mathml | 3.81.1 | MIT, Copyright (c) 2016 Ronie Martinez | https://github.com/roniemartinez/latex2mathml |

latex2mathml includes `unimathsymbols.txt`, Copyright (c) 2011 Günter Milde, distributed unmodified under the LaTeX Project Public License, version 1.3 or later (http://www.latex-project.org/lppl.txt).

Both libraries are included unmodified. The full license texts are in `skills/doc2site/scripts/vendor/LICENSES/`.
