# Architect `select` boundary: 256 words before, 77 after

**Status:** exact structural observation under the natural transcription; no final key or password verified.

## The boundary

The naturally spaced Architect message contains 334 words. Its only `select` is word **257**:

```text
256 words | select | 77 words
   16²    | choice | 7 × 11
```

The eleven words immediately before `select` are:

```text
reinserting the prime basics after which you will be required to
```

This gives a literal reading of the secondary instruction `lastwordsbeforearchichoice`: the Architect's choice word, `select`, has exactly 256 natural words before it.

The sizes align with two relevant representations:

- 256 positions form a 16×16 matrix or one 256-bit private-key-sized mask.
- 77 positions split into seven 11-bit BIP39 indices.
- 77 one-character word extractions would also fit the final blob's 64–79 byte plaintext range; an 80-byte AES-CBC ciphertext would use three padding bytes for a 77-byte plaintext.

These equalities depend on the natural word segmentation. The original decrypted Architect text has no spaces.

## 256-word prefix tests

The first 256 words were placed row-wise into a 16×16 matrix. Tested binary masks included:

- BIP39 word membership;
- membership in either prime-index word group;
- the seven-word zero-based-prime group;
- the sixteen-word one-based-prime group;
- BIP39 index parity;
- word-length and first/last-letter parity.

Rows, columns, snake paths, spirals, rotations, reflections, inversions and byte/bit reversals were tested as direct 256-bit values. Numeric matrix sums were also tested using word lengths, A1Z26 values, zeroed BIP39 indices and the yellow/blue prime groups.

No value matched either known Bitcoin address or decrypted the final Phase 3.2 blob.

## 77-word suffix

Every binary property over the 77 suffix words yields seven 11-bit values. Every such value is necessarily a BIP39 word index, so wordhood alone is not evidence.

One transformation is nonetheless unusual:

1. Encode each suffix word by the parity of its first letter's A1Z26 value.
2. Reverse the 77 bits.
3. Invert every bit.
4. Split into seven 11-bit chunks.
5. Interpret each chunk as a zero-based BIP39 index.

Result:

```text
enter again blue ability guilt remove accuse
```

The first word, `enter`, independently occurs as a decoded SalPhaseIon instruction. The sequence also contains `blue` and `remove`, which resemble other puzzle language. The remaining phrase is not coherent enough to call a decoded instruction.

Another sparse prime-group mask, inverted and read forward, gives:

```text
useful world zero lend zoo lend zoo
```

The adjacent `world zero` is interesting beside the earlier binary `wor` fragment, but the surrounding words look like boundary effects from indices close to 2047.

## Follow-up tests

The seven-word outputs were:

- joined, spaced, reversed and letter-intertwined;
- permuted in all 5,040 orders for the `enter` sequence;
- used as passwords against all unresolved blobs;
- combined with the sixteen-word prime group through the 16-B/7-Y marker masks;
- completed exhaustively into 24-word checksum-valid BIP39 mnemonics.

No meaningful decryption or known-address match was found.

First-letter, last-letter, length and A1Z26 extractions of the 77-word suffix—including reversals and SHA-256 chains at rounds 7, 16 and 23—were also tested as final-blob passwords without a meaningful decryption.

## Saved results

Data:

- [architect-256-matrix-results.json](architect-256-matrix-results.json)
- [architect-256-sums-results.json](architect-256-sums-results.json)
- [architect-77-suffix-results.json](architect-77-suffix-results.json)
- [77-mnemonic-bridge-results.json](77-mnemonic-bridge-results.json)

## Assessment

The exact `256 | select | 77` partition is the strongest new structural observation from this pass. It connects the author-style recipe's emphasis on exact representations with `matrixsumlist`, `lastwordsbeforearchichoice`, BIP39's 11-bit words and the private-key target. The tested bit assignments have not yet revealed the intended data.
