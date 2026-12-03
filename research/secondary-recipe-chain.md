# Candidate secondary recipe chain

**Status:** exploratory and unsolved. The separate `1C:3;9` branch has been
retracted as an ambiguous, post-selected ASCII coincidence and must not be used
to support this chain.

This note records the strongest clue-driven chain found after rereading `author-build-recipe.md`. Interpretive steps remain explicitly marked.

## 1. `matrixsumlist`

The first SalPhaseIon block contains 91 symbols from `a` through `i`. Arrange them as 7 rows × 13 columns and map `a=0, …, i=8`—the same zero-based convention already established by the page's binary `a=0, b=1` encoding.

The seven row sums are:

```text
[42, 52, 55, 47, 36, 50, 49]
```

As ASCII they read:

```text
*47/$21
```

This is an exact output. Its interpretation is unresolved.

One possible rebus uses the Architect's “remainder” language:

```text
47 ÷ 21 = 2 remainder 5
2 = B, 5 = E
```

That gives `BE`, fitting the page's `SHABEFOUR…` as `SHA BEFORE…`. This division/rebus step is interpretive.

## 2. `lastwordsbeforearchichoice`

In the natural Architect transcription, `select`—the speech's choice verb—is word 257:

```text
256 words | select | 77 words
```

The exact sizes are suggestive:

```text
256 = 16 × 16 = private-key bit length
77  = 7 × 11 = seven BIP39 dictionary indices
```

Using the seven row sums as backward word positions before `select` gives:

```text
and be this have at last time
```

All 5,040 permutations, normal joins and letter interleavings were tested as passwords without a meaningful decryption.

## 3. Seven BIP39 words from the 77-word suffix

Encode each suffix word by the parity of its first letter's A1Z26 value, reverse the 77 bits, invert them, and split into seven 11-bit values:

```text
enter again blue ability guilt remove accuse
```

Because every 11-bit value names a BIP39 word, wordhood alone is not evidence. The independent occurrence of `enter`, plus `blue` and `remove`, makes the result worth following.

## 4. `yinyang`

Bit inversion pairs every BIP39 index `n` with `2047 − n`:

```text
region  / enter
win     / again
tray    / blue
zone    / ability
obscure / guilt
energy  / remove
wrestle / accuse
```

The matrix row sums contain only one prime value, 47:

```text
[42, 52, 55, 47, 36, 50, 49]
prime mask:     0001000
complement:     1110111
```

Use the complementary mask to choose one word from each yin-yang pair:

```text
enter again blue zone guilt remove accuse
```

This step connects `matrixsumlist`, primes, and `yinyang` without choosing an arbitrary seven-bit mask.

## 5. BIP39 index arithmetic

Interpret `remove` literally as subtraction:

```text
guilt  = 829
accuse = 13
829 − 13 = 816
BIP39[816] = gravity
```

The result becomes:

```text
enter again blue zone gravity
```

Another exact BIP39-index equation balances the last three content words:

```text
blue    = 194
gravity = 816
light   = 1036
zone    = 2046

blue + gravity + light = zone
```

Thus the missing balancing word is:

```text
light
```

This may be the `yinyang` checkpoint: gravity/light form a semantic duality. That interpretation remains unconfirmed.

The same equation has an exact midpoint word:

```text
blue + gravity = 194 + 816 = 1010 = BIP39[1010] = layer
zone − light   = 2046 − 1036 = 1010 = BIP39[1010] = layer
```

So both sides reduce to `layer`, matching the puzzle's repeated progression through hidden layers.

Applying the phrase `enter again` as a remainder-based lookup gives one further exact connection. Treat the zero-based BIP39 index 1010 as a one-based position in the 334-word Architect message and wrap it:

```text
((1010 − 1) mod 334) + 1 = 8
Architect word 8 = remainder
```

`remainder` is not a BIP39 word, so this lookup stops rather than forming an arbitrary cycle. The indexing convention remains interpretive, but the result points back to the Architect's opening “sum of a remainder.”

## 6. Negative validation

The following were tested against the Phase 3.2 final blob, the embedded SalPhaseIon blob and Cosmic Duality:

- `gravity`, `light`, `bluezonegravity` and equation strings;
- `layer`, `nextlayer`, `anotherlayer`, and `remainder` constructions;
- `enteragainbluezonegravity` and spacing/case variants;
- `followthelight`, `followthewhitelight`, and first-hint combinations;
- every permutation and letter interleaving of the seven-word yin-yang output;
- every permutation of the reduced gravity/light phrases;
- SHA-256 chains at clue-relevant rounds;
- direct key and standard OpenSSL password conventions.

None produced readable plaintext or a matching known Bitcoin address.

## Assessment

The exact relationships are:

1. the 7×13 zero-based row sums;
2. the `256 | select | 77` word boundary;
3. the complement-paired BIP39 indices;
4. the prime-mask selection;
5. `guilt − accuse = gravity`;
6. `blue + gravity + light = zone`.

The weakest steps are choosing first-letter parity for the suffix and interpreting `remove`/the final equation as BIP39 arithmetic. A successful decryption is still required before treating the chain as the author's intended solution.
