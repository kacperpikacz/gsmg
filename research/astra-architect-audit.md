# Architect 23/16/7: inference audit

The 7/16 split is real under the current transcription and extraction rule. It remains a lead, not evidence sufficient to establish author intent or a recovered key. The binary reversal is the most selective surviving observation in the existing 54-order family. The checksum and film-control claims need narrower interpretations.

Full counts, all 2,048 dictionary completion frequencies, and candidate locations are in [astra-architect-audit.json](astra-architect-audit.json). The original notes were not edited by this audit.

## Exact extraction facts

The 334-token transcription contains 100 BIP39 occurrences and 67 distinct dictionary words. Deduplication followed by the union of zero-based and one-based prime dictionary indices selects 23 words: 7 and 16 respectively. Without deduplication, the selected words occur 29 times.

The two groups' disjointness adds essentially no evidence: consecutive integers can both be prime only at 2 and 3. The only dictionary overlap is `able` at index 2, which is absent here. Both full dictionary prime groups contain 309 words; each has 308 exclusive members.

The previous uniform-dictionary fixed-rule probability, approximately 0.00210 for exactly 7/16/no overlap among 67 sampled words, is mathematically valid for that artificial sampling model. English word selection is not uniform over BIP39, and the extraction rule was identified after exploration. It is not a discovery p-value.

## Checksum calibration against the existing search family

| Measurement | Result |
|---|---:|
| Existing distinct orders | 54 |
| All 24 slots × all 2,048 dictionary words | 2,654,208 trials |
| Valid insertion events | 10,602 |
| Distinct valid completed mnemonics | 10,597 |
| Append-only completions | 432 |
| Distinct words among append-only completions | 391 |
| `female` valid insertion events | 8, across 8 orders |
| `female` append-only completions | 1, reverse speech order |

`male` is **not** in BIP39. A two-gender multiple-testing calculation would therefore be incorrect. Every fixed 23-word prefix necessarily has eight valid final words; that count itself supplies no evidence.

Under the SHA-256 random-oracle reference, a specified final word passes with probability 1/256. Searching 54 independent prefixes would give approximately 19.05% probability of at least one `female` endpoint. This is a heuristic calibration, not an exact family-wise discovery probability for the exploratory pipeline. Allowing all 24 slots produces an expected 5.0625 events per specified dictionary word; `female` has 8, and 304 dictionary words have at least 8. For thematic comparison, `choice` has 9 events, `source` 11, `word` 4, and `normal` 7. These thematic words were not preregistered; the JSON reports all dictionary words to expose selection freedom.

## What the binary result actually narrows

Across the same 54 orders, 24 positions, and both inserted bits, the 2,592 insertion events produce 40 printable outputs (29 distinct). Only two are entirely lowercase letters:

- Reverse speech order, zero inserted at slot 12: `wor`.
- Reverse speech order, zero inserted at slot 13: `wwr`.

Thus reverse speech is uniquely selected within this family **if** the objective is a three-letter lowercase output. Interpreting `wor` as “word order reverse” is an additional semantic choice. The bit polarity and single-bit insertion are also assumptions.

An exact combinatorial reference over all 245,157 masks with seven zeros and sixteen ones finds that 2,577 masks (1.051%) admit some lowercase three-letter output after one inserted bit. Seven masks admit the specific output `wor`. These are conditional reference frequencies, not discovery p-values; `wor` was noticed after inspection. The 54 orders are correlated and produce 52 distinct masks, so their probabilities should not be multiplied as independent evidence.

The inserted zero does not uniquely identify `word`: 309 zero-prime dictionary words supply zero under the implemented mapping. `able` is ambiguous between the two groups; excluding it leaves 308 exclusive choices. At the `wor` slot, exactly one zero-prime insertion also passes the mnemonic checksum: **`normal`**, index 1201. The proposed insertion `word` fails the checksum. The valid `normal` phrase and entropy are recorded in JSON. This is a useful bounded alternative, already included in the prior exhaustive 10,597-mnemonic search, whose recorded address matches were empty. It is not a new wallet solution.

The `female` endpoint and the `normal`/`wor` insertion are different 24-word completions of the same 23-word list. They must not be presented as one simultaneously validated mnemonic.

A separate [bounded `normal` follow-up](astra-normal-candidate.json) tested eight passphrases: empty, the seven-word group joined/spaced/intertwined, `female`, `normal`, `yinyang`, and `thematrixhasyou`. For each it checked `m` and three standard branches through index 23, plus direct seed halves and the mnemonic entropy: 601 key candidates, 1,202 compressed/uncompressed address comparisons against the original prize, halving, and `1NULY` checkpoint. It also made 120 AES-256-CBC attempts across the three blobs using full seeds, entropy, and SHA-256 of the spaced phrase, with raw/SHA256-hex password transforms and SHA256/MD5 EVP derivation. All address matches and meaningful decryptions were empty; three padding-only results were noise. Existing decryption controls and all eight published checkpoint controls passed.

## Film control provenance

**Update, 18 October 2026:** this section is superseded by a new matched-passages control with a saved source excerpt, explicit boundaries, tokenization rules and source hash. See [architect-film-control.json](architect-film-control.json). That control finds 5/6/11 with literal transcript digits or 5/7/12 with spoken-number normalization, versus 7/16/23 in the puzzle rewrite.

No source transcript, extraction script, precise endpoint, or source hash reproducing the reset note's claimed original-film `16 + 18 = 34` was located during the audit. The related source in the older follow-up results is an [OCR screenplay](https://overblack.org/script/the-matrix-reloaded-2003). It confirms that the original already contains the 23/16/7 people/gender counts and the prime-program language. It also interleaves dialogue, action, and other scenes, and contains OCR errors; it does not establish the provenance of the claimed 34-word control.

A full scene and a 334-word rewrite differ in length and vocabulary. Different selected-word totals do not establish intentional tuning. A defensible control would preserve a documented transcript, identify only the corresponding borrowed passages, specify treatment of dialogue labels and contractions, and compare the dictionary sets added and removed. Until then, the original-film comparison should be marked unverified rather than cited as strong independent support.
