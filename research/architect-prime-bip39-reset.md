# Architect BIP39 23/16/7 reset

**Status:** exact 23/16/7 extraction, with author intent unconfirmed; no matching wallet or blob decryption. The Astra review below supersedes the earlier assessment of evidential strength.

This note deliberately ignores the later 10×10 and secondary-path hypotheses and starts from the natural Architect text.

## Extraction rule

The natural transcription contains:

```text
334 words
100 BIP39 word occurrences
67 distinct BIP39 words
```

Among the 67 distinct BIP39 words:

- 7 have prime zero-based dictionary indices;
- 16 have prime one-based dictionary positions;
- the groups do not overlap (automatic here, because the only BIP39 word with both consecutive indices prime is `able`, which is absent);
- their union contains exactly 23 words.

### Seven zero-based-prime words

```text
puzzle measure control just denial actual one
```

### Sixteen one-based-prime words

```text
what right key above help build tell never task expect human time
three also process result
```

### Combined first-occurrence speech order

```text
puzzle what measure control right key above just help build tell never
task expect denial human time three actual also process result one
```

## Reproducible source-dialogue control

A new control uses only the corresponding film passages actually adapted by the puzzle: the opening explanation/question, denial response, and prime-program/23-16-7 paragraph. Character labels and intercut reactions are excluded. The public transcript writes the three numbers as digits, so both literal-token and spoken-number normalizations are recorded:

```text
film, literal digits:        5 zero +  6 one = 11 selected
film, spoken number words:   5 zero +  7 one = 12 selected
puzzle rewrite:              7 zero + 16 one = 23 selected
```

The film controls also fail the second exact equality:

```text
film, spoken numbers: 39 distinct BIP39 words; 46 prime word positions
puzzle rewrite:       67 distinct BIP39 words; 67 prime word positions
```

Relative to the spoken-number source, the puzzle removes selected word `matrix`, adds `actual`, `just`, and `puzzle` to the zero-based group, and adds `above`, `also`, `build`, `expect`, `help`, `key`, `never`, `task`, and `tell` to the one-based group. Thus the published rewrite creates the exact 7/16/23 split under this fixed comparison; the source dialogue does not already contain it.

This establishes a real difference between source and rewrite. It strengthens the intent hypothesis but does not identify the final operation or constitute a cryptographic validation.

- [Film-control data](architect-film-control.json)

## Reverse order and the checksum word `female`

The group-membership mask supplies a possible instruction for choosing the order. Encode the 7-word group as `0` and the 16-word group as `1`. Reverse speech order and insert a zero bit at position 12:

```text
01110111 01101111 01110010
   w        o        r
```

`WOR` could abbreviate **word order reverse**. This interpretation was chosen after exploring orders and insertions. The initially proposed BIP39 word `word` has prime zero-based index 2027, so it supplies the required `0` bit, but many other words do too and that particular completed mnemonic fails its checksum.

Reverse the 23 selected words in speech order:

```text
one result process also actual three time human denial expect task never
tell build help just above key right control measure what puzzle
```

For this fixed 23-word prefix, eight BIP39 words can be appended to produce a checksum-valid 24-word mnemonic. Every fixed 23-word prefix has exactly eight valid endings; the count itself is guaranteed by BIP39:

```text
admit carbon female glue oil recipe task unit
```

One is `female`, matching the original Architect line's “16 female, 7 male.” The resulting valid mnemonic is:

```text
one result process also actual three time human denial expect task never
tell build help just above key right control measure what puzzle female
```

Entropy:

```text
9ab6faae03a02fc23893763a6a0b784a8dec3b9ac3cb008f42e717b89ff3abba
```

Within the 54 previously searched orders, only reverse speech order permits an all-lowercase three-byte output after inserting one bit: `wor` at position 12 or `wwr` at position 13. This makes the order worth retaining as a hypothesis; expanding `wor` as “word order reverse” remains an interpretation selected after seeing the output.

## Validation performed

The following did not match the original or halving comparison addresses:

- entropy as a raw private scalar;
- reversed entropy and SHA-256 of entropy;
- BIP39 seed with an empty passphrase;
- common BIP32 derivation paths;
- every permutation of the seven-word group as a joined, spaced or letter-intertwined BIP39 passphrase;
- direct mnemonic text and seed material as passwords for the unresolved blobs.

The exhaustive seven-word passphrase run checked:

```text
15,131 passphrases
136,179 derived keys
272,358 public-address comparisons
```

No known-address match was found.

## Astra review, 18 October 2026

The extraction counts are reproducible, but several apparent confirmations are dependent or reflect searched alternatives:

1. Disjointness supplies no additional evidence: consecutive primes can only be 2 and 3, corresponding here to the absent word `able`.
2. The 54 existing word orders and 24 insertion positions produce 10,597 distinct checksum-valid phrases. `female` works in eight order/position combinations; appending it works once, in reverse speech order. `male` is not in the BIP39 dictionary.
3. The `wor` insertion needs a zero-group word at position 12. Among the 309 zero-based-prime dictionary words, exactly one makes that particular mnemonic checksum-valid: `normal` (index 1201). The previously proposed `word` fails the checksum. This is another candidate, not a recovered instruction.
4. All 10,597 completed phrases were retested against the reported `1NULY...` checkpoint as well as the original and halving addresses. The documented entropy, seed-half, master and common-child readings produced no match. Eight independently published checkpoint preimages passed as positive controls.

The remaining question is whether these words are intended as a mnemonic, password material, or neither. A meaningful decryption or exact address match is still required.

- [Astra inference audit](astra-architect-audit.json)
- [Checkpoint search results and exact scope](checkpoint-candidate-results.json)

Saved results

- [prime-groups-fresh-results.json](prime-groups-fresh-results.json)
- [female-mnemonic-passphrases.json](female-mnemonic-passphrases.json)
