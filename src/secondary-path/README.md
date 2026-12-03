# Secondary Path

This path starts from the second creator hint: a Decentraland screenshot.

## Clue

On 2020-02-20, the creator shared a screenshot from Decentraland. The scene points to coordinates:

```text
-41,-17
```

At that location there is a large question mark. Interacting with the bottom of it plays a hiss/white-noise sound.

## Get The Audio

The parcel at `-41,-17` references this audio file:

```text
puzzlepiece.mp3
QmeRy5MjmEZ2W6J3DwhQfht5HKBKXBFpoGzSkzmjeGKiDK
```

[Saved puzzle audio](../../research/source-secondary-audio.mp3) · [Decentraland content API](https://peer.decentraland.org/content/contents/QmeRy5MjmEZ2W6J3DwhQfht5HKBKXBFpoGzSkzmjeGKiDK)

## Decode The Audio

The audio has left and right channels. Invert one channel, combine it with the other, then inspect the spectrogram.

The spectrogram reveals hex-like numbers:

```text
48 41 53 48 54 48 45 54 45 58 54
```

Decoding the bytes as ASCII gives:

```text
HASHTHETEXT
```

## Hash The Text

Hash all text from the original image, including the Bitcoin address:

```text
GSMGIO5BTCPUZZLECHALLENGE1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe
```

The SHA-256 digest is:

```text
89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32
```

## Result

The secondary path URL is:

```text
https://gsmg.io/89727c598b9cd1cf8873f27cb7057f050645ddb6a7a157a110239ac0152f6a32
```

This page is the SalPhaseIon / Cosmic Duality secondary door.
