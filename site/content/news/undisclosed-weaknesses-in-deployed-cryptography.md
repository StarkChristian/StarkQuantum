---
title: Two AI labs report weaknesses in some deployed cryptography and do not say which
slug: undisclosed-weaknesses-in-deployed-cryptography
published: '2026-12-12'
source_name: ONCD, NSA and CISA, "Joint Statement on Recent Advances in Cryptographic and Cybersecurity Capabilities", and the joint statement from Anthropic and OpenAI of 5 December 2026
source_url: https://www.cisa.gov/news-events/news/joint-statement-recent-advances-cryptographic-and-cybersecurity-capabilities
source_type: government and company statements
entity: US government; Anthropic; OpenAI
numbers:
- 2 December 2026, US government statement; 5 December 2026, statement by the two companies
- No algorithm, key size or protocol named in either statement
- Both companies moving their own systems to post-quantum cryptography in the first half of 2027
limits:
- Neither statement says which cryptography is affected, whether the weaknesses are classical or quantum, or how large they are. The methods are not being published.
- The companies say the findings do not affect NIST's post-quantum standards and are unrelated to Anthropic's lattice papers.
- Nothing in either statement can be checked from outside. This brief records what was said, not whether it is right.
example: false
corrections:
- date: 2026-12-31
  note: "Two things changed on 30 December 2026. The US government published a list of algorithms to migrate first, including DSA, pairing-based cryptography and elliptic curves such as P-256 and Ed25519. NIST published its new timeline, which disallows new use of curves smaller than 384 bits after 2027. The text below is as published on 12 December."
---

On 2 December the Office of the National Cyber Director, the NSA and CISA said
that American companies building advanced AI had disclosed discoveries affecting
"some cryptography currently in use", and that these are not an immediate and
widespread threat. On 5 December Anthropic and OpenAI said the discoveries were
theirs, made separately while testing unreleased models: weaknesses in the
underlying mathematics that have always existed, outside NIST's post-quantum
standards and unrelated to the lattice papers of 30 November. Neither statement
names an algorithm, and neither company will publish its methods. NIST said on 3
December that it will soon publish a more aggressive deprecation timeline. A
reader cannot judge the weaknesses. What can be judged is the response: deadlines
for retiring RSA and elliptic curves are moving earlier.
