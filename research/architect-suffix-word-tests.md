# Architect suffix word tests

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

- [Suffix bit readings](architect-77-suffix-results.json)
- [Mnemonic bridge tests](77-mnemonic-bridge-results.json)
