---
title: Key encapsulation and ML-KEM
slug: key-encapsulation-and-ml-kem
order: 5
level: Intermediate
published: 2026-11-08
reviewed: 2026-12-12
revisions:
  - date: 2026-11-08
    note: Published.
  - date: 2026-12-12
    note: "Added the quantum algorithm for module lattices published on 30 November 2026 and its assessed cost, and a section on implementation flaws."
summary: >-
  A key-encapsulation mechanism produces a fresh shared secret rather than
  encrypting a message. ML-KEM is the NIST standard for it, and its keys and
  ciphertexts are far larger than the elliptic-curve values they replace.
check:
  - q: >-
      In a key-encapsulation mechanism, what does the sender transmit to the
      holder of the decapsulation key?
    a: >-
      A ciphertext. The shared secret itself is never sent. The holder of the
      decapsulation key recovers it from the ciphertext.
  - q: >-
      ML-KEM-768 has a 1184-byte encapsulation key and an X25519 public value is
      32 bytes. Roughly how many times larger is the first?
    a: >-
      About 37 times (1184 divided by 32). The ciphertext of 1088 bytes against
      32 bytes is about 34 times. That is the cost paid in every handshake.
  - q: >-
      Does ML-KEM tell you who you are talking to?
    a: >-
      No. It establishes a shared secret between whoever ran the exchange.
      Authentication comes from signatures, covered in the next lesson.
sources:
  - name: 'NIST, FIPS 203, "Module-Lattice-Based Key-Encapsulation Mechanism Standard" (13 August 2024)'
    url: https://doi.org/10.6028/NIST.FIPS.203
    note: The standard. Sections 1 to 8 were read for the description of a KEM, the three parameter sets, the decapsulation failure rates and the size table.
  - name: 'Langley, Hamburg and Turner, RFC 7748, "Elliptic Curves for Security"'
    url: https://www.rfc-editor.org/rfc/rfc7748
    note: States that X25519 takes and produces 32-byte strings. The standard was read for that statement.
  - name: 'Cryptography Incident Review Group, "Initial Assessment of Anthropic''s Findings on Lattice Cryptography" (30 November 2026)'
    url: https://cirg.org/statements/1/
    note: Read in full, with footnotes.
  - name: 'NIST National Vulnerability Database, CVE-2024-14041 (published 28 July 2026)'
    url: https://nvd.nist.gov/vuln/detail/CVE-2024-14041
    note: Read. Timing leaks from division by q in three ML-KEM routines of Bouncy Castle for Java from 1.73 to before 1.78 (KyberSlash1 and 2).
  - name: 'Kumar, Ram, Kundu and Saha, "Keyber: Recovering the Signal by Amplifying the Noise in ML-KEM", IACR ePrint 2026/2766'
    url: https://eprint.iacr.org/2026/2766
    note: Abstract read. A statistical ineffective fault attack on ML-KEM key generation that needs a single fault.
further:
  - title: Harvest now, decrypt later
    url: /pqc/harvest-now-decrypt-later/
    note: Why key exchange is the first thing to migrate.
  - title: Module-LWE
    url: /glossary/#mlwe
---

## A narrower tool than encryption

Public-key encryption encrypts a message under a public key. A key-encapsulation
mechanism, or KEM, does something narrower: it produces a fresh shared secret,
and nothing else. That is all a secure connection needs, because the secret is
then used with a symmetric cipher for the data.

FIPS 203 describes the steps. One party generates a pair of keys, an
encapsulation key and a decapsulation key, and keeps the decapsulation key
private. The other party uses the encapsulation key to produce a shared secret
and a ciphertext, and sends only the ciphertext. The first party runs
decapsulation on the ciphertext and recovers the same secret. An eavesdropper
sees the encapsulation key and the ciphertext, and should not be able to compute
the secret.

## ML-KEM

ML-KEM is the KEM that NIST published as FIPS 203 on 13 August 2024. It is based
on CRYSTALS-Kyber, which NIST selected in its standardization process. The
standard says its security is related to the difficulty of the Module Learning
With Errors problem, and that ML-KEM is believed to be secure even against
adversaries with a quantum computer. The word is "believed". There is no proof,
and this is the same position that factoring has always been in.

That belief was tested in November 2026. A paper published on 30 November gives
a quantum algorithm for Module-LWE of small rank, and related problems, that runs
in quasi-polynomial time as the ring degree grows. The review group that
assessed it estimates that even $2^{1000}$ quantum operations would be far below
its cost against ML-KEM-512, because ML-KEM keeps the ring degree at 256 and adds
components instead. It also expects the attack to be improved. The practical
reading is to prefer ML-KEM-768 or ML-KEM-1024 where the bytes can be afforded,
and to keep a hybrid with a scheme based on different mathematics.

The standard approves three parameter sets, in order of increasing strength and
decreasing speed: ML-KEM-512 for security category 1, ML-KEM-768 for category 3
and ML-KEM-1024 for category 5.

## What it costs in bytes

All sizes below are in bytes and come from the standard.

| Parameter set | Category | Encapsulation key | Ciphertext | Shared secret |
|---|---|---|---|---|
| ML-KEM-512 | 1 | 800 | 768 | 32 |
| ML-KEM-768 | 3 | 1184 | 1088 | 32 |
| ML-KEM-1024 | 5 | 1568 | 1568 | 32 |

An X25519 public value is 32 bytes. In a handshake that sends one value each way,
ML-KEM-768 therefore sends about 37 times the data in one direction and about 34
times in the other. These sizes are the main practical cost, and they matter most
where a packet budget is tight: embedded devices, small UDP messages, and
protocols that were built around 32-byte values.

The shared secret is 32 bytes for every parameter set, so the symmetric side of
the connection does not change.

## Failure that is designed away

For well-formed inputs and working randomness, ML-KEM never reports an error: both
sides always end with a 256-bit value. The two sides can still disagree, with a
probability the standard calls the decapsulation failure rate. It is 2^-138.8 for
ML-KEM-512, 2^-164.8 for ML-KEM-768 and 2^-174.8 for ML-KEM-1024, which is small
enough to ignore in practice.

## The algorithm is not the implementation

Most real breaks of cryptography have come from code, not mathematics, and
ML-KEM is no exception. Decapsulation must run in constant time. Bouncy Castle's
Java library used a division whose timing depended on secret data, in versions
1.73 to 1.77, and an attacker who can time many decapsulations can learn the key.
Version 1.78 fixes it. A fault attack published in 2026 recovers the key from a
single fault injected during key generation, on an unprotected implementation
running on a small embedded processor. The defence for most readers is ordinary:
use a maintained library and keep it updated.

## What a KEM does not do

A KEM gives two parties a shared secret. It does not say who they are. Without
authentication, someone in the middle could run one exchange with each side. That
job belongs to signatures, and it is why the [next lesson](/pqc/signatures-ml-dsa-and-slh-dsa/)
is about them.
