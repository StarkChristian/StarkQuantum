---
title: A deadline in cryptography is not a deadline in hardware
slug: a-deadline-in-cryptography-is-not-a-deadline-in-hardware
category: foundations
difficulty: Intermediate
published: 2026-09-08
reviewed: 2026-12-31
living: true
revisions:
  - date: 2026-09-08
    note: Published.
  - date: 2026-12-12
    note: "Corrected the evidence box. It said estimates sit in the millions of physical qubits; 2025 and 2026 estimates are below one million, and one is below 100,000. NIST has also said its deprecation dates will move earlier."
  - date: 2026-12-31
    note: "Noted that NIST moved its dates on 30 December 2026, and that part of its reasoning is not about hardware."
  - date: 2027-01-01
    note: "Corrected the body text, which still said that estimates have consistently landed in the millions of physical qubits. The evidence box was corrected on 12 December; this paragraph was missed."
  - date: 2027-01-01
    note: "Added the run times that go with the falling qubit counts. Corrected the statement that a run must have no uncorrected logical error at all: the estimates allow some runs to fail and repeat them."
summary: >-
  Migration deadlines for post-quantum cryptography are real and worth meeting.
  They are not predictions about when a quantum computer will exist, and
  reading them that way gets the whole subject backwards.
footer:
  claim: >-
    Post-quantum migration timelines are risk-management decisions driven by
    data lifetime and the cost of changing infrastructure. They are not
    forecasts of quantum hardware capability.
  evidence: >-
    Resource estimates for breaking widely deployed public-key cryptography have
    fallen from about 20 million physical qubits in 2019 to under one million in
    2025 and under 100,000 in one 2026 preprint, while the run time rose from
    eight hours to under a week to about a month, all with error correction
    sustained throughout a long run. No device within orders of magnitude of that
    exists, and the estimates move when algorithms or codes improve, not when
    qubit counts do.
  missing_piece: >-
    Any demonstration of factoring or discrete logarithms at cryptographically
    relevant scale on error-corrected hardware. Small-number factoring
    demonstrations do not extrapolate, because they rely on knowing the answer
    in advance.
  so_what: >-
    Migrate on the schedule your data lifetime requires, and ignore quantum
    hardware announcements while doing so. The two clocks are not connected in
    the way headlines imply.
sources:
  - name: NIST, Post-Quantum Cryptography standards
    url: https://csrc.nist.gov/projects/post-quantum-cryptography
    note: The standardised algorithms and the migration guidance built on them.
  - name: 'NIST, "Cryptographic Algorithm Transitions" (updated 30 December 2026)'
    url: https://csrc.nist.gov/projects/crypto-transitions/timelines
    note: Read on 31 December 2026 for the dates and the reasons given.
  - name: Gidney and Ekera, "How to factor 2048 bit RSA integers in 8 hours using 20 million noisy qubits"
    url: https://arxiv.org/abs/1905.09749
    note: The 2019 resource estimate.
  - name: Gidney, "How to factor 2048 bit RSA integers with less than a million noisy qubits"
    url: https://arxiv.org/abs/2505.15917
    note: The 2025 estimate.
  - name: Webster et al., "The Pinnacle Architecture", arXiv:2602.11457
    url: https://arxiv.org/abs/2602.11457
    note: A 2026 preprint estimating fewer than 100,000 physical qubits and about a month with qLDPC codes. Results and assumptions read in the full text.
---

Two clocks are routinely confused. One is a migration schedule: the dates by
which organisations are expected to move off cryptography that a large quantum
computer would break. The other is a hardware timeline: when such a computer
might exist. The first is published, specific, and enforceable. The second is
unknown. Treating the first as evidence about the second is the most common
error in this part of the field, and it runs in both directions — as alarm and
as dismissal.

## What the migration deadlines actually encode

A migration deadline is a decision about risk, made under uncertainty, using
three inputs.

**How long your data must stay confidential.** Encrypted traffic can be
recorded now and decrypted later, if a capable machine ever arrives. This is
usually called harvest now, decrypt later. For data with a ten- or twenty-year
sensitivity — medical records, state secrets, long-lived identity credentials —
the relevant question is not whether a quantum computer exists today but whether
one might exist within the confidentiality window.

**How long the migration takes.** Replacing public-key cryptography across a
large organisation is a multi-year programme touching protocols, certificates,
hardware security modules, embedded devices, and vendor dependencies. Some of
that hardware has a service life measured in decades and cannot be updated in
the field.

**How much uncertainty you are willing to carry.** Given a long data lifetime
and a long migration, a rational planner starts well before any credible threat
date, because starting late has no recovery path.

Add those together and you get a deadline that is early by construction. It is
early because migration is slow and data is long-lived, not because anyone
believes a cryptographically relevant machine is imminent. A deadline of this
kind is what prudent engineering looks like, and it would be justified even if
the hardware timeline were centuries.

Deadlines can also move for reasons that are not about hardware. When NIST brought
its dates forward on 30 December 2026, it cited progress toward a capable quantum
computer and also recent cryptanalytic advances against the older algorithms. The
[lesson on timing](/pqc/are-you-already-late/) lists the new dates.

## What the hardware would actually have to do

The threat to RSA and elliptic-curve cryptography is Shor's algorithm, and Shor's
algorithm needs a fault-tolerant machine. Not a large noisy one — a corrected
one, running deep circuits for hours at a time with so few logical errors that most
runs succeed.

Published resource estimates for factoring a 2048-bit RSA modulus have fallen
from about 20 million physical qubits in 2019 to under a million in 2025, and to
under 100,000 in one 2026 preprint. The run time rose at the same time, from eight
hours to under a week to about a month. All of them assume error rates below
threshold and error correction running throughout. The estimates have come down
as algorithms and codes improved, and they may come down further. No machine
exists that could run any of them.

Note where the movement in those estimates comes from. It comes from better
arithmetic circuits, better error-correcting codes, and better magic state
distillation — algorithmic and architectural work, largely done on paper. It
does not come from qubit count announcements. This is why a headline about a new
processor with more qubits is, on its own, almost irrelevant to the threat.

There is also a category of result that looks relevant and is not. Small-number
factoring demonstrations — factoring 15, or 21, or a carefully chosen larger
number — generally rely on circuit simplifications that require knowing the
answer beforehand. They demonstrate control of the hardware. They do not
extrapolate, and a device that factors a small number is not a fraction of the
way to factoring a large one.

## What is actually at risk, and what is not

The exposure is uneven, and the difference matters for planning.

Public-key cryptography — RSA, Diffie-Hellman, elliptic curves — is broken by
Shor's algorithm, given the machine. That is what post-quantum standards
replace, and replacements are now standardised and deployable.

Symmetric cryptography is far less exposed. Grover's algorithm gives a quadratic
speedup on brute-force search, which is addressed by using longer keys. AES-256
remains comfortable. This is a parameter change, not a redesign.

Hash functions are in a similar position. The practical response is larger
outputs, not new constructions.

So "quantum breaks encryption" is wrong as stated. It breaks one family of
constructions, that family happens to underpin key exchange and signatures
across the internet, and the replacements exist.

## How this site treats the subject

Cryptographic threat is a downstream consequence of hardware, and it belongs on
this site only when a hardware result or a resource estimate moves it. That
means two kinds of thing get written up: a change in the resource estimates,
because those are the numbers that actually track the threat; and error
correction results that alter what a fault-tolerant machine would cost.

It also means a great deal does not get written up. Standardisation news,
migration guidance, vendor readiness claims, and warnings about a coming
cryptographic emergency are not hardware results. They may be important
operationally. They contain no information about whether a machine is closer.

The Reality Board has no cell for cryptographic threat, and that is deliberate.
The threat does not move on its own. It moves when logical qubits with useful
operations arrive, and again when a fault-tolerant machine at useful scale
arrives — cells two and four. Giving it a row of its own would imply an
independent variable where there is none.

## The practical position

Migrate on the schedule your data lifetime requires. Inventory where public-key
cryptography is used, prioritise long-lived secrets and long-lived hardware, and
move. That programme is justified by the cost and duration of migration alone.

While doing it, do not adjust the schedule in response to qubit count
announcements, and do not take comfort from the absence of them. A deadline in
cryptography is a statement about your data and your infrastructure. A deadline
in hardware does not exist, and nobody credible is offering one.
