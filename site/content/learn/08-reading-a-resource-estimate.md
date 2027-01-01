---
title: Reading a resource estimate
slug: reading-a-resource-estimate
order: 8
level: Intermediate
published: 2027-01-01
reviewed: 2027-01-01
revisions:
  - date: 2027-01-01
    note: Published. Every number was taken from the full text of the papers.
summary: >-
  "RSA broken with fewer than 100,000 qubits" is a calculation about a machine
  that does not exist. Five things to find in the paper before you repeat the
  number.
check:
  - q: >-
      Two papers both say RSA-2048 would take about a month. One needs under
      100,000 qubits and the other 9.5 million. Must one of them be wrong?
    a: >-
      No. Both figures come from the same paper. The first assumes a code cycle of
      1 microsecond, the second 1 millisecond. A slower machine has to do more work
      in parallel to finish in the same time, and that costs qubits.
  - q: >-
      An estimate falls from 20 million qubits to under a million. Did quantum
      computers get better?
    a: >-
      Not because of that. The 2025 estimate kept the hardware assumptions of the 2019
      one. The algorithm and the way idle qubits are stored improved. The run also got longer, from
      eight hours to under a week.
  - q: >-
      A headline gives a qubit count for breaking an elliptic curve. Which number do
      you look for next?
    a: >-
      The run time of the same design. In one 2026 paper the smallest design uses
      about 10,000 atoms and runs for almost three years, and the fast one uses
      26,000 and runs for about 10 days.
sources:
  - name: 'Gidney and Ekerå, "How to factor 2048 bit RSA integers in 8 hours using 20 million noisy qubits", arXiv:1905.09749 (2019)'
    url: https://arxiv.org/abs/1905.09749
    note: The assumptions are in the abstract, and the chance of repeating a run is in table 3.
  - name: 'Gidney, "How to factor 2048 bit RSA integers with less than a million noisy qubits", arXiv:2505.15917 (2025)'
    url: https://arxiv.org/abs/2505.15917
    note: The qubit count, the time per run and the number of runs are on page 20, the remark on a further reduction on page 21.
  - name: 'Webster et al., "The Pinnacle Architecture", arXiv:2602.11457 (version 2, May 2026)'
    url: https://arxiv.org/abs/2602.11457
    note: The figures for a slower code cycle are on page 2. A preprint.
  - name: 'Cain et al., "Shor''s algorithm is possible with as few as 10,000 reconfigurable atomic qubits", arXiv:2603.28627 (2026)'
    url: https://arxiv.org/abs/2603.28627
    note: The designs and their run times are in figure 3. A preprint. The authors hold shares in a company that is developing such machines.
further:
  - title: Overhead calculator
    url: /overhead/
    note: The first step of an estimate, the cost of storing one logical qubit.
  - title: What a quantum computer breaks
    url: /pqc/what-a-quantum-computer-breaks/
    note: The same estimates, seen from the side of cryptography.
  - title: "Reality Board: fault-tolerant machine at useful scale"
    url: /reality/
---

A resource estimate answers one question: if a machine like this existed, how big
would it be and how long would it run? Nobody has run the computation. The answer
is worked out from an algorithm, an error-correcting code and a list of
assumptions about hardware.

That does not make it a guess. A good estimate can be checked line by line. But
its headline is the end of a long chain, and the chain is where the meaning is.

## How one is built

The chain has four steps. Write the algorithm as a circuit, and count its logical
qubits and its expensive gates. Decide how rarely each logical operation may fail,
so that the whole run is likely to succeed. Choose a code and a distance that reach
that rate at the assumed physical error rate. Then add the space for magic states
and for moving data, and work out the time.

## One problem, five answers

All of these are for factoring a 2048-bit RSA number. The first four assume that one
physical operation in a thousand fails. The last needs slightly fewer errors than that.

| Estimate | Physical qubits | Run time | Code cycle |
|---|---|---|---|
| Gidney and Ekerå, 2019 | 20 million | 8 hours | 1 microsecond |
| Gidney, 2025 | under 1 million | under a week | 1 microsecond |
| Webster et al., 2026 | under 100,000 | about a month | 1 microsecond |
| Webster et al., 2026, slower cycle | 9.5 million | about a month | 1 millisecond |
| Cain et al., 2026 | 102,000 | about 97 days | 1 millisecond |

The rows do not form a race. They answer different questions.

## Five things to look for

**The run time beside the count.** Qubits can be traded for time. In the paper by
Cain and colleagues, breaking a 256-bit elliptic curve takes almost three years with
about 10,000 atoms, or about 10 days with 26,000. Multiply the two numbers. The
small machine uses about 10 million qubit-days and the larger one about 260,000. The
smallest design is the most expensive one.

**The clock.** A code cycle is one round of error checks. Superconducting designs
usually assume a microsecond, and designs with atoms a millisecond, a thousand times
longer. The two rows from Webster and colleagues differ in the speed of the hardware,
and the count changes by a factor of almost a hundred.

**What the hardware is assumed to do.** The assumed error rate must hold
across the whole machine for the whole run. The 2019 and 2025 estimates need links
only between neighbouring qubits. The one from Webster and colleagues needs longer
links and leaves a real-time decoder to future work. The fast designs by Cain and
colleagues rely on parallel operations that are not worked out in full.

**How many runs are in the time.** Shor's algorithm can fail and be repeated. In the
2025 estimate one run takes about 12 hours, about nine are expected, and the total of
five days is rounded up to a week. In the 2019 one, a run takes about five hours with
a 31% chance of having to repeat it. Check whether a quoted time is for one run or for an answer.

**What made the number fall.** From 2019 to 2025 the hardware assumptions stayed the
same and the method improved. In 2025 Gidney wrote that he saw no way to cut the count
by another factor of ten without changing those assumptions. The 2026 estimate
that did so changed them: it uses a different family of codes, with longer links.

## What an estimate cannot tell you

It gives no date. It says what would be enough, not when someone will build it. It
is also not a lower limit, because the next paper may find a cheaper way. And it
leaves out the engineering: cooling, control, wiring and keeping everything working
for days.

So a falling estimate and a growing machine are two separate pieces of news. The
first says the target moved closer. The second says someone walked towards it. The
[Reality Board](/reality/) keeps them apart, and changes its answer only for the
second.

## Before you repeat a number

Say it with its run time, its clock and its error rate. "Under 100,000 qubits, for
about a month, with a one-microsecond cycle and one error in a thousand operations, on a machine
nobody has built" is
longer than the headline. It is also the claim the paper makes.
