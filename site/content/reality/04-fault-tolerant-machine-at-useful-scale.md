---
order: 4
question: Fault-tolerant machine at useful scale
status: not-yet
status_label: Not yet
reviewed: 2026-11-08
plain: "No such machine exists. Experiments on this board used at most a few hundred physical qubits. The smallest estimate for breaking an elliptic curve needs about 10,000, running for almost three years."
evidence:
  - name: "Fault-tolerant execution of error-corrected quantum algorithms, Phys. Rev. X (2026), arXiv:2603.04584"
    url: https://arxiv.org/abs/2603.04584
    kind: peer-reviewed
    shows: "The largest circuits used 12 logical qubits and 97 physical ones. They did better than random but worse than the unencoded circuit, and ran no repeated correction cycles."
  - name: "How to factor 2048 bit RSA integers with less than a million noisy qubits, arXiv:2505.15917"
    url: https://arxiv.org/abs/2505.15917
    kind: preprint
    shows: "A calculation, not a machine: under a million physical qubits for less than a week."
  - name: "Shor's algorithm is possible with as few as 10,000 reconfigurable atomic qubits, arXiv:2603.28627"
    url: https://arxiv.org/abs/2603.28627
    kind: preprint
    shows: "A calculation, not a machine. The smallest version needs almost three years for an elliptic curve; 26,000 atoms would need about 10 days."
changes:
  - date: 2027-01-01
    summary: "Corrected the size of the largest experiment on this board and added run times to the estimates. The answer stays Not yet."
    note: "The cell said that the largest error-corrected run on this board used 97 physical qubits. That was wrong: a surface-code memory listed in the first cell used 101, and a neutral-atom experiment used more. The 97-qubit circuits also ran no repeated correction cycles. The estimates now give run times: the 10,000-atom machine would need almost three years. The answer was not reviewed again and stays Not yet."
  - date: 2027-01-01
    summary: "Corrected the size of published resource estimates, which the text put in the millions of qubits. The answer stays Not yet."
    note: "Text corrected, answer not changed. The cell said that published resource estimates sit in the range of millions of physical qubits, and that devices are three to four orders of magnitude short. For factoring that was out of date: estimates from 2025 and 2026 are below one million, and some are far lower. The answer stays Not yet, because none of them is a machine."
  - date: 2026-11-08
    note: "Reviewed 8 November, not applied. The largest error-corrected algorithm found runs on 12 logical qubits (arXiv:2603.04584), far below the scale in published resource estimates. The answer stays Not yet."
would_change_it:
  - "A machine executing a user-chosen algorithm of real depth, with error correction active for the full run and a verifiable answer."
  - "Resource estimates and delivered hardware converging, rather than estimates falling while hardware stays flat."
  - "An outside party running their own workload on the machine and getting a correct answer they did not know in advance."
---

A machine that runs an arbitrary algorithm of the user's choosing, long enough
to finish, with error correction holding for the whole run, at a scale where the
algorithm does something worth doing.

This is the end state. Published estimates for factoring a 2048-bit RSA number
have fallen from 20 million physical qubits in 2019 to under a million in 2025,
and a 2026 preprint puts the figure below 100,000 by using different codes. The run
time rose as the count fell: eight hours, under a week, about a month. Another 2026
preprint says about 10,000 neutral atoms could break a 256-bit elliptic curve, but
the run would take almost three years. These are
calculations about machines that do not exist, and each depends on its own
assumptions about codes, error rates and speed.

The gap is not only in count. It is in error rate, in connectivity, in classical
decoding throughput, and in the control engineering required to run that many
qubits together for the whole computation.

This cell will read not yet for a long time. Watching it change is not the
point; watching cells one and two is. This one moves last.
