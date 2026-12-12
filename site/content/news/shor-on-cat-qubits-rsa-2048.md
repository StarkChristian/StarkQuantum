---
title: Shor's algorithm compiled onto cat qubits needs about 23,000 of them for RSA-2048
slug: shor-on-cat-qubits-rsa-2048
published: '2026-12-12'
source_name: arXiv:2610.37839 - Pappalardo et al., Shor's algorithm compiled on cat qubits
source_url: https://arxiv.org/abs/2610.37839
source_type: preprint
entity: ''
numbers:
- RSA-2048 factored with about 23,000 cat qubits in 3.14 days, the configuration compiled in full
- ECDLP on secp256k1 with at most 30,000 cat qubits in 1 hour
- FFDLP-512, proposed as an intermediate benchmark, with about 6,700 cat qubits in 21 minutes
limits:
- Assumes a 1 microsecond error-correction cycle, a 10 microsecond reaction time, phase-flip noise of 5 × 10^-4 per operation and no bit-flips at all.
- A cat qubit is a physical qubit with a built-in bias against bit-flips. The count is not comparable one for one with transmon or atom counts.
- A resource estimate, not a device. By the authors' own description, the phase-up step is estimated more coarsely than the adder they compile in full.
example: false
corrections: []
---

A preprint compiles Shor's algorithm onto cat qubits, superconducting qubits
built so that bit-flips are strongly suppressed, and lays out chips and schedules
for RSA-2048. Its headline is about 23,000 cat qubits and 3.14 days, assuming a 1
microsecond cycle, a phase-flip probability of $5 \times 10^{-4}$ and no
bit-flips. Reusing the same operations, the elliptic-curve problem behind
secp256k1 takes at most 30,000 cat qubits and an hour. That fits a pattern seen
through 2026: elliptic curves look cheaper to attack than RSA. The estimate rests
on a noise model no device has shown at this scale, and its qubits are a
different kind of object from those in other estimates, so the number belongs
beside them, not in a ranking with them.
