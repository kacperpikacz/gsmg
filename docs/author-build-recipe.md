# How I built the GSMG puzzle

> **A dramatized author account.** The first-person voice and design motives below are imagined. The mechanics come from the puzzle files and reproduced decryptions. This is not a statement by the real creator or a disclosure of a recovered private key. The proposed halving-key placement is explicitly hypothetical.

I'm the author of the GSMG puzzle. Today I'm going to walk you through how I designed it, starting with a Bitcoin private key and ending with two paths that appear to approach the same secret.

I want the experience to feel like entering a system. At first you can see only its surface. Each correct interpretation gives you enough information to notice the next layer. Film dialogue, music, chess and computer security give me a vocabulary for that experience.

## 1. First I create the prize, then I design its hiding place

I generate candidate Bitcoin keys until the corresponding address begins with `1GSMG`. I keep the successful private key as `K_main` and put its public address on the puzzle image. That search produces the key/address pair; the prefix does not tell a solver the key. [Vanitygen's original documentation](https://github.com/samr7/vanitygen) illustrates this process.

Now I have two separate design decisions: what information will eventually reveal `K_main`, and what answer will unlock that information. I can choose an ordinary phrase as an encryption password after generating the vanity key. I do not have to make the phrase itself generate the vanity address.

I also need to decide when I will introduce a second key, if there is one. I leave that as an endgame decision; the actual puzzle does not establish that the halving wallet is another prize.

## 2. Phase 0: I make the picture teach you how to read

My entrance is `gsmg.io/theseedisplanted`. It has 24 ASCII characters: 192 bits. A 14×14 grid has 196 cells, so I can place the message and append four zero bits.

I lay those bits down counter-clockwise from the top-left corner: down the left edge, across the bottom, up the right edge, across the top, then inward. White represents zero and black represents one. At every eighth message bit, I replace white with yellow or black with blue.

That choice gives the colors two jobs. They still carry the correct binary value, while their regular spacing suggests byte boundaries. The visible picture contains a clue to its own encoding.

I add the rabbit because it connects immediately to the invitation in *The Matrix* and to Alice's journey into an unfamiliar world. The film explicitly connects its choice of pills with Wonderland imagery. This gives the solver a reason to follow a hidden route. [The Matrix shooting screenplay](https://www.screenplays-online.de/screenplay.php/99)

There is also a literal matrix here: a rectangular array of values. That lets the same word refer to a film and a mathematical object later.

The original contains one near-white `#FEFEFE` tile at **outer-grid row 8, column 5**. I reproduce it when matching the image, but its intended additional function is unresolved. It would be premature to invent a purpose merely because the pixel differs.

The caption and Bitcoin address remain visible. Later I can reuse those visible characters as another input. The image can support more than one entrance without storing both private keys in its colored cells.

[Local image mechanism](/Users/kacperpikacz/Developer/Websites/gsmg/src/primary-path/phase0/README.md)

## 3. Phase 1: I connect the seed to a song and hide the interface

At the decoded URL, I show image fragments that can be rearranged into a title and artist: `WAR + NING`, and `LO + GIC`. They lead to Logic's *The Warning*.

The planted-seed wording links the URL to the song. The song's phase language then helps identify the flower-through-concrete line used for the password. I take its exact words, lowercase them and remove spaces. The exact accepted string is preserved in the [Phase 1 write-up](../src/primary-path/phase1/README.md).

I hide the password form with HTML styling. This adds a second lesson: the page contains more than the browser initially displays. Looking at source is a useful action in this world.

The design connection is deliberate in this reconstruction: seed, growth, a new phase, then a door. The word “seed” also evokes cryptocurrency wallets, but this solved step does not require a BIP39 mnemonic. Its established role is the music/URL connection.

## 4. Phase 2: I turn the Matrix reference into an exact cryptographic answer

The next URL points to the Merovingian's conversation about choice, power and cause and effect. The Keymaker reference also fits the story I am telling: access to doors depends on possessing the right key.

The answer I need is `causality`. I make it the first part of the next construction and the answer that opens the first encrypted block. [Matrix Reloaded transcript](https://www.matrixfans.net/movies/the-matrix-reloaded/transcript/)

Here I make the encryption convention explicit. In the reproduced, solved gates:

```text
exact answer text
    → SHA-256, written as lowercase hexadecimal
    → OpenSSL password
    → AES-256-CBC decryption
```

The OpenSSL password then undergoes its own legacy SHA-256 key-and-IV derivation with an eight-byte salt. The answer digest is not simply passed as a raw AES key.

As a designer, I can now put difficult recognition puzzles in front of a reliable lock. Once the answer is exact, the lock either opens into the intended text or it does not. Casing and spaces become part of the puzzle's construction.

## 5. I move from a fictional Keymaker to real key-management hardware

Inside the first decrypted block, I place an episode-style reference to *Mr. Robot*, security terminology, a Latin-moon clue, and an initial-letter clue. The accepted answers are:

```text
Safenet
Luna
HSM
```

The references converge on real equipment. An HSM is a hardware security module used to protect cryptographic keys and perform cryptographic operations. The Luna product family therefore gives the fictional Keymaker a technical counterpart. [Thales: Luna HSM overview](https://www.thalesdocs.com/gphsm/luna/7/docs/pci/Content/Product_Overview/the_luna_hsm.htm)

“Latin moon” gives me a route to `Luna`. The initials of the puzzle's “How so mate” wording give `HSM`. The *Mr. Robot* reference keeps the investigation within the world of computing, institutional power and security.

I preserve `Safenet`, `Luna` and `HSM` exactly as the accepted password fragments. Modern brand styling does not override the bytes used by the puzzle.

The block also contains the arithmetic material beginning `X 2 S H 4 Y 0 Q B 15`. I retain it. The working seven-part password does not establish that every line of this extra material has been fully explained.

## 6. I connect money and authority to Bitcoin's source code

For the next fragment, I start with Norton's theorem. The name can lead the solver toward Norton security software, its competitor McAfee, and then presidential references. That is a plausible reconstruction of the association chain, rather than a verified account of every intermediate link. The accepted endpoint is `11110`, associated with Kennedy's Executive Order 11110.

This lets the subject move from cryptographic security into the question of who controls money. I can then make the transition to Bitcoin feel like part of the same story. The [public solve notes](https://github.com/puzzlehunt/gsmgio-5btc-puzzle) record this interpretation alongside the confirmed password fragments.

Some intermediate associations in that chain remain interpretive. The final string is much firmer evidence because it participates in a password that decrypts the next stage successfully.

I use the five characters `11110` literally. Its binary-looking appearance does not mean the solver should replace it with the decimal number 30.

The political story surrounding the clue should be read carefully. Executive Order 11110 concerns delegated Treasury functions involving silver certificates; the puzzle's suggestive narrative is not historical proof of an assassination theory. [Executive Order 11110 in the Federal Register](https://www.govinfo.gov/content/pkg/FR-1963-06-07/pdf/FR-1963-06-07.pdf)

Next I bring the solver to Bitcoin's genesis material. Its coinbase contains a newspaper headline about a banking bailout. The puzzle points to a specific old source-code line and asks for the hexadecimal material following a particular value.

That connects the theme of monetary institutions to an exact computer representation. I want the source string, including its `0x` prefix and required capitalization. Replacing it with a paraphrase of the headline would lose the exact answer. Bitcoin Core still documents the genesis transaction and its embedded message. [Bitcoin Core genesis construction](https://github.com/bitcoin/bitcoin/blob/master/src/kernel/chainparams.cpp)

The literal fragment used by this puzzle is retained in the [Phase 3 password parts](../src/primary-path/phase3/README.md).

## 7. I use chess to make you question the obvious objective

Now I give you a FEN position and tell you that a Buddhist must move. In the logic of this riddle, that invokes avoiding immediate mate.

The starting position is:

```text
B5KR/1r5B/6R1/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 w - - 0 1
```

The surprising answer is **Rc6**, moving White's rook from g6 to c6. A local legal-move check found fourteen legal White moves; this is the only one that avoids immediate checkmate.

Why does it work? Moving the rook off g6 uncovers the white bishop on h7, checking the black king on e4. But placing that rook on c6 also interrupts the a8–e4 diagonal. This frees Black's rook on b7 from its pin, allowing **Rxh7**, which removes the checking bishop.

The accepted resulting FEN is:

```text
B5KR/1r5B/2R5/2b1p1p1/2P1k1P1/1p2P2p/1P2P2P/3N1N2 b - - 0 1
```

I require that exact serialized string, including its spaces and counters. A chess program's normalized counters may differ; the encryption password uses the captured puzzle string.

Chess also belongs naturally beside Alice imagery: *Through the Looking-Glass* organizes Alice's journey around a chess game. That is a thematic connection, while `Rc6` and the resulting FEN are concrete mechanics. [Carroll's original text](https://www.gutenberg.org/files/12/12-h/12-h.htm)

## 8. I make seven answers open one gate

I now have seven fragments with quite different origins:

```text
causality + Safenet + Luna + HSM + 11110 + genesis_hex + Rc6_FEN
```

Here `+` means concatenation, without inserting additional separators. The FEN retains its internal spaces.

The exact joined string has **227 characters**. Its SHA-256 digest is:

```text
1a57c572caf3cf722e41f5f9cf99ffacff06728a43032dd44c481c77d2ec30d5
```

I use that as the OpenSSL password protecting Phase 3. The seven-part structure makes the solver combine the results of several different kinds of work. It also gives every numbered part a precise function.

When constructing the actual files, I write the later plaintext first and then encrypt it into the earlier page. The solver encounters those dependencies in the opposite direction.

## 9. Phase 3: I question causality and return to Alice

Having made `causality` important, I ask what follows if the Merovingian's view is incomplete. This keeps the next phase connected to the previous one.

The three accepted answers are:

| Reference | Accepted fragment | Connection I am using |
|---|---|---|
| Jacque Fresco | `jacquefresco` | A different way of thinking about the future and social systems |
| Alice-themed time question | `giveitjustonesecond` | The rabbit/Cheshire Cat imagery returns, with an exact prefix instruction |
| Heisenberg | `heisenbergsuncertaintyprinciple` | A recognizable physical principle concerning limits on paired measurements |

Fresco's *The Choice Is Ours* provides an especially direct thematic counterpoint to the Merovingian's treatment of choice. His writing also discusses humanity's ability to shape the future. The accepted name is verified; which of these associations the creator specifically intended is a design interpretation. [The Venus Project's documentary](https://www.thevenusproject.com/multimedia/the-choice-is-ours-2016-official-full-version/), [Fresco's future-oriented writing](https://www.thevenusproject.com/multimedia/a_design_for_the_future/)

For the second answer, I use the familiar Alice-associated prompt as it appears in the puzzle. I explicitly instruct the solver to prepend `giveit`. The successful decryption establishes the resulting string; it does not establish that the quotation originated in a particular Carroll book or film.

For the third, the uncertainty principle supplies a technical answer. Its thematic contrast with certainty does not turn it into a scientific proof of free will.

The joined 62-character answer hashes to:

```text
250f37726d6862939f723edc4f993fde9d33c6004aab4f2203d9ee489d61ce4c
```

That password protects the Phase 3.2 package.

## 10. Phase 3.2: I let the Architect address the solver

I borrow the Architect's manner and adapt the speech to the puzzle. The solver becomes the person being tested by a designed system. References to returning to source, carrying code, choice and rebuilding something all fit that setting.

I join the speech into lowercase letters and encode it with Beaufort using `thematrixhasyou`. I then disguise the representation through the EBCDIC-related transformation used by the puzzle.

The nearby wording supplies several clues at once. “Beautiful” and a strategic stronghold suggest the name Beaufort. The two number-pairs in “one for one, four for one” suggest **1141**, the encoding clue. Familiar Matrix screen language identifies the cipher key.

The recorded byte transformation uses `cp273` for this character repertoire.

The numbers **23, 16 and 7** already occur in the film's Architect speech, describing a selection of people. I change the surrounding vocabulary in the puzzle. That makes the numbers worth examining, but their presence alone does not prove that they specify BIP39 extraction. [Original Reloaded screenplay](https://overblack.org/script/the-matrix-reloaded-2003)

The original decrypted speech has no spaces. The natural transcription preserves all its letters and uses ordinary words such as `sincerest`, `otherwise` and `sixteen`. Under this reading there are 334 tokens and 22 prime-position BIP39 matches. Those counts do not establish that BIP39 was intended.

## 11. I hide another message in a custom checkerboard

Alongside the Architect text, I place a long string of digits. I give a clue involving a king, an oracle-queen, and unusual letter groups. This keeps the chess and Matrix imagery active while supplying material for a cipher alphabet.

The strange groups provide ordered letters. Removing duplicates and completing a straddling checkerboard produces a usable substitution table; row digits `1` and `4` distinguish its longer codes.

One table consistent with the ciphertext is:

```text
FUBCDORA/LETHINGKYMVPSZJQWX.
```

It yields the message about private keys belonging to “half and better half.” The words about people needing funds can also be ordinary language about a couple. The sentence alone does not establish a particular elliptic-curve operation or identify the halving wallet.

Seven table symbols are never used by this ciphertext. Their placement is consequently underdetermined by this message: multiple completed alphabets decode it identically.

I place the small final encrypted blob beside these messages. At this point, the verified reproduction reaches a real locked boundary. Its original password and plaintext have not been recovered.

## 12. I give the original image a second use

For the secondary path, I return to the first image. Its visible caption and full Bitcoin address become the next input.

I concatenate the normalized challenge caption with the address, preserving the address's case:

```text
GSMGIO5BTCPUZZLECHALLENGE + exact_prize_address
```

For the original address, SHA-256 gives:

```text
89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32
```

I use that digest as the hidden URL path.

This gives the printed address two concrete roles: identifying the prize and participating in the route to another page. The first image remains useful after its spiral message has been solved.

## 13. I deliver the second instruction through sound

The Decentraland clue points to a parcel at `-41,-17`, where an audio clue can be obtained. Processing its stereo channels and viewing a spectrogram reveals hexadecimal character codes that spell `HASHTHETEXT`.

For a recreation, I could put a shared masking sound into both channels and place the useful signal differently between them. Subtracting one channel from the other can remove their common component. That is a plausible construction method; it is not a byte-exact reconstruction of the original recording.

This extends an idea already used in the picture: information becomes readable when viewed through the appropriate representation. Pixels become bits; sound becomes a spectrum; hexadecimal values become characters.

The decoded instruction is short and actionable. It tells the solver to reconsider the text already visible in the first image. The [local secondary-path notes](/Users/kacperpikacz/Developer/Websites/gsmg/src/secondary-path/README.md) preserve the documented route and audio reference. The original audio has not been independently rebuilt byte-for-byte in this workspace.

## 14. I construct SalPhaseIon as a mixture of representations

At the hidden URL, I provide a long sequence of spaced characters. It contains several differently encoded pieces, so recognizing one representation does not automatically solve every block.

I encode two instructions through binary, using `a = 0` and `b = 1`:

```text
matrixsumlist
enter
```

For two other instructions, I convert their ASCII bytes to a big-endian integer, write that integer in decimal, then replace digits with letters: `a` through `i` represent 1 through 9, and `o` represents zero. Reversing that construction gives:

```text
lastwordsbeforearchichoice
thispassword
```

I include `shabef` markers, which suggest SHA-256 through the letter-number mapping, and a sentence referring back to the first hint and a last command.

There is an encrypted blob inside this character sequence. Its Base64 must be reconstructed carefully: one `z` belongs to the ciphertext, even though other occurrences separate sections. The binary `enter` instruction is inserted at the line-break position.

A second, larger blob appears under Cosmic Duality. The two unresolved letter blocks and these ciphertexts remain genuine limits of the known reconstruction. Reassembling their surrounding text exactly does not reveal their plaintexts.

## 15. Later, I make the connections more explicit

In February 2023, I publish a binary hint. Reversing its bit stream reveals a continuous message containing these terms:

```text
yellowblueprimes
matrixsumlist
lastwordsbeforearchichoice
yinyang
```

Two labels already occur in SalPhaseIon. Another explicitly connects primes with the image's yellow and blue information. The Architect label connects back to the primary path.

This is how I would make two paths feel related: an object encountered on one route becomes necessary or informative on the other. But the exact dependency remains unresolved. The labels might name successive operations or answers that need combining; the available evidence does not yet choose between those interpretations.

An earlier message also mentions primes and characters being “zeroed out.” That wording does not yet specify whether zeroing means replacement, masking, or removal. Nor does it identify a word-count convention. The chosen interpretation has to explain the actual material and produce something verifiable. [Local 2021 hint](/Users/kacperpikacz/Developer/Websites/gsmg/research/author-telegram/sowut_messages.json:5142)

The author also later describes reaching “ying yang” as a checkpoint after which completion should be quick. I therefore keep open the possibility that this is something the solver must recognize after another successful step.

[Local binary hint and date](/Users/kacperpikacz/Developer/Websites/gsmg/research/author-telegram/sowut_messages.json:4584), [later checkpoint message](/Users/kacperpikacz/Developer/Websites/gsmg/research/author-telegram/sowut_messages.json:4042)

## 16. Hypothetical reveal: where I could have hidden the halving key

**This section is an invented completion model, not a recovered fact.**

Suppose I planned a second wallet from the beginning. I generate its key, `K_half`, and arrange for that address to receive the coins removed from the visible prize at halvings. Keeping the original key available to a solver would not automatically give access to this second address.

Moving half the funds does not itself impose a mathematical relationship between the two private keys. A rule such as negation modulo the curve order would be an additional design choice requiring evidence.

For a compact endgame, I could concatenate the two raw private scalars:

```text
payload = K_main[32 bytes] || K_half[32 bytes]
```

I encrypt that 64-byte payload behind the missing final answer. Under ordinary AES-CBC padding it becomes 80 ciphertext bytes. Adding the eight-byte OpenSSL marker and eight-byte salt makes **96 bytes**, exactly the size of the small Phase 3.2 envelope.

In this hypothetical design, the secondary path supplies the missing unlock information. The phrase about two halves becomes meaningful when the final plaintext separates into two keys whose derived addresses match the published wallets.

However, one private key written as 64 hexadecimal characters has exactly the same plaintext length. Another possible design stores the main key in that small blob and the halving key elsewhere, perhaps behind Cosmic Duality. Size alone cannot decide between them.

No original password, two-key payload, or right to claim the halving balance has been established. The actual design must eventually be confirmed by a meaningful decryption and exact address matches.

## 17. The connections I would want the solver to notice

| Reference or object | Its practical role | The wider connection |
|---|---|---|
| Vanity address | Public target for checking a recovered key | The prize is verifiable |
| Rabbit and Wonderland | Invitation to inspect another layer | Matrix, Alice and later chess imagery |
| 14×14 grid | Binary data with a reading order | A literal matrix inside a Matrix-themed puzzle |
| Seed and flower imagery | Identifies a song and password | One phase grows into the next |
| Merovingian and Keymaker | Points to `causality` and access | Choice, power and cryptographic keys |
| Mr. Robot / SafeNet Luna HSM | Supplies exact password fragments | Real systems that store and control keys |
| Presidential and banking references | Leads to an identifier and genesis material | Monetary authority and Bitcoin's origin story |
| Chess | Produces an exact resulting FEN | Intent changes which move is “correct” |
| Fresco and uncertainty | Supplies three further answers | Alternatives to certainty and predetermined outcomes |
| Architect and source code | Frames the solver as part of a system | Revisiting earlier material with new knowledge |
| Audio and spectrogram | Reveals a short instruction | Information hidden by its presentation |
| Half, better half and yin-yang | Endgame themes with unresolved mechanics | Complementary roles or representations, still to be demonstrated |

## 18. How I would assemble and check the finished construction

I draft the content in the order the solver will experience it. Then I package it from the end backward: encrypt each completed stage and place its ciphertext in the preceding one.

I keep a private answer sheet containing every literal password fragment, case rule, space, byte encoding and salt. I test the entire route with those exact values. The real author's admitted `giveit`/`givetit` mistake is a useful reminder that a mistyped construction can look like an impossibly difficult clue. [Local correction record](/Users/kacperpikacz/Developer/Websites/gsmg/research/author-telegram/sowut_messages.json:6843)

For this reconstruction, three solved encrypted layers have been re-encrypted byte-for-byte using their original salts. The Beaufort/EBCDIC and checkerboard transformations also round-trip, and the known SalPhaseIon wrapper can be rebuilt while preserving its unresolved blocks.

That is the boundary between the story we can reproduce and the ending we can only propose. The first-person motives explain a coherent way to build the puzzle; they do not substitute for the missing decryption.
