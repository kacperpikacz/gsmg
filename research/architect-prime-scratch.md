# Architect BIP39 23/16/7: clean restart

**Status, 18 October 2026:** extraction reproduced; no private key, checkpoint match, or meaningful blob decryption.

This pass starts only with the naturally spaced Architect message and the standard English BIP39 dictionary. It does not use the 10×10 grid, image-marker alignment, or Cosmic Duality.

## Reproduced extraction

The 334 natural words contain 100 BIP39 occurrences and 67 distinct BIP39 words. Deduplicate in first-occurrence order, then test both standard dictionary numbering conventions:

- 7 words have a prime zero-based BIP39 index;
- 16 different words have a prime one-based BIP39 position;
- their union has 23 words.

```text
zero-based prime (7):
puzzle measure control just denial actual one

one-based prime (16):
what right key above help build tell never task expect human time
three also process result

speech order (23):
puzzle what measure control right key above just help build tell never
task expect denial human time three actual also process result one
```

The non-overlap is automatic except for BIP39 word `able` at index 2; it is not separate evidence.

## Direct private-key interpretation

Each BIP39 value occupies 11 bits. Therefore:

```text
23 × 11 = 253 bits
```

The earlier test encoded every word by its canonical zero-based index. This restart also tests the more literal **mixed selected-prime** representation:

- a word in the 7 group contributes its prime zero-based index;
- a word in the 16 group contributes its prime one-based position.

Thus all 23 encoded values are the actual primes responsible for selection. For twelve natural orderings (speech, grouped, woven and dictionary order, each direction), four index representations were tested. At every one of 254 bit boundaries, all eight possible three-bit values were inserted. Raw, byte-reversed, bit-reversed, complemented and curve-negated forms were checked.

```text
97,536 completed 256-bit base materials
244,800 distinct valid private scalars
489,600 compressed/uncompressed address comparisons
0 matches
```

Targets were the original prize address, halving address and reported `1NULY...` checkpoint. Eight independently reproducible planted checkpoint preimages passed as controls.

## Exact answer material and group operations

The following were tested under both direct `SHA256(material) → private key` and the solved GSMG gate convention `SHA256(answer).hexdigest() → OpenSSL password`:

- source, reverse, grouped, woven and dictionary word orders;
- joined, spaced, line-separated, initials and finals;
- zero-based, one-based and mixed selected-prime number lists;
- decimal, hexadecimal, fixed-width and 11-bit serializations;
- sums, XORs, sums of squares and prime ordinal ranks;
- seven-word and sixteen-word group hashes combined by concatenation, XOR, AND, OR, masked AND, addition and subtraction;
- cycling the seven values across the sixteen with add, subtract and XOR modulo 2048;
- prime-rank lookups into Architect words and letters;
- all eight checksum-valid reverse-order endings;
- `normal` and `word` inserted at the binary `wor` position.

The exact relation below remains a plausible reason for the unusual phrase “and or,” but none of the tested serializations validates it:

```text
16 OR 7  = 23
16 XOR 7 = 23
16 AND 7 = 0
```

Final scope after deduplication:

```text
1,959 distinct answer materials
2,059 distinct private-key candidates
4,118 address comparisons
23,508 decryptions across the three unresolved blobs
0 address matches
0 meaningful plaintexts
```

## Assessment

The strongest clean fact is still the exact 7/16 partition of 23 distinct BIP39 words. The most economical direct-key construction—23 eleven-bit selected prime values plus three missing bits—does not reproduce any known address.

## Literal seven-by-eleven intertwined XOR

A later focused test found a more literal use of the sentence's roles. Encode
the seven-word group by its prime zero-based BIP39 indices and the sixteen-word
group by its prime one-based BIP39 positions. Write the seven-word group as
seven 11-bit rows, read that 7×11 matrix by columns, reverse the resulting
77-bit stream, repeat it across the sixteen row-wise 11-bit values, and XOR.
Splitting the 176 output bits back into eleven-bit zero-based BIP39 indices
gives:

```text
alpha donkey dose draw note abstract final hint
cheap hint club cable wire monitor fetch execute
```

The exact `final hint` and `fetch execute` phrases are notable and reproducible.
As a control, using one-based positions for the seven group instead produces a
different sequence ending `wire monitor primary path`. It is not yet a
solution: the raw 22 bytes, full word sequence, joined/spaced forms, and obvious
tail phrases do not decrypt the primary AES blob or match a known target
address. Reading the intertwined stream in reverse and interpreting XOR outputs
as zero-based indices still require independent justification.

The [saved XOR results](intertwined-7-xor-16.json) include the full output.

The current evidence therefore favors treating the 23 words or the 7/16 partition as a **selector or instruction applied to another puzzle object**, rather than as the private key itself. Identifying that object requires an independent clue; extending arbitrary hashes or derivation paths would add search freedom without adding evidence. The earlier `wor` / word-order-reversal branch is retired and is not used to choose an order.

## Minimal-prime binary follow-up

Removing fixed-width leading zeroes from the 23 selected prime values gives exactly 222 bits. Combining those with the 23 zero/one origin bits leaves room for exactly one BIP39 value:

```text
222 minimal prime bits + 23 origin bits + 11 BIP39 bits = 256 bits
```

Reverse speech order was used because it is the only tested order yielding the lowercase `wor` mask fragment. Four layouts were exhausted: mask then primes, primes then mask, and the origin bit before or after each prime. Every BIP39 word was inserted at all 24 selected-word boundaries.

```text
196,608 raw private-key candidates
393,216 compressed/uncompressed comparisons
0 matches
```

The origin bit was also used directly as a character selector within each selected word (first/second, first/last, and their inverses). None produced a readable instruction. Simple sums, products, group products, XORs, concatenated integers and reductions modulo the secp256k1 order also produced no target match.

See the [saved 256-bit follow-up results](prime-minimal-binary.json).

## Cross-path 16B/7Y selector

The unique width-14 secondary parse has 23 prime positions split into 16 `B` and 7 `Y` markers. A direct cross-path use assigns the sixteen one-based-prime Architect words to `B` slots and the seven zero-based-prime words to `Y` slots, preserving source or dictionary order and their reversals.

Every BIP39 checksum-valid completion of the resulting aligned 23-word orders was tested against the original, halving, and `1NULY` checkpoint addresses, with common entropy, seed and BIP32 readings:

```text
786,432 completion trials
3,082 distinct checksum-valid mnemonics
36,984 address comparisons
554,760 blob decryptions from their materials
0 address matches
0 meaningful plaintexts
```

Allowing all 7! permutations of the seven-word group can create attractive fragments such as `SUM`, `YIN`, or `ENTER` from different row-sum encodings, but no single permutation produces more than one of those signals and no clue selects the winning permutation. They are therefore search artifacts until an independent ordering rule is found.

Exact cross-path results: [prime-group-bridge-checkpoints.json](prime-group-bridge-checkpoints.json).

Exact results:

- [architect-prime-scratch.json](architect-prime-scratch.json)
- [architect-prime-materials.json](architect-prime-materials.json)

## Primary AES-only follow-up

The current working scope treats the primary Phase 3.2 trailing AES envelope
as the target and keeps the secondary door separate. This is a testable
hypothesis about the partition's purpose, not a confirmed dependency.

The extraction still gives seven prime zero-based indices and sixteen prime
one-based positions. A separate completed test exhausted all 245,157 merges
that preserve each group's speech order. Joined and spaced answers produced
980,628 primary-blob decryption attempts under the SHA-256-hex answer convention
and two OpenSSL KDF digests; none yielded readable plaintext. That earlier run
also tested secondary blobs, but performed no address comparisons.

The new primary-only script tests four explicit roles:

| Construction | Distinct answer materials | Primary AES attempts |
|---|---:|---:|
| Prime values/ranks select words or letters from the other group | 1,920 | 3,840 |
| One group keys a columnar transposition of the other | 540 | 1,080 |
| Seven words key Beaufort or Vigenere over the sixteen-word text | 120,960 | 241,920 |
| Seven BIP39 values key arithmetic/XOR over the sixteen values | 1,128,960 | 2,257,920 |
| **Total** | **1,252,380** | **2,504,760** |

The classical and numeric models exhaust all 5,040 orders of the seven words.
The sixteen-word data remains in speech or reverse-speech order. Numeric
models compare canonical indices with the actual selected primes, using a
repeating key, plaintext/ciphertext autokeys, and column-intertwined 7×11 bits.
Outputs are tested in full; attractive individual BIP39 words are not accepted
as instructions. Raw 22-byte numeric output, its hex encoding, and joined or
spaced decoded BIP39 words are separate answer representations.

Every answer is hashed once to lowercase SHA-256 hex and passed through the
OpenSSL KDF. SHA-256 is the reproduced KDF; MD5 is only a compatibility control.
Three previously solved AES gates reproduce their exact plaintext. Hand-checked
cipher/selector examples pass, and a selector-generated answer recovers an
independently OpenSSL-encrypted control message.

**Result: no readable plaintext, nested OpenSSL envelope, or padding of four
or more bytes.** Short padding results are recorded as expected noise. No
wallet addresses were derived or compared, and this new run loads no secondary
input. The negative result applies to the listed constructions, not every
possible use of the partition. The operation linking the words to the final
AES password remains unknown.

- [Exact primary-only results](primary-7-16-roles-results.json)
- [Earlier stable-merge results](stable-7-16-merges-results.json)
