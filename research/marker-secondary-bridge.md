# Near-white tile → original image → secondary 16/7 pattern

**Research note · 18 October 2026**

**Finding:** a proposed transformation of the original image’s blue/yellow byte markers produces exactly the same 23-letter sequence as one candidate reading of SalPhaseIon’s first block. Both contain **16 B markers and 7 Y markers**.

> **Status:** the sequence equality is verified. The delete-and-invert operation and the secondary decoding are hypotheses. No final password or private key has been recovered.

## Visual overview

```mermaid
flowchart TD
    A["Original 14×14 image"] --> B["Counterclockwise spiral<br/>24 blue/yellow byte markers"]
    A --> C["Near-white tile: #FEFEFE<br/>row 8, column 5"]
    C --> D["Spiral bit 164<br/>byte 21 · bit 4"]
    B --> E["Proposed operation:<br/>omit byte 21's marker;<br/>invert the following markers"]
    D -. "identifies the byte" .-> E
    E --> F["23 markers<br/>16 blue + 7 yellow"]
    G["SalPhaseIon first block<br/>91 letters"] --> H["Constrained A1Z26 parsing<br/>4 candidate readings"]
    H --> I["One 84-letter candidate<br/>read its prime positions"]
    I --> J["Same 23 markers<br/>16 B + 7 Y"]
    F --- K["Exact sequence equality"]
    J --- K
```

## 1. Locate the near-white tile

The original image is a 14×14 grid. The diagram below retains only the special color markers and the near-white tile. Dots stand for ordinary black or white cells; they do **not** all represent the same bit.

- `B` = 🟦 blue byte marker.
- `Y` = 🟨 yellow byte marker.
- `X` = the near-white `#FEFEFE` tile.
- Coordinates are **one-based**.

```text
     1  2  3  4  5  6  7  8  9 10 11 12 13 14
 1   .  .  .  .  .  B  .  .  .  .  .  .  .  Y
 2   .  .  B  .  .  .  .  .  .  .  B  .  .  .
 3   .  .  .  .  .  .  .  B  .  .  .  .  .  .
 4   .  .  .  .  B  .  .  .  .  .  .  .  .  .
 5   .  B  .  .  .  .  .  .  .  Y  .  .  .  .
 6   .  .  .  .  .  .  Y  .  .  .  Y  .  .  .
 7   .  .  .  B  .  .  .  .  .  .  .  Y  .  .
 8   B  .  .  .  X  .  .  .  .  .  .  .  Y  .
 9   .  .  .  .  .  B  .  .  .  .  .  .  .  B
10   .  .  B  .  .  .  Y  .  .  .  .  .  .  .
11   .  .  .  .  .  .  .  Y  .  .  .  .  .  .
12   .  .  .  .  .  .  .  .  B  .  .  .  .  .
13   .  B  .  .  .  .  .  .  .  Y  .  .  .  .
14   .  .  B  .  .  .  .  .  .  .  B  .  .  .
```

The marked tile is at **row 8, column 5**. Following the established spiral—top-left, downward, across the bottom, up the right, then inward—places it at **bit 164**.

```text
Byte 21 occupies spiral bits 161–168.

Spiral bit:  161 162 163 164 165 166 167 168
Bit value:     0   1   1  [0]  1   1   1   0
                         ↑               ↑
                      #FEFEFE       yellow marker

Byte value: 01101110 = ASCII “n”
```

**The near-white tile is not itself a blue/yellow marker.** It points to the byte whose end marker is at spiral bit 168. The proposed operation removes that byte’s marker from the marker sequence.

The audit reads the blue, yellow and near-white cell centers directly from the [original PNG](../src/primary-path/phase0/puzzle.png). The underlying URL bits use the established grid transcription because the rabbit artwork covers part of the image.

## 2. Compare the marker sequences

In spiral order, the original image has one blue or yellow marker at the end of each of its 24 message bytes:

```text
Original markers: BBBBYBBBYYBBBBYBBYYBYYBY
Counts:           15 B + 9 Y = 24
```

Separate the first 20 markers, the marker associated with the near-white tile’s byte, and the final three:

```text
                    Unchanged first 20       Byte 21    Bytes 22–24
Original image:     BBBBYBBBYYBBBBYBBYYB         Y          Y B Y
                                               ↓          ↓ ↓ ↓
Proposed action:                              omit        swap B↔Y
                                                          ↓ ↓ ↓
Result:             BBBBYBBBYYBBBBYBBYYB                    B Y B
```

The exact tail correspondence is:

| Original byte | Original marker | Proposed action | Result position | Result marker |
|---|---|---|---|---|
| 21 | 🟨 Y | Omit | — | — |
| 22 | 🟨 Y | Invert | 21 | 🟦 B |
| 23 | 🟦 B | Invert | 22 | 🟨 Y |
| 24 | 🟨 Y | Invert | 23 | 🟦 B |

```text
Transformed image: BBBBYBBBYYBBBBYBBYYBBYB
Secondary reading: BBBBYBBBYYBBBBYBBYYBBYB
                   |||||||||||||||||||||||
                   Exact match: all 23 positions
```

| Stage | Blue / B | Yellow / Y | Total |
|---|---:|---:|---:|
| Original image | 15 | 9 | 24 |
| After omitting byte 21’s marker | 15 | 8 | 23 |
| After inverting the remaining suffix | **16** | **7** | **23** |

## 3. Where the secondary sequence comes from

The first SalPhaseIon block contains 91 symbols from `a` through `i`. The tested interpretation is:

```text
a…i → digits 1…9 → A1Z26 letters
```

For example, source `b e` becomes digits `25`. That can be read as **Y** (`25`) or as **B E** (`2`, `5`). Consequently, the block has ambiguous wordless letter parsings.

The search applies this explicit constraint, motivated by the later `yellowblueprimes` hint:

> Every prime-numbered output position must contain B or Y.

**B/Y at prime positions is therefore an input assumption of this search. It is not an independent discovery.** Four complete parses satisfy the rule:

| Candidate | Parsed letters | B at prime positions | Y at prime positions | Matches the transformed image? |
|---|---:|---:|---:|---|
| 1 | 84 | 17 | 6 | No |
| 2 | 83 | 16 | 7 | No |
| 3 | 84 | 16 | 7 | **Exact match** |
| 4 | 83 | 15 | 8 | No |

The matching 84-letter candidate is:

```text
DBBIBFBHCCYGBIHABEBEIHYGGEGEYBBGEHHEBHHFBABFDHYFFCDBBFCCCGBFYEGGECYDCIBFBFFGIGYEEABE
```

Read positions `2, 3, 5, 7, 11, …, 79, 83` to get the 23 markers:

| Output marker | Prime position in candidate | Letter | Interpretation |
|---:|---:|---|---|
| 1 | 2 | B | 🟦 Blue |
| 2 | 3 | B | 🟦 Blue |
| 3 | 5 | B | 🟦 Blue |
| 4 | 7 | B | 🟦 Blue |
| 5 | 11 | Y | 🟨 Yellow |
| 6 | 13 | B | 🟦 Blue |
| 7 | 17 | B | 🟦 Blue |
| 8 | 19 | B | 🟦 Blue |
| 9 | 23 | Y | 🟨 Yellow |
| 10 | 29 | Y | 🟨 Yellow |
| 11 | 31 | B | 🟦 Blue |
| 12 | 37 | B | 🟦 Blue |
| 13 | 41 | B | 🟦 Blue |
| 14 | 43 | B | 🟦 Blue |
| 15 | 47 | Y | 🟨 Yellow |
| 16 | 53 | B | 🟦 Blue |
| 17 | 59 | B | 🟦 Blue |
| 18 | 61 | Y | 🟨 Yellow |
| 19 | 67 | Y | 🟨 Yellow |
| 20 | 71 | B | 🟦 Blue |
| 21 | 73 | B | 🟦 Blue |
| 22 | 79 | Y | 🟨 Yellow |
| 23 | 83 | B | 🟦 Blue |

The observed agreement is the **entire ordered sequence**, after applying the proposed image transformation—not merely the total of 16 and 7.

## 4. Why this is relevant to the Architect words

The natural Architect transcription has 100 BIP39 word occurrences and 67 distinct BIP39 words. Among those distinct words:

| Selection rule | Distinct words |
|---|---:|
| Zero-based BIP39 dictionary index is prime | **7** |
| One-based BIP39 dictionary position is prime | **16** |
| Neither rule | 44 |

The groups do not overlap. Their sizes permit the hypothesis **B → next word from the 16-word group**, **Y → next word from the 7-word group**.

This is a possible connection between the two paths. The grouping itself does not depend on laying the words out in a 10×10 square. Tests of this interleaving have not yielded a verified decryption.

## 5. Limits and alternative explanations

- **The transformation was proposed after inspecting the mismatch.** No recovered instruction explicitly says to omit the byte marker and invert its suffix.
- **Byte 21 is compatible but not unique.** Deleting marker **19, 20 or 21** and inverting the following markers produces the same result. The local alternating pattern makes those three operations equivalent.
- **The secondary parse is still hypothetical.** Its remaining nonprime letters have not been explained as a coherent message.
- **The original color sequence and the secondary sequence already share a 20-marker prefix.** The new relationship explains the tail through a proposed operation; it is not an independently predicted discovery.
- **The `1, 4, 21` hint is ambiguous.** The tile is bit 4 of byte 21, but the message was also posted on **1 April 2021**, which spells the same numbers.
- **The simple bit-flip URL failed.** Setting the tile’s message bit to 1 gives `gsmg.io/theseedispla~ted`. The recorded live check returned HTTP 404, while the known URL returned HTTP 200.

## Saved results

- [Exact relationship and audit output](marker-secondary-bridge.json)
- [Secondary parsing and earlier structural controls](author-endgame-results.json)
- [Prime-group interleaving tests](prime-group-bridge-results.json)
- [Live URL check](marker-url-check.json)

**Conclusion:** this is a reproducible cross-clue relationship worth investigating. It is not yet a verified solution or proof of the author’s intended operation.
