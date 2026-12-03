# Architect 16×16 / 77-word boundary audit

**Status, 18 October 2026:** exact number structure, no recovered key or
decryption.

## Exact structure

- The natural Architect rewrite has 334 words.
- `select` is word 257: exactly 256 words precede it.
- Exactly 77 words follow it.
- Thus the boundary is `256 | select | 77`, where `256 = 16²` and `77 = 7×11`.
- Word position 257 is prime and equals `256 + 1`.
- The corresponding normalized film excerpt has 148 words before `select` and
  50 after it. The `256/77` structure is created by the puzzle rewrite rather
  than inherited unchanged from the film.
- The Architect BIP39 partition independently contains 23 words split into 16
  one-based-prime positions and 7 zero-based-prime indices.

## 16×16 prefix checks

The 256 words before `select` were arranged row-wise as a 16×16 matrix.

- BIP39 membership, selected-prime membership, 7-group membership, 16-group
  membership, index parity, word length parity, first/last-letter parity and
  prime-valued word lengths do not draw a readable visual glyph.
- Raw row and column sums of word lengths, first letters, last letters, A1Z26
  totals and zeroed BIP39 indices do not decode as readable ASCII or modular
  alphabet text.
- No row/column vector exactly matches the lengths of the final sixteen words
  before `select` under the tested direct, reversed or complemented readings.
- First-letter parity gives seven prime row-plus-column totals. Comparing row
  versus column at those positions produces `1000001`, ASCII `A`. Other natural
  word-bit rules do not continue an ASCII sequence.
- Sliding the same rule across all 79 possible 256-word windows gives scattered
  printable values rather than a message, weakening the isolated `A` result.

## Corrected 77-word test

The decoded instruction says `lastwordsbeforearchichoice`. Earlier work encoded
the 77 words *after* `select`. The literal last 77 words *before* `select` have
now been tested with BIP39 membership, both prime-index conventions, word-length
parity, first/last-letter parity and first/last-letter primality, including
reverse and inversion.

The resulting seven-word BIP39 sequences contain isolated ordinary words such
as `secret`, `keep`, `update` and `task`, but no coherent instruction. Joined,
spaced, initial, final, intertwined and raw-bit forms do not decrypt the primary
AES blob or match a known address.

Full result: `research/architect-77-before-select.json`.

## Stronger separate 7/16 result

The most notable current result does not require the 16×16 mapping. A
literal 7×11 intertwined-key XOR over the two Architect BIP39 groups decodes to
a sixteen-word sequence containing `final hint` and ending `fetch execute`.
The all-one-based control ends `primary path`. This is reproducible but still
does not open the primary AES blob. See `research/intertwined-7-xor-16.json`.
