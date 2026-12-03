# SalPhaseIon prime matrix → `1C:3;9`

**RETRACTED, 18 October 2026:** do not use this as a puzzle finding. The
`1C:3;9` output depends on choosing one of four ambiguous A1Z26 parses and on
several interpretive constraints selected after inspection. It produced no
decryption or address match. The ASCII-looking row sums are treated as a
coincidence, not an intermediate decode.

This result uses four independently published instructions or hints in one deterministic chain:

```text
yellowblueprimes
characters zeroed out
matrixsumlist
as wide as the first one seen
```

## 1. Resolve the 91-symbol block

The first SalPhaseIon block contains 91 symbols `a` through `i`. Map them to decimal digits `1` through `9`, then parse the digits as A1Z26 while requiring every one-based prime output position to be either:

```text
B = 2
Y = 25
```

There are four complete parses. Exactly one has all three required properties:

- 84 output letters, divisible by the original image width 14;
- 16 prime-position `B` markers;
- 7 prime-position `Y` markers.

```text
DBBIBFBHCCYGBI
HABEBEIHYGGEGE
YBBGEHHEBHHFBA
BFDHYFFCDBBFCC
CGBFYEGGECYDCI
BFBFFGIGYEEABE
```

The seven `Y=25` tokens each consume two source digits. That accounts exactly for the length change:

```text
91 source digits − 7 extra Y digits = 84 letters = 6 × 14
```

## 2. Zero the prime characters

Replace all characters at one-based prime positions with numeric zero. Convert every remaining A1Z26 letter to its value and sum the six rows:

```text
[49, 67, 58, 51, 59, 57]
```

Interpret those six sums as ASCII:

```text
49 = 1
67 = C
58 = :
51 = 3
59 = ;
57 = 9

1C:3;9
```

The semicolon is ordinary punctuation separating the final numeric component. The natural reference is:

```text
1 Corinthians 3:9
```

## 3. Thematic confirmation

The verse describes people as fellow workers and as God's building. The surrounding passage strengthens the match:

- verse 10 refers to a wise master builder and a foundation;
- verse 14 describes a builder receiving a reward if the work remains.

Those ideas align unusually closely with the Architect adaptation's references to a wise man, investment, accomplishing something, and asking the solver to help build it. This thematic agreement was examined only after the numeric `1C:3;9` output was reproduced.

## 4. Validation and remaining boundary

The following forms were tested against the original, halving and `1NULY` checkpoint addresses and against all three unresolved encrypted blobs:

- citation spellings such as `1C:3;9`, `1Cor3:9`, and `1 Corinthians 3:9`;
- compact, spaced, upper/lowercase and alphanumeric variants;
- common English renderings of verse 9;
- phrases including `godsbuilding`, `fellowworkers`, `labourerstogetherwithgod`, `wisemasterbuilder`, `foundation`, and `receiveareward`;
- the solved-gate `SHA256(answer).hexdigest()` OpenSSL convention and exact-password controls;
- SHA-256 of each answer as a direct private scalar.

```text
131 distinct answer materials
262 address comparisons
1,572 decryptions
0 address matches
0 meaningful plaintexts
```

Eight published checkpoint preimages and the three solved encrypted gates pass
as implementation controls only. They do not validate this extraction.
`1C:3;9` is rejected as an instruction or key source.

Exact results: [corinthians-3-9.json](corinthians-3-9.json)
