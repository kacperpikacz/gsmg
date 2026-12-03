# GSMG investigation

**Outcome.** No tested construction derived the main prize address
`1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe`, the halving comparison address
`17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa`, or the reported checkpoint
`1NULY7DhzuNvSDtPkFzNo6oRTZQWBqXNE9`. No tested ciphertext interpretation
yielded independently verifiable plaintext. I found no verified
`17ucy` key to use as a positive control. [Public halving transaction record and provenance](https://github.com/floflo777/open-crypto-puzzles/blob/main/1-big-prizes/gsmg-io-5btc-puzzle/README.md)

## Original-source controls

- The original PNG yields the spiral byte-marker sequence
  `BBBBYBBBYYBBBBYBBYYBYYBY` at positions 8 through 192 in steps of eight.
  The markers are the least significant bits of the 24 decoded bytes of
  `gsmg.io/theseedisplanted`. The near-white cell is spiral bit 164 in byte 21.
  [Original PNG](/Users/kacperpikacz/Developer/Websites/gsmg/src/primary-path/phase0/puzzle.png)
- Every letter of the natural Architect transcription matches the decrypted
  continuous text. There are 256 words before `select` and 77 after, including
  exactly 24 BIP39 occurrences after it. The separate 23-distinct-word
  extraction uses dictionary-index primality and was kept as a separate
  hypothesis. [Architect transcription](/Users/kacperpikacz/Developer/Websites/gsmg/src/primary-path/phase3/assets/architect_word_message.txt)
- Archive entry 1710 confirms “Yellow has a number and so does Blue.”
  Entry 8000 mentions primes and zeroing characters. Reversing the whole bit
  stream of entry 8446 gives `yellowblueprimesmatrixsumlistlastwordsbeforearchichoiceyinyang`
  followed by instructions about the password. The original secondary page
  separately yields `matrixsumlist`, `lastwordsbeforearchichoice`,
  `thispassword`, and `enter`. [Creator archive](/Users/kacperpikacz/Developer/Websites/gsmg/research/sowut_messages.json) · [Archived secondary page](/Users/kacperpikacz/Developer/Websites/gsmg/src/secondary-path/phase.html)
- Three known decryptions, both public-key encodings, eight published
  checkpoint preimages, the BIP32 test vector, and all 36 repository tests
  passed.

## Tested constructions

All candidates were evaluated offline. The counts sum across suites and include
overlap between suites. Each direct key check covers compressed and uncompressed
public keys. Candidate password material was tested as raw bytes and as lowercase
SHA-256 hex using AES-256-CBC and the repository's EVP SHA-256 and MD5 derivations.
The ciphertexts were the original Phase 3.2 final blob, the joined and
first-line-only SalPhaseIon readings, and Cosmic Duality. Twelve- and 24-word
checksum-valid inputs were additionally checked with the empty passphrase and
the BIP32 master and four paths declared in the runner. No padding result met
the review criteria.

| Suite | Distinct bit streams within suite | Address comparisons | AES attempts |
| --- | ---: | ---: | ---: |
| Marker, URL byte, coordinate and prime operands | 620 | 23,644 | 126,640 |
| Backward lookups before `select` | 491 | 18,220 | 99,264 |
| Prime masks and zeroing on the 11-bit indices | 104 | 3,554 | 17,600 |
| Prime-sum matrix taps and exact source offsets | 938 | 36,054 | 194,176 |
| Bifid source-pair rules and Architect XOR masks | 6,646 | 79,736 | 425,280 |
| Omitted I/O symbols and the near-white position | 94 | 3,608 | 13,760 |
| Marker-selected password text | 4 | 608 | 2,272 |
| **Total** | **8,897** | **165,424** | **878,992** |

## What the original artifacts support

- Assigning the first 24 primes to the markers in spiral order gives
  blue 484 and yellow 479. Under that weighting the only blue-only
  subsets that balance the totals are `{5}` and `{2,3}`.
  In the unspaced Architect text, offsets 472 and 479 begin
  `taketheprivatekey` and `privatekey`, respectively, with zero-based
  indexing. The explicit word and letter lookups driven by those numbers
  and both balancing choices failed to validate.
  [Earlier published prime-sum and offset experiment](https://github.com/turjaun985123/gsmgiopuzzle/blob/main/experiments/071-endpoint-instructions-2026-10-14/REPORT.md)
- The 91-symbol SalPhaseIon stream cannot be segmented into 24 direct
  decimal BIP39 indices under the tested 0- or 1-based bounds, forward
  or reversed. It needs at least 31 decimal indices. Restoring lost
  decimal zeros alone cannot reduce that bound because each token's
  surviving digits already need to fit the index range. The tested
  base-nine representations also gave zero 24-index segmentations.
- The original SalPhaseIon streams reproduce the known Bifid key
  `DBIFHCEGA`, the `BTCSEED` header and the reversed even-channel
  ending `SHAKMODEST`. Re-encoding reproduces all 570 original symbols.
  The sole Z at offset 97 fixes the remaining source ranges
  `[49:285]` and `[334:570]`, with original offsets intact. Removing
  even-channel I/O leaves 256 positions. In the five tested direct
  Architect alignments, the smallest conditional permutation p-value
  was 0.178. After Z, the published row effect reproduced for the joint
  source-column pairs (conditional permutation p ≈ 0.001). The separate
  source-column marginals gave p ≈ 0.135 and 0.238 under the same shuffles.
  These local diagnostics favor studying the joint order of the paired
  source spans. The tested direct Architect alignments and the rule
  using each original marker to select one source half failed to validate.
  [Earlier published Bifid order experiment](https://github.com/turjaun985123/gsmgiopuzzle/blob/main/experiments/072-prime-bit-selector-2026-10-14/REPORT.md)

The unresolved step is a position-dependent rule for placing or reinserting
symbols in the paired source ranges. A discriminating test would derive the
rule from an original clue and predict an independent boundary or marker
before using the funded addresses and ciphertexts as verification.

## Saved evidence

[Experiment plan](plan.md) · [Structured results](results.json)
