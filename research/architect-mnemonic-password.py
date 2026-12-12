"""Reproduce the local GSMG repeated-word mnemonic password checks. No external inputs.
Python 3.12 with the same dependencies as architect-repeat-distances.py and OpenSSL.
Do not log the candidate phrase, passwords, entropy, seeds or derived keys.
"""
from base64 import b64encode
from collections import Counter
from hashlib import md5, pbkdf2_hmac, sha256
from pathlib import Path
import json
import os
import re
import runpy
import subprocess

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

HERE = Path(__file__).resolve().parent
BASE = HERE/'architect-repeat-distances.py'
repeat = runpy.run_path(str(BASE))
prior, grid = repeat['prior'], repeat['grid']
previous = json.loads(BASE.with_suffix('.json').read_text())
profiles = ('EVP-SHA256', 'EVP-MD5', 'PBKDF2-SHA256-10000')


def recover():
    repeat['ctx']['src']['get_source']()
    w = repeat['W']
    positions = {}
    offset = 0
    for word in w:
        positions.setdefault(word, []).append(offset)
        offset += len(word)
    indices = [p[-1]-p[0] for p in positions.values() if len(p) in (2,3)]
    assert len(indices) == 24 and indices == [r['distance'] for r in previous['entries']]
    assert repeat['valid'](repeat['packed'](indices))
    return ' '.join(repeat['BOOK'][i] for i in indices).encode('ascii')


def plaintext(blob, password, profile):
    assert blob[:8] == b'Salted__' and len(blob)%16 == 0
    salt = blob[8:16]
    if profile == profiles[2]:
        key_iv = pbkdf2_hmac('sha256', password, salt, 10000, 48)
    else:
        digest = {profiles[0]:sha256, profiles[1]:md5}[profile]
        key_iv = block = b''
        while len(key_iv) < 48:
            block = digest(block+password+salt).digest()
            key_iv += block
    decryptor = Cipher(algorithms.AES(key_iv[:32]), modes.CBC(key_iv[32:48])).decryptor()
    clear = decryptor.update(blob[16:])+decryptor.finalize()
    n = clear[-1]
    if 1 <= n <= 16 and clear[-n:] == bytes([n])*n:
        return clear[:-n]
    return None


def openssl(blob, password, profile, encrypt=False):
    # A private pipe keeps password text out of command-line arguments and files.
    assert password.isascii() and len(password)<256 and not set(password)&{0,10,13}
    rd,wr = os.pipe()
    try:
        os.write(wr,password+b'\n')
        args = ['openssl','enc','-aes-256-cbc','-e' if encrypt else '-d',
                '-md','md5' if profile==profiles[1] else 'sha256','-pass','fd:'+str(rd)]
        if profile == profiles[2]:
            args.extend(['-pbkdf2','-iter','10000'])
        process = subprocess.run(args, input=blob, capture_output=True, pass_fds=(rd,), timeout=15)
    finally:
        os.close(wr)
        os.close(rd)
    if process.returncode:
        if not encrypt and b'bad decrypt' in process.stderr.lower():
            return None
        raise RuntimeError('OpenSSL failed outside the padding check')
    return process.stdout


def evaluate(password, profile, blobs, crosscheck):
    rows = {}
    for name,blob in blobs.items():
        clear = plaintext(blob,password,profile)
        if crosscheck:
            assert openssl(blob,password,profile)==clear
        rec = {'ran':True,'openssl_cli_agrees':True if crosscheck else None,
               'valid_padding':clear is not None}
        if clear is not None:
            rec.update(length=len(clear), printable_bytes=sum(b in (9,10,13) or 32<=b<127 for b in clear),
                       padding_bytes=len(blob)-16-len(clear),
                       longest_printable_run=max(map(len,re.findall(rb'[ -~]+',clear)),default=0),
                       contains_hex64=bool(re.search(rb'[0-9a-fA-F]{64}',clear)),
                       recognized_header=clear.startswith((b'Salted__',b'U2FsdGVkX1',b'PK\x03\x04',b'\x1f\x8b')))
        rows[name]=rec
    return rows


def check_controls(control_hashes):
    first = re.search(r'<textarea[^>]*>(.*?)</textarea>',prior['PHASE2'].read_text(),re.S)[1]
    envelope = prior['envelope'](''.join(first.split()))
    password = sha256(b'causality').hexdigest().encode()
    original = openssl(envelope,password,profiles[0])
    assert sha256(original).hexdigest()==control_hashes[0]
    for profile in profiles:
        sample = openssl(original,password,profile,encrypt=True)
        assert plaintext(sample,password,profile)==original
    test = repeat['derivations'](b'abandon '*11 + b'about')
    addr = grid['p2pkh'](repeat['public'](test["m/44'/0'/0'/0/0"]),repeat['PublicFormat'].CompressedPoint)
    assert addr=='1LqBGSKuX5yYUonjxT5qGfpUsXKYYWeabA'
    # Known first BIP39 English test vector with a nonempty passphrase.
    import hmac
    seed = pbkdf2_hmac('sha512',b'abandon '*11+b'about',b'mnemonicTREZOR',2048)
    assert seed.hex().startswith('c55257c360c07c72029aebc1b53c05ed')
    assert repeat['derivations'](b'abandon '*11+b'about',b'TREZOR')['m']==hmac.digest(b'Bitcoin seed',seed,'sha512')[:32]


def check_spelling(spelling, blobs):
    h = sha256(spelling)
    raw = h.digest()
    lower = h.hexdigest().encode()
    forms = {'lower_hex':lower, 'upper_hex':lower.upper(), 'raw_bytes':raw,
             'base64':b64encode(raw), 'hash_of_hex':sha256(lower).hexdigest().encode(),
             'hash_of_bytes':sha256(raw).hexdigest().encode()}
    cases = {}
    for name,value in forms.items():
        cases[name]={p:evaluate(value,p,blobs,crosscheck=(name!='raw_bytes')) for p in profiles}
    # A direct AES key can be rejected independent of IV from the last block.
    direct = repeat['ctx']['direct_aes']({'raw digest':raw},blobs)
    scalars = {'SHA256 of text':raw, 'SHA256 of lower hex':sha256(lower).digest(),
               'SHA256 of raw bytes':sha256(raw).digest()}
    return dict(password_readings=cases,raw_digest_as_AES256_key=direct,
                direct_address_check=grid['verify'](scalars))


def summarize(cases,derived):
    totals = dict(attempts=0, cli_rechecks=0, valid_padding=0, probable_text_or_header=0,
                  direct_AES_keys=0, direct_padding=0,
                  addresses={a:dict(comparisons=0,matches=0) for a in grid['TARGETS']})
    for case in cases.values():
        for formats in case['password_readings'].values():
            for readings in formats.values():
                for v in readings.values():
                    totals['attempts']+=1
                    totals['cli_rechecks']+=int(bool(v['openssl_cli_agrees']))
                    if v['valid_padding']:
                        totals['valid_padding']+=1
                        totals['probable_text_or_header']+=int(v['printable_bytes']>=.8*v['length']
                            or v['contains_hex64'] or v['recognized_header'])
        for q in case['raw_digest_as_AES256_key'].values():
            totals['direct_AES_keys']+=q['keys']
            totals['direct_padding']+=q['valid_padding']
    for group in [case['direct_address_check'] for case in cases.values()]+list(derived.values()):
        for addr,stats in group['address_results'].items():
            totals['addresses'][addr]['comparisons']+=stats['compressed']+stats['uncompressed']
            totals['addresses'][addr]['matches']+=len(stats['matches'])
    return totals


def main():
    phrase = recover()
    blobs,controls = prior['envelopes']()
    check_controls(controls)
    cases,derived = {},{}
    for label,spelling in [('spaced',phrase),('joined',phrase.replace(b' ',b''))]:
        for suffix,ending in [('',''),('_LF','\n'),('_CRLF','\r\n')]:
            cases[label+suffix]=check_spelling(spelling+ending.encode(),blobs)
        # Keep the canonical BIP39 input fixed. Only the optional passphrase changes.
        paths=repeat['derivations'](phrase,sha256(spelling).hexdigest().encode())
        derived[label]=grid['verify'](paths)
    result=dict(date='2026-12-12',scope='Test the checksum-valid GSMG repeated-word candidate in its original order, with lowercase English words. No data submitted to a wallet or network.',
                source_letters_sha256=previous['source_letters_sha256'],checksum_verified=True,
                source_hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in [BASE,BASE.with_suffix('.json'),repeat['BASE'],repeat['ctx']['src']['LIST'],prior['PHASE2'],prior['HTML']]},
                targets={k:sha256(v).hexdigest() for k,v in blobs.items()},
                primary='Spaced or joined, no line ending. Lowercase hex SHA-256 as the password, salted EVP-SHA256 with AES-256-CBC. Already included in the earlier five readings. This run records per-message outcomes and cross-checks them with the OpenSSL CLI.',
                alternatives='Also add LF or CRLF before hashing. Test the same hash as uppercase hex, binary and Base64, or apply SHA-256 again to its lowercase hex or raw bytes and use lowercase hex. Each form uses all three listed profiles. All text password formats are cross-checked with the OpenSSL CLI. Direct AES-256 keys use the 32-byte digest. Test padding using the final CBC block independently of IV.',
                address_method='For each spelling check the binary SHA-256 digest and the two second digests as scalars in both P2PKH forms. The equivalent encodings refer to the same digest. The separate derived checks use the spaced 24-word candidate with the lowercase hash of the spaced or joined spelling as its optional BIP39 passphrase.',
                paths=previous['paths'].replace('Empty passphrase only. ',''),profiles=profiles,
                controls=dict(three_reopened=controls,openssl_cli_phase2=True,openssl_roundtrips=list(profiles),known_BIP44_example=True,nonempty_passphrase_vector=True),
                cases=cases,derived=derived,totals=summarize(cases,derived))
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result['totals'])
    for k,v in cases.items():
        print(k, 'standard', {n:q['valid_padding'] for n,q in v['password_readings']['lower_hex'][profiles[0]].items()})
        for f,group in v['password_readings'].items():
            for p,values in group.items():
                for n,q in values.items():
                    if q['valid_padding']:
                        print('padding',k,f,p,n,q)


if __name__=='__main__':
    main()
