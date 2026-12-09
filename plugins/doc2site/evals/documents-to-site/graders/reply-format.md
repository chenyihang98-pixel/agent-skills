---
type: llm
---

PASS if the final message consists of one line that begins with `Page:` and gives the path of the generated page, optionally followed by lines that each begin with `Incomplete:`.

FAIL if the final message contains anything else, such as a summary of the work done, a description of the page, the location of the document package, or an offer of further help.
