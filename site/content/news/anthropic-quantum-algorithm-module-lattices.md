---
title: A quantum algorithm for module lattices runs in quasi-polynomial time, and is far from a threat to ML-KEM
slug: anthropic-quantum-algorithm-module-lattices
published: '2026-12-12'
source_name: Anthropic, "Galactic quasi-polynomial quantum algorithms for integral and module lattices", with three further papers and a Lean 4 formalization
source_url: https://github.com/anthropics/formal-math/tree/main/lattices
source_type: unreviewed papers
entity: Anthropic
numbers:
- Quasi-polynomial quantum running time for approximate SVP, SIVP and CVP on module lattices of small rank over power-of-two cyclotomic rings, and for random search Module-LWE of small rank
- Cost against ML-KEM-512 and ML-DSA-44 estimated by the Cryptography Incident Review Group as far above 2 to the power 1,000 quantum operations
- 132 main theorems and 190 further statements formalised in Lean 4, by the repository's own count
limits:
- The paper states that the algorithms are not practical for the parameter sets of ML-KEM and ML-DSA.
- The speed-up grows with the ring degree. ML-KEM and ML-DSA fix the degree at 256 and raise security by adding components.
- No improvement in classical attacks on any mainstream lattice system was reported, and none in quantum attacks on unstructured lattices.
- The papers are posted in a company repository, not peer-reviewed, and credited to Anthropic with no named people. Only the first paper's abstract and overview were read for this brief.
example: false
corrections: []
---

On 30 November Anthropic posted four papers on lattice problems, which it says
an internal Claude model found, with a Lean 4 formalisation. The first gives a
quantum algorithm that runs in quasi-polynomial time for several problems on
module lattices, the structure under ML-KEM and ML-DSA, including random search
Module-LWE of small rank. The paper says the algorithms are not practical for the
standards' parameter sets. The Cryptography Incident Review Group, 21
cryptographers writing in a personal capacity, puts the cost against the
smallest parameter sets far above $2^{1000}$ quantum operations and expects the
attack to be improved. The result is asymptotic. It lowers confidence in the
algebraic structure the standards use, not in lattices as such, and it argues for
the highest parameter set an application can afford.
