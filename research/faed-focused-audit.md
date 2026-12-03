# FAED 570-symbol focused audit

**Status, 18 October 2026:** undeciphered. No readable plaintext, exact parsed
format, AES unlock, or known-address match has been recovered.

**Restart correction:** the older cipher-family exclusions below were too broad.
Some exploratory programs looked for English in output still restricted to
`a…i`, or ranked generated digit strings as printable. That cannot validate the
underlying cipher. The fresh tests below use complete cipher → representation
pipelines, independent English prose, and synthetic recovery controls. DBBI as
the key is the user's current working hypothesis, not a proved relationship.

## Authenticated source facts

- `DBBI`/S91 contains 91 symbols from `a…i`.
- The following binary field decodes exactly to `matrixsumlist`.
- `FAED`/S570 contains 570 symbols from the same `a…i` alphabet.
- The later fields decode independently to `lastwordsbeforearchichoice` and
  `thispassword`.
- The two solved decimal fields use `a…i = 1…9` and `o = 0`; S91 and S570 have
  no `o` symbols.

S570 frequencies are strongly non-uniform but high entropy:

```text
a 54  b 49  c 52  d 49  e 69  f 57  g 107  h 58  i 75
IC = 0.1180896
entropy = 3.12034 bits/symbol (maximum for nine symbols: 3.16993)
```

No convincing repeating-key period appears in column IC for periods 2–40.
Adjacent mutual information and repeated n-grams do not independently identify
a language cipher.

## Exact dimensional relationships

```text
91 = 7 × 13 = triangular number T13
570 = 2 × 285 = 3 × 190 = 5 × 114 = 6 × 95 = 15 × 38 = 19 × 30
38 = 13 + 13 + 12
len(matrixsumlist) = 13
len(lastwordsbeforearchichoice) = 26 = 13 + 13
len(thispassword) = 12
```

The tempting identity `91 + 104 = 195 = 15×13`, where 104 is the bit length
of `matrixsumlist`, is not accepted as a construction: the binary instruction
is a delimiter/instruction like the later embedded `enter`, not necessarily
payload to append to S91.

## Previously tested constructions (not complete family exclusions)

- General A1Z26 one-/two-digit boundary decoding, scored against local English
  prose and shuffled controls.
- Reinserted-zero decimal ASCII, including uppercase and spaces (no complete
  parse exists).
- First and second phase differences modulo 9, globally and at every natural
  factor width.
- Consecutive and half-to-half base-9 pair packing with all byte offsets.
- 3×3 base-9 Bifid/fractionation at factor and matrix-sum periods.
- 3×3 Hill cipher over Z/9Z using every invertible contiguous S91 key window
  and natural matrices derived from row/column sums.
- Raw S91 repeated as a modulo-9 Vigenère key, every cyclic offset and both
  directions.
- Plaintext- and ciphertext-autokey modulo-9 variants seeded by S91.
- Literal 7×13/13×7 and 15×38/19×30 matrix sum lists, indexing, transposition,
  spiral, Z/9 arithmetic and adjacent-field keying. Independent public sealed
  experiments report the same negative boundary.

## Fresh DBBI-keyed restart

The audit extracted both strings from the original HTML and checked the source hashes.
DBBI was used as a full keyword, a stable deduplicated keyword, and a source-derived
row/column sum key. The supported operations include ordinary and Myszkowski
columnar transposition, repeated numeric keys, plaintext/ciphertext autokeys,
3×3 Hill keys and sequential transposition using DBBI's rows.

Outputs are then decoded as whole-number bases, fixed-size ASCII encodings,
base-nine pairs, base-nine triples to two base-26 letters, and ternary packing.
No word in a generated alphabet or digit string is counted as plaintext.

The implemented families produced **1,602 distinct numeric streams** and
**135,570 distinct byte outputs**, with no accepted decoding. These are
bounded negative results, not proof that the entire named cipher families are
impossible. Checks include an independently published ACA Myszkowski example
and synthetic DBBI-keyed messages whose full decoding chains recover the
original plaintext. English ranking uses Project Gutenberg's public-domain
*Pride and Prejudice*, independent of puzzle research notes.

Additional targeted checks:

- [Variable-width encodings](faed-variable-codes-results.json): 3,204 numeric spellings were checked for complete
  ASCII, zero-stripped ASCII and A1Z26 parses. No ASCII model covered the full
  stream. A1Z26 produced 1,602 complete parses, none reaching the language
  review threshold.
- [Nine-symbol models](faed-nine-symbol-results.json): 232 complete nine-digit checkerboard decodings and
  72 ambiguous three-letter-column models were tested. The column model's
  best apparent English was exceeded or matched by 18 of 20 shuffled controls.
  Thus its readable fragments are not a lead.
- [Run lengths](faed-runlength-results.json): DBBI-keyed zero-to-eight run lengths give 2,457 bits.
  Exact rectangular views show no recognizable image; 274 of 2,000 shuffled
  samples score at least as well on the maximum spatial statistic.
- [Byte keys](faed-byte-keys-results.json): 51 literal/decoded/SHA-256 DBBI keys and 26 FAED byte
  representations were checked with XOR, addition/subtraction and RC4.
  6,618 distinct outputs yielded no accepted decoding. RC4 passed the first
  RFC 6229 vector.


See the [DBBI-keyed restart results](faed-restart-results.json).

The entropy figure alone does not distinguish encrypted prose, compression,
coordinates, numerical data, or an unknown encoding. FAED's plaintext remains
unrecovered; the tests have not established DBBI's exact role.

The restart results record the independent text corpus’s download URL and SHA-256.
Implementation controls reference
the [ACA Myszkowski example](https://www.cryptogram.org/downloads/aca.info/ciphers/Myszkowski.pdf)
and the [RFC 6229 RC4 vector](https://www.rfc-editor.org/rfc/rfc6229).

Current public audits likewise classify DBBI/FAED as the open frontier and
reject padding-only Cosmic-Duality solutions:

- <https://github.com/puzzlehunt/gsmgio-5btc-puzzle/issues/106>
- <https://github.com/AppleLamps/puzle/blob/main/gsmgio-5btc-puzzle-master/SALPHASEION_PREREGISTRATION.md>
