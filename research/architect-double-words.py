"""Reproduce the two 64-letter readings from the local GSMG speech.
Uses Python 3.12 and the packages used by architect-repeat-distances.py.
No external inputs, no network, no private keys or seed values in the report.
"""
from base64 import b64decode
from collections import Counter
from hashlib import sha256
from itertools import product,combinations
from pathlib import Path
import json
import runpy

HERE=Path(__file__).resolve().parent
BASE=HERE/'architect-repeat-distances.py'
rep=runpy.run_path(str(BASE))
ctx=rep['ctx']
src=ctx['src']
prior,grid=rep['prior'],rep['grid']
W=rep['W']
BOOK=rep['BOOK']
MASK=prior['RULE']['parses'][84]


def track(words):
    pos={}
    offset=0
    for i,w in enumerate(words,1):
        pos.setdefault(w,[]).append((i,offset))
        offset+=len(w)
    return [dict(word=w,count=len(sites),first=sites[0][0],last=sites[-1][0],
                 gap=sites[-1][1]-sites[0][1]) for w,sites in pos.items() if len(sites) in [2,3]]


def by_order(entries, order, count=None):
    return [x['word'] for x in sorted(entries,key=lambda r:r[order]) if count is None or x['count']==count]


def boundary(seq):
    raw=''.join(seq)
    cut=len(raw)//2
    acc=0
    for i,t in enumerate(seq):
        acc+=len(t)
        if acc==cut:
            return dict(left=seq[:i+1],right=seq[i+1:],letters=[cut,len(raw)-cut])
    return None


def controls(entries):
    # Revert every subset of the recorded eleven historical word splits. Keep
    # the complete speech up to the sign-off rather than truncating other versions
    # arbitrarily at 331, and separately count exactly 331-word versions.
    edits=json.loads(src['HISTORY'].read_text())['changes']
    flags=Counter()
    vectors=set()
    passing=set()
    target=by_order(entries,'last',2)[-6:]
    for bits in product([0,1],repeat=len(edits)):
        s=W[:]
        for use,c in zip(bits,edits):
            if use:
                n=len(c['current'])
                at,=[j for j in range(len(s)) if s[j:j+n]==c['current']]
                s[at:at+n]=c['committed']
        assert ''.join(s)==''.join(W)
        items=track(s)
        paired=by_order(items,'last',2)
        last=by_order(items,'last')
        flags.update(dict(variants=1,exact_331=len(s)==331,
                          right32_unchanged=''.join(paired)[32:]==''.join(target),
                          last_seven_unchanged=last[-7:]==by_order(entries,'last')[-7:]))
        if len(items)!=24:
            continue
        vector=tuple(r['gap'] for r in items)
        vectors.add(vector)
        match=rep['valid'](rep['packed'](vector))
        if match:
            passing.add(vector)
        flags.update(dict(exact_24=1,split_15_9=len(paired)==15,
                          checksum_valid=match,checksum_valid_and_331=match and len(s)==331))
    return dict(word_breaks=dict(**flags,distinct_vectors_24=len(vectors),distinct_passing=len(passing)),
                caveat='Every variant has exactly the same underlying letters. The counts measure spacing dependence, not chance of a deliberate construction.')


def answers(entries):
    outlines={}
    full={}
    segments={}
    halves={}
    for order in ['first','last']:
        pair=by_order(entries,order,2)
        all24=by_order(entries,order)
        halves[order]=boundary(pair)
        assert halves[order]['letters']==[32,32]
        for name,seq in [('twice',pair),('thrice',by_order(entries,order,3)),('all',all24)]:
            for sep in ('',' '):
                full[order+name+repr(sep)]=sep.join(seq).encode()
            # Allow the 32-character requirement to choose all possible full-word cuts.
            for i,j in combinations(range(len(seq)+1),2):
                block=''.join(seq[i:j])
                if len(block)==32:
                    label=f'{order} {name} {i+1}-{j}'
                    segments[label]=block.encode()
                    outlines[label]=seq[i:j]
    return full,segments,halves,outlines


def selected(entries):
    out={}
    for name in ['first','last']:
        seq=by_order(entries,name)
        a=[t for t in seq if t!='from']
        assert len(a)==23
        # Keeping FROM does not change the last seven tokens.
        assert seq[-7:]==a[-7:]
        for label,items in [('without from',a),('sixteen',a[:16]),('seven',a[16:]),
                            ('after from',seq[seq.index('from')+1:])]:
            ctx['add_words'](out,name+label,items)
        for mask,items in [(prior['PAINT'],seq),(MASK,a)]:
            for color in 'BY':
                chosen=[w for w,m in zip(items,mask) if m==color]
                ctx['add_words'](out,name+color+str(len(items)),chosen)
            split=mask.count('B')
            parts={'B':iter(items[:split]),'Y':iter(items[split:])}
            ctx['add_words'](out,name+' weave '+str(len(items)),[next(parts[x]) for x in mask])
    return out


def combine(halves):
    out={}
    left,right=[[''.join(halves[k][side]).encode() for side in ('left','right')] for k in ('first','last')]
    for halfname,parts in [('first',left),('last',right)]:
        raw=b''.join(parts)
        out[halfname+' literal Base64']=b64decode(raw,validate=True)
    for (a,x),(b,y) in combinations(enumerate(left+right),2):
        tag=f'{a} and {b}'
        out[tag+' xor']=bytes(i^j for i,j in zip(x,y))
        out[tag+' joined']=x+y
        out[tag+' both reversed in order']=y+x
        out[tag+' interleaved']=bytes(v for pair in zip(x,y) for v in pair)
    return out


def with_result(entries,halves):
    # Literal suffix "with result": test only the repeat-derived result.
    raw=rep['packed']([r['gap'] for r in entries])
    assert rep['valid'](raw)
    phrase=' '.join(BOOK[r['gap']] for r in entries).encode()
    controls=rep['derivations'](b'abandon '*11+b'about')
    assert grid['p2pkh'](rep['public'](controls["m/44'/0'/0'/0/0"]),rep['PublicFormat'].CompressedPoint)=='1LqBGSKuX5yYUonjxT5qGfpUsXKYYWeabA'
    snippets={'first right':halves['first']['right'],'last right':halves['last']['right'],
              'last seven':by_order(entries,'last')[-7:]}
    materials={}
    derived={}
    for name,seq in snippets.items():
        compact=''.join(seq).encode()
        assert len(compact)==32
        materials[name+' entropy xor']=bytes(a^b for a,b in zip(raw[:32],compact))
        for spelling,pw in [('compact',compact),('spaced',' '.join(seq).encode())]:
            label=name+' '+spelling
            derived[label]=grid['verify'](rep['derivations'](phrase,pw))
            for variant,other in [('entropy',raw[:32]),('phrase',phrase)]:
                materials[label+variant+' before']=pw+other
                materials[label+variant+' after']=other+pw
    return materials,derived


def main():
    src['get_source']()
    targets,controls_sha=prior['envelopes']()
    data=track(W)
    assert (len(W),len(data),sum(r['count']==2 for r in data))==(331,24,15)
    assert [r['gap'] for r in data]==[r['distance'] for r in json.loads(BASE.with_suffix('.json').read_text())['entries']]
    assert track(ctx['W'])==data
    full,segments,halves,outlines=answers(data)
    other,derived=with_result(data,halves)
    last=by_order(data,'last')
    pair=by_order(data,'last',2)
    assert pair[pair.index('from')+1:]==halves['last']['right']
    repeat_rows=[dict(**r,rows=r['gap']//61) for r in data if r['gap']%61==0]
    # The alignment at width 61 was noticed after checking the FROM distance.
    # Record all equally large widths with at least three exact divisibilities.
    widths={k:[e['word'] for e in data if e['gap']%k==0] for k in range(61,max(t['gap'] for t in data)+1)}
    report=dict(date='2026-12-12',sources={p.name:sha256(p.read_bytes()).hexdigest() for p in
                    [BASE,BASE.with_suffix('.json'),rep['BASE'],src['SPEECH'],src['LIST'],src['HISTORY'],src['HTML'],src['PHASE2'],src['KEYS']]},
              formula='Apply the recorded DBBI endpoint 331 and count complete tokens. Keep each word occurring exactly twice once. Order the 15 retained words by first appearance or by last appearance. Remove spaces. Split the 64 letters in the middle. Including the three sign-off words has no effect.',
              halves=halves,first_and_last=sorted(data,key=lambda x:x['last']),
              last_order_24=last,third_occurrence_words=by_order(data,'last',3),
              remove_from=dict(after_elimination=[w for w in last if w!='from'],last7=last[-7:],
                   last7_letters=len(''.join(last[-7:])),unchanged_without_deletion=True),
              gap_check=dict(width=61,hits=repeat_rows,alternative_widths_at_least_61_with_three_matches={n:t for n,t in widths.items() if len(t)>=3},
                 reason='The FROM interval contains 61 rows of 16 letters or 16 rows of 61. This is a divisibility observation, not an instruction.'),
              controls=controls(data),words_with_32_letters=outlines,
              method='Try all first and last lists, their whole-word 32-letter runs, combinations of the four halves, literal deletion of FROM, and fixed color selection. Test both direct and SHA-256 scalars for 32-byte answers and the digest for other answers. Try each value on the three puzzle messages under the solved password convention, and direct 32-byte AES keys. The candidate mnemonic is kept in memory only. Use three 32-letter readings as spaced and unspaced optional passphrases under the same 121 local derivations as the previous repeat-distance audit.',
              paths=json.loads(BASE.with_suffix('.json').read_text())['paths'].split('only. ')[-1],
              positive_controls=dict(reopened_messages=controls_sha,known_BIP44_example=True,scalar_one_both_forms=True),
              counts_only={a:dict(status='not-run',comparisons=0,reason='Spacing and divisibility controls do not produce keys.') for a in grid['TARGETS']},
              groups={},derived=derived)
    for family,values in [('lists',full),('whole_word_32',segments),('pair_halves',combine(halves)),
                          ('remove_FROM',selected(data)),('combine_with_result',other)]:
        check=prior['verify_group'](values,targets)
        check['raw_AES']=ctx['direct_aes'](values,targets)
        report['groups'][family]=check
    tests=list(report['groups'].values())
    report['totals']=dict(counting='Counts include overlaps across families.',
        password_attempts=sum(a['attempts'] for t in tests for a in t['AES'].values()),
        readable=sum(v['readable'] for t in tests for a in t['AES'].values() for v in a['valid_padding']),
        direct_AES_keys_by_envelope=sum(a['keys'] for t in tests for a in t['raw_AES'].values()),
        direct_AES_reviews=sum(len(a['reviews']) for t in tests for a in t['raw_AES'].values()),
        address_results={a:dict(comparisons=sum(t['address_results'][a]['compressed']+t['address_results'][a]['uncompressed'] for t in tests+list(derived.values())),
                                  matches=sum(len(t['address_results'][a]['matches']) for t in tests+list(derived.values()))) for a in grid['TARGETS']})
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['halves'],report['controls'],report['totals'])


if __name__=='__main__':
    main()
