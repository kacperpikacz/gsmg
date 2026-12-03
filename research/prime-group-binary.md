# Architect 23/16/7 prime groups as binary

**Status:** exact `wor` fragment found; no password or private key verified.

The naturally spaced Architect message contains 67 distinct BIP39 words. Two dictionary-index rules select 23 of them:

- 7 words whose zero-based BIP39 indices are prime;
- 16 words whose one-based BIP39 positions are prime.

The groups do not overlap. Preserve first-occurrence order, combine the groups in speech order, and then reverse the 23 selected words:

```text
one result process also actual three time human denial expect task
never tell build help just above key right control measure what puzzle
```

Encode the 7-word zero-based-prime group as `0` and the 16-word one-based-prime group as `1`:

```text
01110111011111101110010
```

This contains 23 bits, one short of three ASCII bytes. Insert `0` at bit position 12:

```text
01110111 01101111 01110010
   w        o        r
```

The insertion lies between `task` and `never` in the reversed word order.

## Self-referential missing-word hypothesis

The BIP39 word `word` has zero-based index **2027**, which is prime. It therefore belongs to the `0` group. Insert `word` at the required position:

```text
one result process also actual three time human denial expect task
word
never tell build help just above key right control measure what puzzle
```

Its 24 group-membership bits decode to the same `wor` fragment. This suggests a possible self-reference: the missing zero-group **word** identifies `wor`.

However, this 24-word sequence is **not a checksum-valid BIP39 mnemonic**, and `word`, `wor`, and direct choice-related phrases did not decrypt the unresolved blobs.

## Strength and limits

For a fixed random sample of 67 BIP39 words, the probability of getting exactly 7 zero-only prime indices, 16 one-only prime positions, no overlap word, and 44 neither is about **0.21%**. This is only a reference model: the rule was found after exploration, so it is not a formal discovery probability.

The binary construction still depends on:

- natural word boundaries;
- removing duplicate BIP39 words by first occurrence;
- reversing speech order;
- searching where to insert one bit.

Exact data: [prime-group-binary.json](prime-group-binary.json)
