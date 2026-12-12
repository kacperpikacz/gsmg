"""Reproduce the two literal GSMG readings, using the local project sources only.
Python 3.12 with cryptography, NumPy and Pillow. No dictionary or target arguments.
The unspaced scan covers all possible Architect cut points without guessing a word split.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
from multiprocessing import get_context
import json
import re
import runpy

HERE=Path(__file__).resolve().parent
BASE=HERE/'architect-select-from.py'
source=runpy.run_path(str(BASE))
prior=source['prior']
grid=prior['grid']
WORDS=tuple(t.encode() for t in source['words'])
TEXT=b''.join(WORDS)
TARGETS,CONTROL=prior['envelopes']()
ADDR=grid['TARGETS']
HASH=sha256(TEXT).hexdigest()
assert HASH=='90829b510c3697569da47d2817f545f1e2a1cddd78e45f821dafcdab3dc0c281'
assert len(WORDS)==334 and len(TEXT)==1539
NWORK=4


def phrases(family, start):
    if family=='unspaced':
        for stop in range(start+1,len(TEXT)+1):
            yield stop,TEXT[start:stop]
    else:
        for stop in range(start+1,len(WORDS)+1):
            yield stop,b' '.join(WORDS[start:stop])


def summary():
    return dict(padding=Counter(),best_ratio=0.,max_printable_run=0,reviews=[])


def inspect_clear(out,answer,tag,stats):
    stats['padding'][16-len(out)%16]+=1
    score=sum(c in (9,10,13) or 32<=c<127 for c in out)/len(out)
    longest=max(map(len,re.findall(rb'[ -~]+',out)),default=0)
    stats['best_ratio']=max(stats['best_ratio'],score)
    stats['max_printable_run']=max(stats['max_printable_run'],longest)
    if (score>=.8 or longest>=32 or out.startswith((b'Salted__',b'U2FsdGVkX1',b'PK\x03\x04',b'\x1f\x8b'))
            or re.search(rb'[0-9a-fA-F]{64}|[5KL][a-km-zA-HJ-NP-Z1-9]{50,51}',out)):
        stats['reviews'].append(dict(span=tag,input_hash=sha256(answer).hexdigest(),output_hash=sha256(out).hexdigest(),
                                     length=len(out),printable=score,run=longest))


def work(job):
    family,partition=job
    size=len(TEXT) if family=='unspaced' else len(WORDS)
    records={name:summary() for name in TARGETS}
    candidates={}
    ledger=sha256()
    tested=0
    direct=0
    for start in range(partition,size,32):
        for stop,value in phrases(family,start):
            tested+=1
            tag=f'{start+1}-{stop}'
            h=sha256(value).digest()
            ledger.update(h)
            candidates[tag+' hash']=h
            if len(value)==32:
                candidates[tag+' literal']=value
                direct+=1
            for name,blob in TARGETS.items():
                out=prior['decode'](blob,value)
                if out is not None:
                    inspect_clear(out,value,tag,records[name])
    check=grid['verify'](candidates)
    return dict(family=family,partition=partition,spans=tested,direct32=direct,
                ordered_sha256=ledger.hexdigest(),aes=records,**check)


def merge(family,items):
    size=len(TEXT) if family=='unspaced' else len(WORDS)
    assert len(items)==32 and sum(t['spans'] for t in items)==size*(size+1)//2
    count=sum(t['spans'] for t in items)
    tests={t:dict(attempts=count,**summary()) for t in TARGETS}
    addresses={a:dict(compressed=0,uncompressed=0,matches=[]) for a in ADDR}
    for t in items:
        for name,v in t['aes'].items():
            dst=tests[name]
            dst['padding'].update(v['padding'])
            for k in ('best_ratio','max_printable_run'):
                dst[k]=max(dst[k],v[k])
            dst['reviews'].extend(v['reviews'])
        for a,v in t['address_results'].items():
            for kind in ('compressed','uncompressed'):
                addresses[a][kind]+=v[kind]
            addresses[a]['matches'].extend(v['matches'])
    for result in addresses.values():
        result['comparisons']=result['compressed']+result['uncompressed']
        result['status']='match' if result['matches'] else 'no-match'
    return dict(spans=count,literal_32_spans=sum(t['direct32'] for t in items),
                aes=tests,address_results=addresses,
                partition_hashes=[s['ordered_sha256'] for s in sorted(items,key=lambda q:q['partition'])])


def main():
    source['get_source']()  # require exact agreement with every original decrypted letter
    # Positive test for the full reading and detector using the original GSMG Phase 2.
    html=source['PHASE2'].read_text()
    earlier=prior['envelope'](''.join(re.search(r'<textarea[^>]*>(.*?)</textarea>',html,re.S)[1].split()))
    clear=prior['decode'](earlier,b'causality')
    evidence=summary()
    inspect_clear(clear,b'causality','control',evidence)
    assert evidence['reviews'] and sha256(clear).hexdigest()==CONTROL[0]
    assert set(ADDR)=={'1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe','17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa'}
    result=dict(date='2026-12-12',hypothesis='The answer appears literally somewhere in the Architect speech. Test every nonempty consecutive run of letters in its original lowercase order, plus every consecutive whole-word span using single spaces in the project transcription. No choice or color rule is required.',
                method='One application of the solved password rule, lowercase SHA-256 hex as the password and AES-256-CBC with SHA-256 EVP. Every answer is also tested by its SHA-256 scalar. Exactly 32-byte answers are tested literally. Both public-key forms compared against each published address. The AES counts include duplicate spans. Key values are deduplicated within each of 32 batches per family. No seed derivation.',
                limits='No changes of case, punctuation, spacing other than the two declared conventions, reordering, extra clues or alternate ciphers. A binary plaintext without a recognizable signature may evade the readability tests.',
                inputs={str(p.relative_to(source['ROOT'])):sha256(p.read_bytes()).hexdigest() for p in (source['SPEECH'],source['PHASE2'],source['HTML'],source['KEYS'],BASE,source['BASE'],prior['BASE'])},
                decrypted_letters_sha256=HASH,controls=dict(solved_phases_sha256=CONTROL,
                        address_control='Repeated known scalar-one P2PKH checks in both encodings in every batch.',
                        positive_review_control=evidence),
                target_digests={k:sha256(v).hexdigest() for k,v in TARGETS.items()},
                reading_check='Review if at least 80% printable including CR, LF and tab, any 32-byte printable run, common packet or compressed file signature, 64-digit hex or WIF-like value. Span endpoints are inclusive and numbered from 1.',
                audit='Batch i includes starts congruent to i modulo 32 counted from zero, starts and then ends ascending. Each batch digest hashes the sequence of binary SHA-256 answer digests.',
                hypotheses={})
    with get_context('spawn').Pool(NWORK) as pool:
        for family in ['spaced','unspaced']:
            items=[]
            for item in pool.imap_unordered(work,[(family,i) for i in range(32)]):
                items.append(item)
                print(family,len(items),sum(t['spans'] for t in items),flush=True)
            result['hypotheses'][family]=merge(family,items)
    Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:t['address_results'] for k,t in result['hypotheses'].items()})


if __name__=='__main__':
    main()
