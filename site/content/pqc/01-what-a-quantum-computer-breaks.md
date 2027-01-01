---
title: What a quantum computer breaks
slug: what-a-quantum-computer-breaks
order: 1
level: Intro
published: 2026-11-08
reviewed: 2026-12-12
revisions:
  - date: 2026-11-08
    note: Published.
  - date: 2026-12-12
    note: "Added the 2026 estimates for RSA-2048 with qLDPC codes and with cat qubits, and the March 2026 estimate for 256-bit elliptic curves; added a note on the November 2026 quantum algorithm for module lattices."
  - date: 2027-01-01
    note: "Checked against the full papers, not only abstracts. Run times are now given next to the smallest qubit counts: about a month for the 100,000-qubit estimate, and almost three years for an elliptic curve on 10,000 atoms. Before, the text said only that run times were longer, or gave none."
summary: >-
  Shor's algorithm breaks the two problems under almost all public-key
  cryptography in use. It does not break everything, and the machine it needs
  has not been built.
check:
  - q: >-
      Why does doubling the size of an RSA key not protect it from Shor's
      algorithm?
    a: >-
      Shor's algorithm runs in polynomial time, so a larger key raises its cost
      only polynomially. Making the key long enough to matter would make it
      unusable, so the problem itself has to be replaced.
  - q: >-
      Besides the algorithm, what does an attack on a 2048-bit RSA key need?
    a: >-
      A large quantum computer that corrects its own errors. The circuit is far
      deeper than noisy physical qubits can run, so it needs logical qubits, and
      most of the cost in published estimates is error correction.
sources:
  - name: 'Shor, "Polynomial-time algorithms for prime factorization and discrete logarithms on a quantum computer", arXiv:quant-ph/9508027'
    url: https://arxiv.org/abs/quant-ph/9508027
    note: The algorithm. The result is standard and is cited, not re-derived.
  - name: 'Gidney and Ekerå, "How to factor 2048 bit RSA integers in 8 hours using 20 million noisy qubits", arXiv:1905.09749 (2019)'
    url: https://arxiv.org/abs/1905.09749
    note: The 2019 estimate.
  - name: 'Gidney, "How to factor 2048 bit RSA integers with less than a million noisy qubits", arXiv:2505.15917 (2025)'
    url: https://arxiv.org/abs/2505.15917
    note: Under one million noisy qubits and under a week, for the hardware assumptions stated in the paper.
  - name: 'Cain et al., "Shor''s algorithm is possible with as few as 10,000 reconfigurable atomic qubits", arXiv:2603.28627 (2026)'
    url: https://arxiv.org/abs/2603.28627
    note: A theoretical estimate and a preprint. The authors state that substantial engineering challenges remain.
  - name: 'Webster et al., "The Pinnacle Architecture: Reducing the cost of breaking RSA-2048 to 100 000 physical qubits using quantum LDPC codes", arXiv:2602.11457 (v2, May 2026)'
    url: https://arxiv.org/abs/2602.11457
    note: Results and assumptions read in the full text. Fewer than 100,000 physical qubits for about a month, at a physical error rate of 10^-3, a 1 microsecond code cycle and a 10 microsecond reaction time.
  - name: 'Babbush et al., "Securing Elliptic Curve Cryptocurrencies against Quantum Vulnerabilities: Resource Estimates and Mitigations", arXiv:2603.28846 (v2, April 2026)'
    url: https://arxiv.org/abs/2603.28846
    note: Results and assumptions read in the full text. The circuits are not published. A zero-knowledge proof covers the main building block, tested on about 9,000 inputs, not the physical qubit count or the run time.
  - name: 'Pappalardo et al., "Shor''s algorithm compiled on cat qubits: 22 593 qubits for RSA-2048 in 3.14 days", arXiv:2610.37839 (v2, November 2026)'
    url: https://arxiv.org/abs/2610.37839
    note: Results and assumptions read in the full text. Assumes no bit-flips and a phase-flip probability of 5 × 10^-4. With one bit-flip an hour the estimate rises to about 45,000 cat qubits.
  - name: 'Cryptography Incident Review Group, "Initial Assessment of Anthropic''s Findings on Lattice Cryptography" (30 November 2026)'
    url: https://cirg.org/statements/1/
    note: Read in full. The cost estimate for the new quantum lattice algorithm against the smallest standard parameter sets.
further:
  - title: Error correction in one page
    url: /learn/error-correction-in-one-page/
    note: Why the machine in this lesson is hard to build.
  - title: Reality Board
    url: /reality/
    note: Where the hardware stands, by the site's written conditions.
---

## Two problems hold up public-key cryptography

Almost every secure connection today relies on one of two problems being hard.
The first is integer factoring: given the product of two large primes, find the
primes. RSA depends on it. The second is the discrete logarithm: given a group
element and a power of it, find the exponent. Diffie–Hellman, DSA and the
elliptic-curve family (ECDH, ECDSA, Ed25519) depend on that one.

Classically, both problems are believed to be infeasible at the sizes deployed.
The best known classical method for factoring, the general number field sieve,
takes sub-exponential but super-polynomial time. That is why a 2048-bit modulus
is out of reach.

## What Shor's algorithm changes

In 1994 Peter Shor showed that a quantum computer could solve both problems in
polynomial time. It does not try keys faster. It uses the quantum Fourier
transform to find the period of a function, and the period reveals the factors
or the exponent.

That is why larger keys do not rescue these schemes. Doubling an RSA modulus
raises the cost of Shor's algorithm only polynomially, and an algorithm that
runs in polynomial time absorbs that. The remedy is to replace the mathematical
problem, not to enlarge it.

Anything whose security reduces to factoring or discrete logarithms is on the
list: TLS handshakes, SSH, VPNs, signed software updates, certificate chains and
code-signing keys. Most of them use RSA or elliptic curves underneath.

## What the attack needs

Shor's algorithm needs a large machine that corrects its own errors. Physical
qubits are noisy, and a circuit deep enough to factor a 2048-bit number needs
logical qubits, each built from many physical ones with error correction running
throughout. Almost all of the cost in published estimates is error correction,
not the algorithm.

Those estimates have fallen. In 2019 Gidney and Ekerå estimated 20 million noisy
qubits and eight hours. In 2025 Gidney estimated fewer than one million noisy
qubits and under a week for a 2048-bit RSA number, under the same hardware
assumptions. A March 2026 preprint estimates that about 10,000 atomic
qubits could break a 256-bit elliptic curve, but the run would take almost three
years; with 26,000 it would take about 10 days. For RSA-2048 its smallest machine,
about 11,000 qubits, would need more than a century. Qubit counts mean little
without the run time.

The estimates kept falling during 2026. A February preprint, revised in May,
estimates fewer than 100,000 physical qubits and about a month for RSA-2048 using
qLDPC codes, at a physical error rate of $10^{-3}$ and a 1 microsecond code cycle.
It needs links between qubits that are not neighbours, and a fast decoder that the
paper leaves to future work. An October
preprint estimates about 23,000 cat qubits and 3.14 days, assuming no bit-flips
during the run. In practice that means about one bit-flip per qubit in a century;
the
longest times measured so far, as the paper lists them, are under a minute. A cat qubit is a different kind of physical qubit, so that number does
not compare one for one with the others.

On comparable hardware, elliptic curves look cheaper still. A March 2026 paper
estimates that breaking the 256-bit curve secp256k1, used by Bitcoin, needs at most
1,200 logical qubits and 90 million Toffoli gates. On superconducting hardware at
the same error rate that is fewer than half a million physical qubits and about 20
minutes. ECDH and
ECDSA are not a safer choice than RSA here.

These are estimates of what a machine would need. None says when one will
exist, and this site does not forecast it. The [Reality Board](/reality/) records
where error correction stands against its written conditions.

## What demonstrations show

Factoring tiny numbers such as 15 or 21 on quantum hardware shows that the
algorithm can be executed on a small instance. It does not show that the
error-correction problem behind a useful run is solved, and it is not a
countdown.

## What is not on the list

Symmetric ciphers and hash functions are not broken by Shor's algorithm. The
[next lesson](/pqc/symmetric-cryptography-survives/) explains why. The
replacement public-key schemes rest on other problems, for which no practical
quantum algorithm is known. That is a weaker statement than a proof, and it is
the same statement that has always been made about factoring.

It was tested in November 2026. A quantum algorithm published on 30 November
solves some module-lattice problems, the kind under ML-KEM and ML-DSA, in
quasi-polynomial time as the parameters grow. Its cost at the standardised sizes
is far beyond any machine, by the estimate of the review group that assessed it,
and NIST said it remains confident in its standards. The
[essay on the end of 2026](/articles/what-was-broken-at-the-end-of-2026/) sets
out what that result does and does not show.
