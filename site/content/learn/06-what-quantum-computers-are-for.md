---
title: What quantum computers are believed to be for
slug: what-quantum-computers-are-for
order: 6
level: Intermediate
published: 2026-10-22
reviewed: 2026-10-23
revisions:
  - date: 2026-10-22
    note: Published.
  - date: 2026-10-22
    note: "Rewrote the sections on factoring, searching and advantage claims against their sources, added the July 2026 preprints, and removed a timeline statement."
  - date: 2026-10-23
    note: "Added the March 2026 estimate for Shor's algorithm on neutral atoms, which a check of new papers found, and changed the statement that estimates are far above what machines have."
  - date: 2027-01-01
    note: "Checked against the full papers, not only abstracts. The neutral-atom estimate had joined the qubit count of one design to the run time of another: the smallest machine needs almost three years for an elliptic curve, not a few days. The IBM circuit described here is from the September version of the preprint; the July circuit has since been simulated classically."
summary: >-
  A short list of tasks with a real argument for a quantum speedup, and a longer
  list of claims without one. The word to hold on to is believed.
check:
  - q: >-
      Grover search gives a quadratic speedup. If a classical search needs
      $10^{12}$ steps, roughly how many does Grover's algorithm need?
    a: >-
      About $10^{6}$ queries, the square root. Each one is a whole circuit of
      fault-tolerant operations, far slower than a classical step, which can erase much
      of the gain in practice.
  - q: Why is the speedup for factoring believed rather than proved?
    a: >-
      Shor's algorithm runs in polynomial time, but nobody has proved that no
      fast classical algorithm exists. The best known classical method is faster
      than brute force and still sub-exponential rather than polynomial.
  - q: >-
      A team reports an experiment that no classical method they tried could
      reproduce. What three things do you ask before calling it an advantage?
    a: >-
      Which classical methods were tried, and how well tuned. Whether the task
      was chosen to suit the hardware or is one someone needs solved. And whether
      anyone with no stake in the result has checked it, since improved classical
      algorithms have narrowed earlier claims.
sources:
  - name: 'Gidney, "How to factor 2048 bit RSA integers with less than a million noisy qubits", arXiv:2505.15917 (21 May 2025)'
    url: https://arxiv.org/abs/2505.15917
    note: Under one million noisy qubits and under a week, for the hardware assumptions stated in the paper.
  - name: 'Cain, Xu, King, Picard, Levine, Endres, Preskill, Huang and Bluvstein, "Shor''s algorithm is possible with as few as 10,000 reconfigurable atomic qubits", arXiv:2603.28627 (30 March 2026)'
    url: https://arxiv.org/abs/2603.28627
    note: A theoretical estimate for a neutral-atom architecture. The smallest machines need years. The authors say substantial engineering challenges remain, and all of them hold shares in a company that is developing such machines.
  - name: 'Babbush, McClean, Newman, Gidney, Boixo and Neven, "Focus beyond quadratic speedups for error-corrected quantum advantage", PRX Quantum (2021), arXiv:2011.04149'
    url: https://arxiv.org/abs/2011.04149
    note: A rough calculation, by the authors' own description, that quadratic speedups will not give an advantage on early fault-tolerant machines unless error correction improves a lot.
  - name: 'Tang, "A quantum-inspired classical algorithm for recommendation systems", arXiv:1807.04271'
    url: https://arxiv.org/abs/1807.04271
    note: A classical algorithm that removes the claimed exponential speedup for a quantum recommendation algorithm.
  - name: 'Martiel et al., "Sampling hard circuits with verifiably high fidelity", arXiv:2607.25941 (July 2026; version 3, 2 September 2026)'
    url: https://arxiv.org/abs/2607.25941
    note: One of the IBM-linked preprints of July 2026 that claim results beyond tested classical methods. Version 3 was read; it reports that the circuit in the first version has since been simulated classically.
further:
  - title: A deadline in cryptography is not a deadline in hardware
    url: /articles/a-deadline-in-cryptography-is-not-a-deadline-in-hardware/
  - title: Why advantage demos keep disappearing
    url: /articles/why-advantage-demos-keep-disappearing/
    note: What happens when a classical method catches up.
  - title: Glossary, quantum advantage
    url: /glossary/#quantum-advantage
---

A quantum computer is not a faster computer. It is a different one, and for a
few kinds of problem the structure of the problem lets it do something a
classical machine cannot do as cheaply. The honest list is short.

## Simulating quantum systems

Simulating a quantum system on a classical computer gets expensive quickly,
because the description grows exponentially with the size of the system in
general. A quantum computer represents it directly. Chemistry and materials,
where electrons interact strongly, are the standard targets.

The caveat is that classical methods for these problems are also very good and
keep improving. The case for quantum is strongest for strongly correlated
systems that those methods handle badly. Sizes that matter for industry are
expected to need error-corrected machines of a scale that no device has today.

## Factoring and discrete logarithms

Shor's algorithm factors integers in polynomial time. The best known classical
algorithm is much faster than brute force and still sub-exponential. This is the
application that threatens public-key cryptography built on factoring and on
elliptic curves.

Two things keep this in proportion. First, the speedup is believed, not proved:
no one has shown that a fast classical factoring algorithm cannot exist. Second,
running it at cryptographic sizes needs error correction at scale, and the
estimates of that scale keep falling. A 2025 estimate by Craig Gidney put
factoring a 2048-bit RSA number at fewer than one million noisy physical qubits
and less than a week of running, under the hardware assumptions in that paper. A
March 2026 preprint by Cain and colleagues, for an architecture built from
reconfigurable neutral atoms, estimated that about 10,000 atoms could
be enough to break a 256-bit elliptic curve, but the run would take almost three
years. With 26,000 atoms it would take about 10 days. RSA-2048 would take about 97
days with 102,000 atoms, and more than a century with the smallest machine, about
11,000. The faster versions assume parallel operations that have not been worked
out in full. Both are theoretical estimates. The
second paper's authors say substantial engineering challenges remain, and no
machine has yet run an error-corrected computation of that size.

## Searching

Grover's algorithm searches an unstructured collection of $N$ items in about
$\sqrt{N}$ steps instead of $N$. The speedup is quadratic, which helps less than
it sounds. Each quantum step is a whole circuit of fault-tolerant
operations, much slower than a classical step. A 2021 analysis concluded that
quadratic speedups will not give an advantage on early fault-tolerant machines
unless error correction improves a lot.

## Claims made in 2026

In July 2026, IBM and collaborators posted preprints reporting experiments for
which they say no known classical method reproduces the results. One of them shows
how quickly that can change. Its first circuit, on 70 qubits, was later simulated
on 256 graphics processors in under an hour. The September version uses a different
circuit: 64 qubits, encoded in 76 physical qubits, with a lower bound of 0.349 on
its fidelity. More than 99.9% of the runs are discarded, and the bound rests on
assumptions about the noise. These are claims about sampling and
about simulating quantum systems, on tasks chosen to suit the hardware, and the
authors' evidence is limited to the classical methods that were tried. Earlier
claims of this kind have been narrowed when better classical algorithms
appeared. Treat them as candidates until others have tested them.

## Optimisation and machine learning

There are heuristics, and demonstrations on problems chosen for the hardware.
Claims here have been measured against selected classical baselines, and whether
any holds against the best classical method on a problem someone needs solved is
unsettled.

Loading classical data into a quantum state is itself a bottleneck. In 2018, Ewin
Tang gave a classical algorithm only polynomially slower than a quantum
recommendation algorithm, which removed its claimed exponential speedup. It is a
result on paper: the author says using it directly is not practical. That does not mean no machine-learning
speedup exists. It means the burden is on the claim.

## What "believed" means

For most items above, the speedup rests on an argument, not on a proof that no
classical method can match it. A confident headline usually leaves out which kind
of claim it is.

## Three questions for any claimed use

What is the best classical method for the same problem, and how much effort went
into it? What size of problem, and how many error-corrected qubits does it need?
And has a team with no stake in the result checked it? A demonstration that fails
the first question is the kind that tends to disappear.
