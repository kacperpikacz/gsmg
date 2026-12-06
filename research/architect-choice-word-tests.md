# Architect choice-word tests

## The words immediately before the choice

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

## Separate 7/16 result

A
literal 7×11 intertwined-key XOR over the two Architect BIP39 groups decodes to
a sixteen-word sequence containing `final hint` and ending `fetch execute`.
The all-one-based control ends `primary path`. This is reproducible but still
does not open the primary AES blob. See `research/intertwined-7-xor-16.json`.
