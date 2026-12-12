"""Audit the fixed poster and DBBI readings and verify the literal scan independently.
Requires the two local Architect span/length JSON results and the same Python packages.
"""
from pathlib import Path
from hashlib import sha256
from itertools import chain
import gzip
import json
import runpy
import zlib

HERE=Path(__file__).resolve().parent
BASE=HERE/'architect-select-from.py'
src=runpy.run_path(str(BASE))
prior=src['prior']
words=src['words']
text=src['text']
color_fields={'poster':src['grid']['poster']()[1][7:192:8],**{str(k):v for k,v in src['rule']['parses'].items()}}
assert color_fields['poster']==src['paint']


def fixed(targets):
    groups={}
    for name,colors in color_fields.items():
        # No shift, rotation, or arbitrary relabeling of a color sequence.
        layouts={'consecutive':list(range(len(colors)))}
        if name!='poster':
            layouts['prime']=[i for i in range(int(name)) if src['prime'](i+1)]
        for layout,positions in layouts.items():
            width=len(colors) if layout=='consecutive' else int(name)
            assert len(positions)==len(colors)
            materials={}
            for start in range(len(words)-width+1):
                for direction in (1,-1):
                    span=words[start:start+width][::direction]
                    for color in 'YB':
                        selected=[span[j] for j,t in zip(positions,colors) if t==color]
                        for sep in ('',' '):
                            value=sep.join(selected).encode()
                            materials[f'{start+1} {direction} {color} {sep!r}']=value
            groups[name+' '+layout]=dict(windows=len(words)-width+1,**prior['verify_group'](materials,targets))
    # No extra codebook. Exhaust the substrings of the four observed 16/7 streams
    # in the outward reading, including short prefixes such as YOU PRIME THE CODE.
    columns=[src['window'][:24][::-1][1:],src['window'][25:]]
    pieces={}
    for side,column in enumerate(columns):
        for color in 'YB':
            tokens=[x for x,t in zip(column,src['mask']) if t==color]
            for first in range(len(tokens)):
                for end in range(first+1,len(tokens)+1):
                    for sep in ('',' '):
                        pieces[f'{side} {color} {first}-{end} {sep!r}']=sep.join(tokens[first:end]).encode()
    assert b'youprimethecode' in pieces.values()
    groups['outward substrings']=prior['verify_group'](pieces,targets)
    return groups


def recheck_spans(results,targets):
    # Re-count the intervals and reconstruct each ledger without the AES worker.
    checked={}
    for family,record in results['hypotheses'].items():
        unspaced=family=='unspaced'
        seq=text if unspaced else words
        count=0
        direct=0
        ledgers=[sha256() for _ in range(32)]
        for i in range(len(seq)):
            h=sha256()
            length=0
            for j in range(i,len(seq)):
                s=('' if unspaced or i==j else ' ')+seq[j]
                h.update(s.encode())
                length+=len(s)
                count+=1
                direct+=length==32
                ledgers[i%32].update(h.digest())
        assert count==record['spans'] and direct==record['literal_32_spans']
        assert [l.hexdigest() for l in ledgers]==record['partition_hashes']
        checked[family]=dict(intervals=count,literal32=direct,verified_batches=len(ledgers))
    signatures=[]
    for family,h in results['hypotheses'].items():
        for name,check in h['aes'].items():
            for case in check['reviews']:
                lo,hi=map(int,case['span'].split('-'))
                answer=(text[lo-1:hi] if family=='unspaced' else ' '.join(words[lo-1:hi])).encode()
                out=prior['decode'](targets[name],answer)
                assert sha256(out).hexdigest()==case['output_hash']
                info=dict(family=family,span=case['span'],message=name,head=out[:3].hex())
                if out.startswith(b'\x1f\x8b'):
                    try:
                        gzip.decompress(out)
                        info['gzip_valid']=True
                    except (gzip.BadGzipFile,EOFError,zlib.error) as error:
                        info.update(gzip_valid=False,error=str(error))
                signatures.append(info)
    return dict(order_ledger=checked,signature_review=signatures,
                address_status='Rechecked enumeration and replayed the flagged decryption only. The per-address results come from the original scan.')


def main():
    src['get_source']()
    targets,controls=prior['envelopes']()
    files=[HERE/'architect-literal-spans.json',HERE/'architect-length-rule.json']
    spans,lengths=[json.loads(p.read_text()) for p in files]
    evidence=recheck_spans(spans,targets)
    groups=fixed(targets)
    records=list(chain(spans['hypotheses'].values(),lengths['checks'].values(),groups.values()))
    totals={}
    for addr in src['grid']['TARGETS']:
        values=[r['address_results'][addr] for r in records]
        totals[addr]=dict(comparisons=sum(v['compressed']+v['uncompressed'] for v in values),
                          matches=sum(len(v['matches']) for v in values))
    attempts={k:sum((r.get('AES') or r['aes'])[k]['attempts'] for r in records) for k in targets}
    info=dict(date='2026-12-12',sources={str(p.relative_to(src['ROOT'])):sha256(p.read_bytes()).hexdigest()
                  for p in [src['SPEECH'],src['PHASE2'],src['HTML'],src['KEYS'],src['grid']['PNG'],BASE,src['BASE'],prior['BASE'],*files]},
              scope='Compare fixed color sequences with successive word windows. Keep the 24 original poster colors and both 23-color DBBI readings. For DBBI also use the actual one-based prime positions within windows of 83 and 84 words. Read either from the beginning or from the end without reordering individual words. Test compact and single-spaced monochrome sequences. Also check every contiguous phrase of each of the four outward DBBI84 sequences around SELECT FROM.',
              verification='SHA-256 hexadecimal as the password and SHA-256 EVP for the three original envelopes. For each distinct material per group, compare its SHA-256 scalar and any raw 32-byte value to both prize addresses in both P2PKH forms. The group totals can overlap.',
              known_controls=controls,colors=color_fields,literal_scan_recheck=evidence,groups=groups,
              aggregate_including_spans_and_lengths=dict(attempts_by_envelope=attempts,address_results=totals))
    Path(__file__).with_suffix('.json').write_text(json.dumps(info,indent=2)+'\n')
    print(evidence,attempts,totals)
    for k,g in groups.items():
        print(k,g['distinct_answers'],[(a,len(v['valid_padding']),sum(t['readable'] for t in v['valid_padding'])) for a,v in g['AES'].items()])


if __name__=='__main__':
    main()
