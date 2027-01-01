---
order: 1
question: Stable, repeated error correction below threshold
status: early
status_label: Early
reviewed: 2026-11-08
plain: "Encoding can now make errors rarer as the code grows, on three kinds of machine, but for seconds rather than hours."
evidence:
  - name: "Quantum error correction below the surface code threshold, Nature 638, 920 (2025), arXiv:2408.13687"
    url: https://arxiv.org/abs/2408.13687
    kind: peer-reviewed
    shows: "On a superconducting processor, each step up in code distance cut the logical error rate by a factor of 2.14, decoded afterwards. Decoded live on a smaller chip, the factor was 2.0."
  - name: "Quantum error correction well below the color code threshold, arXiv:2610.24077"
    url: https://arxiv.org/abs/2610.24077
    kind: preprint
    shows: "On a trapped-ion processor, color codes of distance 3, 5 and 7 gave a factor of about 12 per step, over 20 cycles, decoded afterwards."
  - name: "A fault-tolerant neutral-atom architecture for universal quantum computation, Nature 649, 39 (2026), arXiv:2506.20661"
    url: https://arxiv.org/abs/2506.20661
    kind: peer-reviewed
    shows: "On neutral atoms, a distance-5 surface code had 2.14 times less error per round than distance 3, over four rounds, with a machine-learning decoder that also used data on lost atoms. A conventional decoder gave 1.24."
changes:
  - date: 2027-01-01
    summary: "Added how each result was decoded, and that the trapped-ion margin is wider than the others. The answer stays Early."
    note: "Evidence read in the full papers. The text said the margin below threshold is thin, which does not fit the trapped-ion result listed above it. It now says which machines that is true for. It also says which results were decoded afterwards. The answer was not reviewed again and stays Early."
  - date: 2027-01-01
    summary: "The summary now says three kinds of machine, not two. Neutral atoms were missing. The answer stays Early."
    note: "Wording and evidence corrected while making the table of experiments. A neutral-atom experiment (arXiv:2506.20661, Nature 649, 39) had shown a lower error at distance 5 than at distance 3, over four rounds, and the board did not list it. The answer was not reviewed again and stays Early."
  - date: 2026-11-08
    summary: "A trapped-ion color-code preprint (arXiv:2610.24077) shows below-threshold suppression on a second platform, but not operation over hours. The answer stays Early."
    note: "Raised 8 November, reviewed 8 November, not applied. A preprint (arXiv:2610.24077) reports below-threshold color-code operation on a trapped-ion processor at distances 3, 5 and 7, with error suppression of about 12 per distance step. That is a second platform, with a suppression factor of about 12 against 2.14 for the earlier surface-code memory (arXiv:2408.13687), but it is a preprint, it uses a different code from the surface code, and the abstract does not report operation over hours. The answer stays Early."
  - date: 2026-09-24
    note: "Raised 20 September, reviewed 24 September, not applied. The published
      below-threshold memory (arXiv:2408.13687) decodes in real time for a million cycles at
      a 1.1 microsecond cycle time, which is about one second of operation on one platform.
      The condition below asks for hours and for a second platform, so the answer stays
      Early."
would_change_it:
  - "Below-threshold operation sustained over hours rather than seconds, with the logical error rate stable throughout."
  - "The same scaling reproduced on a second hardware platform by a group with no stake in the first result."
  - "A margin below threshold wide enough that the physical-to-logical overhead falls substantially rather than marginally."
---

Below threshold means that making an error-correcting code larger makes the
encoded information *better*, not worse. It is the sign change that decides
whether any of this scales.

There is now published work in which increasing the code distance lowered the
logical error rate, on real hardware, over repeated correction cycles. That is
a genuine result and it is why this cell reads early rather than not yet. The
[table of experiments](/experiments/) gives the conditions behind each number.

What it is not is a solved problem. The demonstrations are short relative to the
duration of a real computation, they run on a small number of logical qubits,
and on superconducting and neutral-atom machines the margin below threshold is
still thin, so the overhead for a useful logical error rate remains very large. The
trapped-ion margin is much wider, but it was shown over 20 cycles, in one preprint. Sustained operation over the
timescale of an actual algorithm has not been shown.
