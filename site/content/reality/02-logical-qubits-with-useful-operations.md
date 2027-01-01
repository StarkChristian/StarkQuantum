---
order: 2
question: Logical qubits with useful operations
status: early
status_label: Early
reviewed: 2026-11-08
plain: "The hardest gates have been run on encoded qubits in small experiments, but not in long computations with steady error rates."
evidence:
  - name: "Fault-tolerant execution of error-corrected quantum algorithms, Phys. Rev. X (2026), arXiv:2603.04584"
    url: https://arxiv.org/abs/2603.04584
    kind: peer-reviewed
    shows: "Small algorithms with logical T gates on trapped ions. Up to 8 logical qubits they came close to the unencoded circuits; at 9 they fell behind."
  - name: "Experimental demonstration of logical magic state distillation, Nature 645, 620 (2025), arXiv:2412.15165"
    url: https://arxiv.org/abs/2412.15165
    kind: peer-reviewed
    shows: "Distillation at distances 3 and 5 on neutral atoms gave better magic states than went in, but only after selecting runs. Without that selection the output was worse."
  - name: "Early fault-tolerant magic state synthesis with color code on a superconducting processor, arXiv:2611.00404"
    url: https://arxiv.org/abs/2611.00404
    kind: preprint
    shows: "Cultivated magic states were combined into one logical state at about 91% fidelity. A follow-up gate was chosen live, but decoding was done afterwards, and about 99% of attempts were discarded."
changes:
  - date: 2027-01-01
    summary: "Corrected three descriptions of the evidence after reading the full papers. The answer stays Early."
    note: "Evidence read in the full papers, not only the abstracts. The superconducting experiment was listed as using real-time correction; a gate was chosen live, but decoding was done afterwards. The neutral-atom distillation improved the states only after selecting runs. The trapped-ion algorithms fell behind the unencoded circuits at 9 logical qubits. The note of 8 November said only the third experiment discards most attempts; the headline figures of the second also rest on selected runs. The answer was not reviewed again and stays Early."
  - date: 2026-11-08
    summary: "Three experiments ran non-Clifford operations on logical qubits, but none kept error rates flat across deep circuits. The answer stays Early."
    note: "Reviewed 8 November, not applied. Three experiments ran non-Clifford operations on logical qubits: fault-tolerant execution of small algorithms with a logical T gate on trapped ions (arXiv:2603.04584), magic state distillation at distances 3 and 5 on neutral atoms (arXiv:2412.15165), and magic state cultivation at distance 3 on a superconducting processor (arXiv:2611.00404). The first is near break-even against unencoded circuits, and the third discards most attempts. None shows error rates that stay flat across deep circuits, or distillation at the cost in published resource estimates. The answer stays Early."
would_change_it:
  - "A universal logical gate set, including non-Clifford operations, running with error correction active throughout."
  - "Logical error rates that stay flat across a deep sequence of logical gates rather than degrading with circuit depth."
  - "Magic state distillation demonstrated at a cost consistent with published resource estimates rather than far above them."
---

Encoding a logical qubit is not the same as computing with one. This cell asks
whether logical qubits can be entangled, operated on, and kept correct while a
sequence of logical gates runs.

Small numbers of logical qubits have been prepared and operated on, and
entangling operations between them have been demonstrated. The logical error
rates involved are still high, the circuits are short, and the number of logical
qubits is in the tens at most.

The hard part is universality. Clifford operations alone are classically
simulable, so a machine restricted to them cannot outperform a laptop. Getting
past that requires non-Clifford gates, which in most architectures means magic
state distillation or a newer method such as cultivation, and both are costly.
No system has demonstrated a universal logical gate set running under continuous
error correction at a useful error rate.
