"""Verify the repeated-word hypothesis from the public puzzle, using the existing local sources.
Requires the same dependencies as architect-running-sums.py. No network or wallet files.
"""
from pathlib import Path
from collections import Counter
from hashlib import pbkdf2_hmac, sha256
import hmac
import json
import random
import runpy
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

BASE=Path(__file__).with_name('architect-running-sums.py')
ctx=runpy.run_path(str(BASE))
W=ctx['W'][:ctx['END'][-1]]
OFFSETS=ctx['OFFSETS']
BOOK=list(ctx['BOOK'])
prior=ctx['prior']
grid=ctx['grid']


def packed(nums):
    return prior['pack'](''.join(f'{n:011b}' for n in nums))


def valid(raw):
    assert len(raw)==33
    return sha256(raw[:32]).digest()[0]==raw[-1]


def public(secret):
    return ec.derive_private_key(int.from_bytes(secret,'big'),ec.SECP256K1()).public_key()


def derivations(phrase, passphrase=b''):
    # The puzzle words and optional hexadecimal passphrase are already ASCII.
    assert phrase.isascii() and passphrase.isascii()
    seed=pbkdf2_hmac('sha512',phrase,b'mnemonic'+passphrase,2048)
    root=hmac.digest(b'Bitcoin seed',seed,'sha512')
    paths={'m':root[:32]}
    for prefix in ("44'/0'/0'/0","44'/0'/0'/1","0'/0","0'/1","0",""):
        parent,chain=root[:32],root[32:]
        for part in prefix.split('/') if prefix else []:
            parent,chain=child(parent,chain,int(part.rstrip("'"))+((1<<31) if part.endswith("'") else 0))
        for j in range(20):
            private,_=child(parent,chain,j)
            paths['m/'+(prefix+'/' if prefix else '')+str(j)]=private
    return paths


def child(parent,chain,index):
    data=(b'\0'+parent if index>=1<<31 else public(parent).public_bytes(Encoding.X962,PublicFormat.CompressedPoint))
    material=hmac.digest(chain,data+index.to_bytes(4,'big'),'sha512')
    increment=int.from_bytes(material[:32],'big')
    key=(increment+int.from_bytes(parent,'big'))%ec.SECP256K1().group_order
    assert increment<ec.SECP256K1().group_order and key
    return key.to_bytes(32,'big'),material[32:]


def main():
    ctx['src']['get_source']()
    targets,controls=prior['envelopes']()
    sample=derivations(b'abandon '*11+b'about')
    assert grid['p2pkh'](public(sample["m/44'/0'/0'/0/0"]),PublicFormat.CompressedPoint)=='1LqBGSKuX5yYUonjxT5qGfpUsXKYYWeabA'
    entries=[]
    for t,count in Counter(W).items():
        if count not in (2,3):
            continue
        indexes=[i for i,x in enumerate(W) if x==t]
        letters=[OFFSETS[i] for i in indexes]
        entries.append(dict(word=t,occurrences=count,positions=[i+1 for i in indexes],starts=letters,
                            distance=letters[-1]-letters[0]))
    assert [len(entries),sum(e['occurrences']==2 for e in entries)]==[24,15]
    nums=[e['distance'] for e in entries]
    raw=packed(nums)
    assert valid(raw)
    phrase=' '.join(BOOK[i] for i in nums).encode()
    answers={'entropy':raw[:32],'packed':raw,'spaced':phrase,'unspaced':phrase.replace(b' ',b''),
             'numbers':''.join(map(str,nums)).encode()}
    colors=''.join('BY'[e['occurrences']-2] for e in entries)
    rng=random.Random(1624)
    shuffled=nums.copy()
    trials=10000
    hits=0
    for _ in range(trials):
        rng.shuffle(shuffled)
        hits+=valid(packed(shuffled))
    obj=dict(date='2026-12-12',source_letters_sha256=sha256(ctx['TEXT'].encode()).hexdigest(),
             rule='In the 331 assigned words take all distinct words occurring exactly twice or three times, in order of first appearance. Index the English BIP39 vocabulary by the unspaced distance between the first and last starts, starting at zero. No manual replacement or additional word.',
             entries=entries,counts={'twice':15,'three_times':9},poster=prior['PAINT'],occurrence_colors=colors,
             same_positions=grid['score'](colors,prior['PAINT']),
             checksum=dict(valid=valid(raw),expected=sha256(raw[:32]).digest()[0],actual=raw[-1],
                           shuffled_passes=hits,trials=trials,random_seed=1624),
             controls=dict(prior_plaintexts=controls,known_BIP44_example='passed',scalar_one='passed'),
             direct_and_AES=prior['verify_group'](answers,targets),
             raw_AES256=ctx['direct_aes'](answers,targets),
             raw_AES_method='Test the 32-byte entropy as an AES-256 key. The final CBC block tests padding independently of the IV. Only after a pass try both halves and zero for the IV.',
             direct_method='Five literal readings tested with the known puzzle password convention. Directly verify their SHA256 digests and raw entropy in both P2PKH forms against both addresses.',
             paths="Empty passphrase only. Master and first twenty children of m/44'/0'/0'/0, m/44'/0'/0'/1, m/0'/0, m/0'/1, m/0 and m.",
             derived=grid['verify'](derivations(phrase)),
             limitations='A valid eight-bit checksum occurs by chance in roughly one in 256 uniform 264-bit sequences. This rule was selected during exploration. The order of repeat counts disagrees with ten original markers.')
    Path(__file__).with_suffix('.json').write_text(json.dumps(obj,indent=2)+'\n')
    print(obj['checksum'],obj['direct_and_AES'],obj['derived'])


if __name__=='__main__':
    main()
