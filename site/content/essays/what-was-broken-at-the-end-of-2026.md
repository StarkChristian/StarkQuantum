---
title: What was broken at the end of 2026, and what was not
slug: what-was-broken-at-the-end-of-2026
category: applications-and-limits
difficulty: Intermediate
published: 2026-12-12
reviewed: 2026-12-31
living: true
revisions:
  - date: 2026-12-12
    note: Published.
  - date: 2026-12-31
    note: "Added the US government's follow-up statement and NIST's new dates, both of 30 December 2026. The statement names algorithms to replace first; the essay had said none was named."
  - date: 2027-01-01
    note: "Checked three estimates against the full papers. Added run times, and corrected what the zero-knowledge proof covers: the main building block of the circuit, not the whole estimate."
summary: >-
  A rumour about RSA-2048, a quantum algorithm for the lattices under the new
  standards, undisclosed weaknesses reported by two AI labs, and cheaper
  estimates for Shor's algorithm. Four different things, often merged into one.
footer:
  claim: >-
    No primary source shows a deployed public-key system broken in practice at
    the end of 2026. Something did change: the confidence margins, the
    deadlines, and the share of findings that cannot be checked from outside.
  evidence: >-
    The lattice papers say their algorithm is not practical for ML-KEM or
    ML-DSA, and a review group puts its cost far above 2 to the power 1,000 quantum
    operations. The labs name no algorithm and say the post-quantum standards are
    not affected. The US government lists what to replace first, without saying
    how any of it is weakened. No factored RSA-2048 key exists.
  missing_piece: >-
    The undisclosed findings. Until their methods are published, nobody outside
    the two labs and the US government can check which systems they touch or how
    badly.
  so_what: >-
    Nothing here argues for waiting, and NIST has moved its deadlines earlier,
    to 2027 for elliptic curves such as P-256. Migrate key exchange first, choose the strongest parameter set you
    can afford, keep hybrids, and make the next change cheap.
sources:
  - name: 'Anthropic, "Four papers on lattices: a Lean 4 formalization" (30 November 2026)'
    url: https://github.com/anthropics/formal-math/tree/main/lattices
    note: The four papers and the README. The abstract and overview of the first paper were read; the other three only by title and README description.
  - name: 'Cryptography Incident Review Group, "Initial Assessment of Anthropic''s Findings on Lattice Cryptography" (30 November 2026)'
    url: https://cirg.org/statements/1/
    note: Read in full, with footnotes. The source of the cost figure and of the point about rank and degree.
  - name: 'ONCD, NSA and CISA, "Joint Statement on Recent Advances in Cryptographic and Cybersecurity Capabilities" (2 December 2026)'
    url: https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities
    note: Read in full. Names no algorithm and no company.
  - name: 'Anthropic and OpenAI, "Joint statement on recent advances in cryptography" (5 December 2026)'
    url: https://www.anthropic.com/news/joint-statement-cryptography
    note: Read in full. Also published by OpenAI.
  - name: 'NIST, "Statement on Implications of Recent Research on Cryptographic Security" (3 December 2026)'
    url: https://www.nist.gov/pqc/nist-statement-implications-recent-research-cryptographic-security
    note: Read in full. Announces a revised deprecation timeline without giving dates.
  - name: 'US government, "USG Follow-Up Joint Statement on Post Quantum Cryptography" (30 December 2026)'
    url: https://www.nist.gov/news-events/news/2026/12/usg-follow-joint-statement-post-quantum-cryptography
    note: Read on NIST's site. Lists the algorithms to migrate first; describes no method.
  - name: 'NIST, "Cryptographic Algorithm Transitions" (updated 30 December 2026)'
    url: https://csrc.nist.gov/projects/crypto-transitions/timelines
    note: Read on 31 December 2026 for the current dates.
  - name: 'NCSC, "NCSC statement on recent post-quantum cryptography research" (1 December 2026)'
    url: https://www.ncsc.gov.uk/news/ncsc-statement-on-recent-post-quantum-cryptography-research
    note: Read in full.
  - name: 'Cloudflare, "Post-quantum cryptography is still safe" (1 December 2026) and "Cloudflare will be fully post-quantum in 2027" (3 December 2026)'
    url: https://blog.cloudflare.com/pq-is-still-safe/
    note: The first post was read for the description of the rumours and the 73% figure; the second, at blog.cloudflare.com/project-quantum-leap/, for the 2027 target. Both are the company's own statements.
  - name: 'Webster et al., "The Pinnacle Architecture", arXiv:2602.11457 (v2, May 2026)'
    url: https://arxiv.org/abs/2602.11457
    note: Results and assumptions read in the full text.
  - name: 'Babbush et al., "Securing Elliptic Curve Cryptocurrencies against Quantum Vulnerabilities", arXiv:2603.28846 (v2, April 2026)'
    url: https://arxiv.org/abs/2603.28846
    note: Results and assumptions read in the full text.
  - name: 'Pappalardo et al., "Shor''s algorithm compiled on cat qubits", arXiv:2610.37839 (v2, November 2026)'
    url: https://arxiv.org/abs/2610.37839
    note: Results and assumptions read in the full text.
---

At the end of November a claim spread on social media that an AI lab had broken
2048-bit RSA. No paper, no factored key and no statement from any lab has
appeared to support it. Cloudflare wrote on 1 December that rumours were
circulating about almost all the cryptography in use, from RSA to elliptic
curves to lattices, and that nothing pointed to a practical threat. As of 12
December, no primary source says that an RSA-2048 key has been factored by any
machine.

Three real things happened in the same fortnight. They differ from each other
and from the rumour, and most coverage ran them together.

## A quantum algorithm for the lattices under the new standards

On 30 November Anthropic published four papers on lattice problems, with a
formalisation in the Lean proof assistant, in a public repository. It says an
internal Claude model found the results. The first paper gives a quantum
algorithm that runs in quasi-polynomial time for certain problems on module
lattices. Those are the structured lattices that ML-KEM and ML-DSA are built on,
and the problems include a version of Module-LWE.

As an asymptotic result, that is a large step. As an attack on the standards, it
is not one. The paper says its algorithms are not practical for the parameter
sets of ML-KEM and ML-DSA. The Cryptography Incident Review Group, 21
cryptographers writing in a personal capacity, estimates that even $2^{1000}$
quantum operations would be far below its cost against ML-KEM-512 and ML-DSA-44,
the smallest parameter sets. It also needs far more computation than the attacks
known before, which were already out of reach.

The reason is in the parameters. The speed-up grows with the degree of each ring
component. ML-KEM and ML-DSA keep that degree fixed at 256 and reach higher
security by adding components instead.

Two points keep this from being a footnote. The review group expects the attack
to be improved, and the open question is whether improvements reach practical
parameters. And the loss of confidence is specific. Anthropic reported no better
classical attack on any mainstream lattice system, and no better quantum attack
on unstructured lattices. The doubt sits with the algebraic structure that makes
ML-KEM and ML-DSA efficient.

## Weaknesses that nobody is describing

On 2 December the US Office of the National Cyber Director, the NSA and CISA
issued a joint statement. It says American companies building advanced AI have
disclosed discoveries that affect the security of some cryptography in use, and
that these do not present an immediate and widespread threat. It names no
algorithm and no company.

On 5 December Anthropic and OpenAI said the findings were theirs, made
separately while testing unreleased models. They describe weaknesses in the
underlying mathematics that have always existed. They say the weaknesses do not
affect NIST's post-quantum standards and are unrelated to the lattice papers.
Neither company is publishing its methods.

That leaves a reader with very little to work with. Some cryptography in use has
a mathematical weakness, it is not in the post-quantum standards, and nobody
outside the two companies and the government can check the claim. This site
records the statement. It cannot assess it.

On 30 December the US government added a list of what to replace first "in light
of recent advancements" by the labs: DSA, deprecated Diffie–Hellman groups,
pairing-based cryptography, and prime-field elliptic curves other than P-384 and
P-521, which covers P-256 and Ed25519. It calls the first three the most
vulnerable. It does not say what the weaknesses are or how large, and the list
does not include RSA.

What can be recorded is what institutions did next. NIST said on 3 December that
it remains confident in its post-quantum standards, that organisations should
aggressively accelerate their transition, and that it would soon publish a more
aggressive deprecation timeline. It did so on 30 December. Cloudflare moved its own target for a fully
post-quantum network from 2029 to 2027. Anthropic and OpenAI said they would move
their own systems in the first half of 2027. The UK's NCSC said its advice was
unchanged.

## Estimates kept falling

The third thread is older and quieter. During 2026 the published cost of running
Shor's algorithm fell again.

- **February, revised May.** The Pinnacle Architecture estimates that RSA-2048
  can be factored with fewer than 100,000 physical qubits in about a month, using
  qLDPC codes, a physical error rate of $10^{-3}$, a 1 microsecond code cycle and a
  10 microsecond reaction time.
- **March.** Babbush and colleagues estimate that breaking the 256-bit
  curve secp256k1 needs at most 1,200 logical qubits and 90 million Toffoli gates, or
  1,450 and 70 million. On superconducting hardware at the same error rate that is
  fewer than half a million physical qubits for about 20 minutes. They withheld the
  circuits. A zero-knowledge proof shows that the main building block has the stated
  size and worked on about 9,000 test inputs; the physical figures are separate
  estimates.
- **October, revised November.** A compilation onto cat qubits estimates about
  23,000 cat qubits and 3.14 days for RSA-2048, assuming no bit-flips and a
  phase-flip probability of $5 \times 10^{-4}$. In practice that means about one
  bit-flip per qubit in a century; the
  longest times measured so far, as the paper lists them, are under a minute.

Each is an estimate under stated assumptions, and each assumes error rates and
cycle times held across a device far larger than any built. None is a machine,
and none says when one will exist. They still matter for one reason: elliptic
curves now look cheaper to attack than RSA. ECDH and ECDSA, which most of the web
uses, are not the safer choice they are sometimes taken to be.

## What to do with it

The direction of the advice has not changed. The urgency has.

Migrate key exchange first, because recorded traffic can be decrypted later. The
review group recommends the highest security level each application can
support, hybrids that combine schemes based on different mathematics, and
systems built so that one scheme can be swapped out quickly. Keep libraries
current: implementation flaws such as the timing leak in Bouncy Castle's ML-KEM
code have a fix, and only the update applies it.

Check your plan against the new dates. NIST now disallows new use of elliptic
curves smaller than 384 bits after 2027, deprecates RSA and the larger curves
after 2028, and plans to disallow them after 2032. A plan built around 2035 is
out of date. The [lesson on timing](/pqc/are-you-already-late/) has the full list.
