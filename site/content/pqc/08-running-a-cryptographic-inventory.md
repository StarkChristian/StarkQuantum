---
title: Running a cryptographic inventory
slug: running-a-cryptographic-inventory
order: 8
level: Intermediate
published: 2027-01-02
reviewed: 2027-01-02
revisions:
  - date: 2027-01-02
    note: Published.
summary: >-
  What to write down about each use of cryptography, what scanning tools miss,
  and how to make the next change of algorithm cheaper than this one.
check:
  - q: >-
      Why is a list of algorithms and key lengths not yet a useful inventory?
    a: >-
      It does not say how long the data must stay protected, who can change the
      system, or what depends on it. Those decide the order of the work, and a
      scanner cannot tell you any of them.
  - q: >-
      A scan of your network traffic finds no RSA. Why might you still depend on it?
    a: >-
      The scan sees only the connections it captured. RSA can still be used in
      firmware signing, in stored files, inside a purchased product, or in a
      connection that was not made during the scan.
  - q: >-
      Why can supporting many algorithms make a system less secure?
    a: >-
      More options mean more code and more ways to go wrong. If the negotiation
      is not protected, an attacker can push both sides to the weakest option
      that is still allowed.
sources:
  - name: 'NIST CSWP 39, "Considerations for Achieving Crypto Agility" (December 2025, updated 29 June 2026)'
    url: https://csrc.nist.gov/pubs/cswp/39/upd1/considerations-for-achieving-crypto-agility/final
    note: Sections 1 to 5 and 6.1 to 6.3 were read, for the definition, the Triple DES history, hardware, gateways and the cost of complexity.
  - name: 'CISA, "Strategy for Migrating to Automated Post-Quantum Cryptography Discovery and Inventory Tools" (15 August 2024)'
    url: https://www.cisa.gov/resources-tools/resources/strategy-migrating-automated-post-quantum-cryptography-discovery-and-inventory-tools
    note: Read in full. It describes the tools of 2024, for US civilian agencies.
  - name: 'NIST SP 1800-38B, "Quantum Readiness: Cryptographic Discovery" (preliminary draft, December 2023)'
    url: https://www.nccoe.nist.gov/sites/default/files/2023-12/pqc-migration-nist-sp-1800-38b-preliminary-draft.pdf
    note: Sections 1.4 and 4.1 were read, for the three places to look. It is a draft, and no final version was found on 2 January 2027.
  - name: 'US Office of Management and Budget, M-26-15, "Execution of the Migration to Post-Quantum Cryptography" (24 June 2026)'
    url: https://www.whitehouse.gov/wp-content/uploads/2026/06/M-26-15-Execution-of-the-Migration-to-Post-Quantum-Cryptography.pdf
    note: Read in full, with appendices. It binds US federal agencies, not other organisations.
  - name: 'OWASP CycloneDX, "Authoritative Guide to CBOM" (second edition, October 2025)'
    url: https://cyclonedx.org/guides/OWASP_CycloneDX-Authoritative-Guide-to-CBOM-en.pdf
    note: The list of asset types was read. CycloneDX 1.7 is also the standard ECMA-424, second edition.
further:
  - title: Hybrid key exchange and where to start
    url: /pqc/hybrid-key-exchange-and-where-to-start/
  - title: Are you already late?
    url: /pqc/are-you-already-late/
  - title: Post-quantum deadlines by country
    url: /pqc/deadlines/
---

## What one entry needs

An inventory is a list of every place you depend on cryptography. A list of
algorithms is only part of it. To plan from it, you need to know what each entry
protects and who can change it. Here is an invented example of one entry.

| Question | Example answer |
|---|---|
| Where is it used? | VPN between two offices |
| What does it do? | Key exchange |
| Algorithm and key length | Elliptic-curve Diffie-Hellman, P-256 |
| What does it protect, and for how long? | Patient records, for decades |
| Who can change it? | The vendor, through a firmware update |
| What depends on it? | Both offices must change together |

The first three answers show whether the entry is affected. The last three
decide its place in the queue.

## Three places to look

A draft guide from NIST's cybersecurity centre divides the search into three
areas:

- **Code.** Search your own repositories for calls to cryptographic functions,
  and repeat the search on every build.
- **Installed systems.** Scan the files on servers and laptops, including
  programs for which you have no source code.
- **Network traffic.** Watch which protocols and algorithms connections really
  use.

Each finds things that the others miss. A network capture shows nothing about a
signature checked once at start-up. A code search shows nothing about the
appliance you bought.

## What tools cannot tell you

In 2024 the US cybersecurity agency CISA compared discovery tools with the nine
items that US agencies had to report for each system. Tools could help with three
of them: the algorithm with its use and key length, the software package, and the
operating system. CISA knew of no tool that could collect the others. One of
those was how long the data needs protection.

CISA also warned that cryptography embedded in software packages or custom
applications may not be found, and that agencies may have to ask the vendor.
Tools may have improved since then. The lifetime of your data is still a question
for the people who own it.

So plan for two kinds of work: scans that repeat, and questions to people. Ask
each vendor which algorithms the product uses, whether they can be changed by an
update, and when post-quantum support will arrive.

## Keep it alive

An inventory made once is soon out of date. The US government's memorandum of
June 2026 asks its agencies for one that is updated continuously, by automated
tools wherever possible, and kept as a *cryptographic bill of materials* (CBOM).
That is a machine-readable list. The CycloneDX format, for example, describes
algorithms, certificates, protocols and keys.

The format matters less than the habit. A spreadsheet with an owner is more use
than a perfect file that nobody opens.

## Make the next change cheaper

NIST defines *crypto agility* as the capabilities needed to replace and adapt
algorithms while security and operations continue. Its own history shows why that
matters. AES was standardised in 2001 to replace Triple DES, which was finally
disallowed in 2024. The change took 23 years.

Four choices help:

1. **Keep algorithms out of the application.** Call a cryptographic library, and
   choose the algorithm in configuration.
2. **Leave room.** Post-quantum keys and signatures are larger, so a fixed buffer
   or database field can block a change.
3. **Look hard at hardware.** Functions built into a chip cannot be changed. If a
   device checks its firmware with a fixed key and algorithm, that signature has
   to last as long as the device.
4. **Put a gateway in front of what you cannot change.** NIST describes this for
   old systems: a separate component does the modern cryptography around them.

Agility has a price. NIST warns that more options add complexity and can give an
attacker more to work with. If negotiation is not protected, an attacker may steer
both sides to a weak algorithm. Support the algorithms you need, and remove the
old ones when their time is over.

## A first month

Start small. Take the one system that holds your longest-lived secrets. Fill in
the six answers above for everything it connects to. Send the vendor questions
now, because those answers take the longest. Then run one scan and compare it with
what you wrote down. The differences show you how much you do not yet know.
