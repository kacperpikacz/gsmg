# First-block prime-marker audit

18 October 2026. **Status: unsolved.** This audit uses the captured secondary HTML, the established original image transcription, and archived author hints. The dramatized author-build recipe is not primary evidence.

## Exact constraints

The 91-symbol first block converts to 91 nonzero decimal digits under a=1 through i=9. Requiring B=2 or Y=25 at every prime-numbered A1Z26 output position gives **four** complete parses with one-based indexing, and **none** with zero-based indexing.

All four one-based parses have 83 or 84 output letters and therefore 23 prime positions. The original image has 24 markers, including nine yellows. The 24th prime is 89. An ordinary A1Z26 representation carrying all 24 original markers at prime positions therefore requires at least **89 + 9 = 98 digits**: one digit for every letter, plus one extra digit for each Y=25. Under zero-based positions it requires at least **90 + 9 = 99 digits**. Any additional two-digit filler increases the bound. The captured 91 digits cannot satisfy this construction, independent of the marker traversal order.

The previously tested omitted-zero-token repair also has no solutions for output lengths 89 through 96, the complete one-based length range containing exactly 24 primes. This is a rejection of that particular repair, not every possible meaning of the archived phrase “zeroed out.”

The 84-letter candidate with 16 B and 7 Y has the previously recorded exact correspondence to the image. A shorter description of the same equality is:

1. Retain original image markers 1 through 23.
2. Invert marker 21 from Y to B.

This produces `BBBBYBBBYYBBBBYBBYYBBYB`. The near-white tile lies in byte 21, so its location is compatible with the inversion. **This does not explain omitting marker 24.** The alternative earlier description—omit byte 21 and invert the last three markers—does not have unique evidential priority. Both are post-hoc descriptions of the same short tail relationship.

## Adjacent matrixsumlist interpretation

A bounded additional test applies the instruction `matrixsumlist` to the parsed first block itself. For each of the four parses, it tests all exact factor dimensions, rows/columns/snake/spiral fill orders, and all/prime/nonprime values. Prime or nonprime exclusion is implemented both by replacing entries with zero and by removal. Row sums, column sums, both concatenation orders, reversals, numeric serializations, and literal or modulo-26 letters form the password candidates.

Results:

- **19,537 distinct candidate materials.**
- **234,444 AES-256-CBC decryptions**, covering the Phase 3.2 final blob, SalPhaseIon embedded blob, and Cosmic Duality blob.
- Raw and SHA-256 hexadecimal passwords, each with SHA-256 and MD5 legacy OpenSSL derivation.
- **No fully readable payload, no review candidate, and no verified address match in the decrypted outputs.**
- Known encrypted-layer and secp256k1 positive controls passed.

The 921 padding successes were ordinary one- or two-byte padding coincidences, not evidence of decryption. This test does not cover arbitrary combinations with other clue answers, and does not claim to have tested all possible direct private keys.

See the [full first-block audit results](astra_markers_matrix.json).
