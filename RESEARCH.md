# Grounding an HR answer in the handbook

### Chunking

| Unit | Advantage | Failure mode in this handbook |
| --- | --- | --- |
| Numbered section | Natural citation and policy context | Section 4.2 covers entitlement, carry-forward, payout and probation. Returning it all buries the answer. |
| Fixed window with overlap | Simple size limit and some context at the boundary | A window can split a hotel table or mix active and archived text. Overlap duplicates evidence. |
| Paragraph or labelled table row within a section | Preserves both a citable heading and the local rule | A row alone misses the next paragraph's city adjustment. The hotel lookup explicitly reads both. |

The implementation uses the third option. A section-only lookup and fixed windows were considered as design alternatives. Microsoft describes heading-aware and overlapping chunking in [Chunk documents](https://learn.microsoft.com/en-us/azure/search/vector-search-how-to-chunk-documents).

### Retrieval

| Method | Likely benefit here | Cost or limitation |
| --- | --- | --- |
| Keyword ranking such as BM25 | Preserves grade codes and specific terms. BM25 weights rare words and accounts for frequency and passage length. | “RAM” and “memory” need vocabulary expansion. |
| Vector search | Can match a paraphrase with little shared wording. | Similar policies about different grades or kinds of leave can appear close together. |
| Hybrid | Combines exact-term and semantic candidates. | Requires an embedding model and a way to combine rankings. Neither ranking establishes answerability. |

The local implementation ranks distinct terms by inverse document frequency, with heading and body match bonuses and a small synonym dictionary. It is simpler than full BM25. The vector and hybrid alternatives were compared conceptually. See [Elastic's overview of hybrid search](https://www.elastic.co/what-is/hybrid-search).

### Refusal and policy currency

Only numbered current sections and Appendix B enter the index. Worked examples are skipped so their numbers cannot replace the general rule. The retriever usually requires every content word to exist in the index and at least 80% of the question's term weight to appear in the candidate passage or its heading. Explicit override requests are refused. For separately phrased questions, both parts need evidence. Quoting a real paragraph limits invention, but a real paragraph can still be irrelevant.

### Measured accuracy

The 24 questions, citation keys and expected facts are in `tests/test_policy.py`. They use a fixed demo seed so changing the invitation email does not invalidate their answer key.

| Development-set measure | Result |
| --- | --- |
| Correct fact(s) on covered questions | 18 / 18 |
| Correct first section on covered questions | 18 / 18 |
| Correct “Please ask HR” on uncovered or override questions | 6 / 6 |
| Covered questions refused | 0 / 18 |
| All required facts, section and refusal checks | 24 / 24 |

Four initial misses included gift cards (“accept” versus “accepted”) and working outside India (“work” versus “working”). Normalization fixed these. These questions informed tuning, so the result is a development score. A separate probe, “When are laptops refreshed?”, still produced a refusal for the replacement policy in 9.2. The next experiment would reserve an independently written set before tuning, and measure incorrect assertions separately from unnecessary refusals.

### Additional regression and cross-handbook checks

A later review reproduced 11 failures on the personalized handbook, including laptop refresh wording, Chennai hotel limits, daily allowances, leave exceptions, grade-based notice periods and shared-context leave questions. Narrow intent patterns now select the relevant current passages; policy amounts remain read from the handbook. A grade-only notice question includes both probation and the applicable confirmed status because grade alone does not establish employment status.

`tests/test_stress.py` runs 17 regression/adversarial cases and the eight original sample question types on each of five generated seeds. Expected numeric facts are obtained from the unchanged generator in tests only, not in the assistant. The resulting 125 additional checks and 33 existing checks all passed (158 total). These are development/regression checks, not an independent estimate of hidden-test accuracy. Remaining risks include unfamiliar paraphrases, ambiguous contexts, unsupported city names and complex multi-clause questions.

Manual CLI follow-up: four previously missed question phrasings were reproduced and corrected. Twenty additional generated-handbook regression checks cover those exact phrasings; all 178 local tests passed. Narrow matching and unfamiliar phrasing remain limitations.
