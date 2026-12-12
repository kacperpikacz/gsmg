"""Reproduce the DBBI running sums and the two FROM readings.
Run with Python 3.12, numpy, Pillow and cryptography. No network access.
"""
from collections import Counter
from hashlib import sha256
from itertools import combinations, product, accumulate
from pathlib import Path
import json
import runpy

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

HERE = Path(__file__).resolve().parent
BASE = HERE / 'architect-select-from.py'
src = runpy.run_path(str(BASE))
prior, grid = src['prior'], src['grid']
ROOT = src['ROOT']
W, TEXT, BOOK = src['words'], src['text'], src['book']
PACKETS = prior['PACKETS']
DBBI = ''.join(p['key'] for p in PACKETS)
FAED = ''.join(p['text'] for p in PACKETS)
PRIME = grid['prime']
OFFSETS = [0, *accumulate(map(len,W))]
VALUE = [ord(c)-97 for c in DBBI]
END = list(accumulate(VALUE))


def total(s):
    return sum(ord(c)-96 for c in s)


def equal_triples(faed):
    # No transcript, vocabulary or poster values participate in this filter.
    hits = []
    for p in PACKETS:
        if not PRIME(p['pos']):
            continue
        j = p['start']-1
        word = faed[j:j+7]
        if word[:3]==word[4:]:
            hits.append((p['pos'],word))
    return hits


def groups():
    records = []
    for i,p in enumerate(PACKETS):
        end = END[i]
        start = end-VALUE[i]
        ws = W[start:end]
        r = dict(packet=i+1,key=p['key'],count=VALUE[i],prior_sum=start,cumulative=end,
                 words=ws,faed=p['text'],faed_start=p['start'])
        if PRIME(i+1):
            s = p['text']
            k = total(s[3])
            r.update(halves=[s[:3],s[3],s[4:]],triple_sums=[total(s[:3]),total(s[4:])],
                     equal_triples=s[:3]==s[4:],selector=k,selected=ws[k-1] if k<=len(ws) else None)
        records.append(r)
    assert sum((r['words'] for r in records),[])==W[:331]
    return records


def structural(records):
    repeated = equal_triples(FAED)
    assert repeated==[(13,'ifabifa'),(71,'beibbei')]
    rows = []
    for j in range(0,91,7):
        a,b = END[j]-VALUE[j], END[j+6]
        rows.append(dict(row=1+j//7,heading='matrixsumlist'[j//7],letters=DBBI[j:j+7],
                         total=b-a,through=b,last_word=W[b-1]))
    shown=[]
    for i,packet in repeated:
        r = records[i-1]
        k = r['selector']
        n = r['prior_sum']+k-1
        previous = records[i-2]
        shown.append(dict(record=i,packet=packet,raw_start=r['faed_start'],previous_words=previous['words'],
                          previous_letters=len(''.join(previous['words'])),first_letter_offset0=OFFSETS[r['prior_sum']],
                          word_position1=n+1,word=W[n],letter_offset0=OFFSETS[n],
                          neighboring_word=W[n-1],sums=r['triple_sums']))
    x,y=[r['letter_offset0'] for r in shown]
    assert [r['word'] for r in shown]==['from','from']
    assert [i for i in range(len(TEXT)) if TEXT.startswith('from',i)]==[x,y]
    assert list(BOOK)[y-x]=='key'
    assert all(r['previous_letters']==16 and r['sums']==[16,16] for r in shown)
    prime=[r for r in records if 'selector' in r]
    return dict(method='Read DBBI in source order using a=0 through i=8. Each value consumes that many whole words from the start of the Architect speech. Zero consumes none. In the established variable FAED layout, keep the prime packets whose left and right triples match. Treat the middle letter as a one-based selector inside its own word group, a=1 through i=9.',
                row_note='The 13 rows of seven are a display of the same running sums. Their headings come from the 13 letters of matrixsumlist. The grouping itself requires no guessed width.',
                dbbi=DBBI,total_words=END[-1],unconsumed=W[END[-1]:],row_sums=rows,highlights=shown,
                from_distance=y-x,zero_based_BIP39=list(BOOK)[y-x],one_based_BIP39=list(BOOK)[y-x-1],
                valid_middle_selectors=sum(r['selected'] is not None for r in prime),
                valid_readings=[(r['packet'],r['selected']) for r in prime if r['selected'] is not None],
                prime_packets=len(prime),equal_sums_only=[r['packet'] for r in prime if len(set(r['triple_sums']))==1],
                all_groups=records)


def controls(records):
    # Conditional checks of the chosen model. These do not count the history of hypotheses tried.
    shifts=[]
    for shift in range(len(FAED)):
        hits=equal_triples(FAED[shift:]+FAED[:shift])
        if len(hits)>=2:
            shifts.append(dict(left_shift=shift,packets=hits,same_middle=len({s[3] for _,s in hits})==1))
    primary=[r for r in records if 'selector' in r]
    pairs=[]
    for x,y in combinations(primary,2):
        for k,(a,b) in enumerate(zip(x['words'],y['words']),1):
            if a==b:
                gap=OFFSETS[y['prior_sum']+k-1]-OFFSETS[x['prior_sum']+k-1]
                pairs.append(dict(packets=[x['packet'],y['packet']],index1=k,shared=a,letters=gap,entry=list(BOOK)[gap]))
    variants=Counter()
    changes=json.loads(src['HISTORY'].read_text())['changes']
    for flags in product([0,1],repeat=len(changes)):
        seq=W[:]
        for c,flag in zip(changes,flags):
            if flag:
                n=len(c['current'])
                i,=[j for j in range(len(seq)) if seq[j:j+n]==c['current']]
                seq[i:i+n]=c['committed']
        assert ''.join(seq)==TEXT
        same=seq[37]==seq[257]=='from'
        full=same and seq[36]=='eliminate' and seq[256]=='select'
        tail=seq[331:]==['ciao','bella','o']
        variants.update(dict(variants=1,both_from=same,verbs_and_from=full,signoff_only=tail,
                             all_three=full and tail))
    equal_pairs=[(i,j) for i,j in combinations(range(len(W)),2) if W[i]==W[j]]
    key_pairs=[[i+1,j+1,W[i]] for i,j in equal_pairs if OFFSETS[j]-OFFSETS[i]==BOOK['key']]
    return dict(rotations=len(FAED),at_least_two_equal_triples=shifts,
                comparison='Keep the DBBI groups fixed. Check every pair of prime groups for identical words in the same position. Then consider which pairs could receive the two b-centered repeats.',
                prime_pairs=len(list(combinations(primary,2))),same_relative_word=pairs,
                matching_b_selector_pairs=sum(r['index1']==2 for r in pairs),
                total_identical_word_pairs=len(equal_pairs),all_pairs_with_key_distance=key_pairs,
                historical_spacing=dict(variants),
                caution='Retrospective checks. Moving FAED preserves the stream but changes the packet contents. Trying all pairs conditions on the marker pattern. The spacing variants are dependent. These counts are not probabilities of author intention.')


def add_words(out,label,seq):
    if not seq:
        return
    for sep in ('',' '):
        out[label+repr(sep)]=sep.join(seq).encode()
    out[label+' initial']=''.join(w[0] for w in seq).encode()
    out[label+' final']=''.join(w[-1] for w in seq).encode()


def word_reads(records):
    out={}
    for name,p in [('before',70),('all',91)]:
        for cols in (7,13):
            if p%cols:
                continue
            rows=[records[i:i+cols] for i in range(0,p,cols)]
            for axis,lines in [('rows',rows),('columns',zip(*rows))]:
                sums=[sum(e['count'] for e in line) for line in lines]
                cuts=list(accumulate(sums))
                assert cuts[-1]==END[p-1]
                for label,idx in [('last',[v-1 for v in cuts]),('first',[0]+cuts[:-1])]:
                    add_words(out,f'{name} {cols} {axis} {label}',[W[i] for i in idx])
                out[f'{name} {cols} {axis} sums']=bytes(sums)
        for group,func in [('every',lambda r:True),('prime',lambda r:PRIME(r['packet'])),
                           ('other',lambda r:not PRIME(r['packet']))]:
            items=[r for r in records[:p] if func(r)]
            for key,idx in [('last',-1),('first',0)]:
                add_words(out,name+group+key,[r['words'][idx] for r in items if r['count']])
            add_words(out,name+group+' repeated on zero',[W[r['cumulative']-1] for r in items])
            add_words(out,name+group+' whole groups',sum((r['words'] for r in items),[]))
        add_words(out,name+' middle',[r['selected'] for r in records[:p] if r.get('selected')])
    return out


def paired_reads(records):
    direct={}
    binary={}
    a,b=records[12],records[70]
    for head,tail in [(a,b),(b,a)]:
        k=str(head['packet'])
        left,right=[records[r['packet']-2]['words'] for r in (head,tail)]
        for label,seq in [('previous',left+right),('zip',sum(([x,y] for x,y in zip(left,right)),[])),
                          ('verbs',[r['words'][0] for r in (head,tail)]),
                          ('commands',head['words'][:2]+tail['words'][:2]),
                          ('both',head['words']+tail['words']),
                          ('both with previous',left+head['words']+right+tail['words']),
                          ('previous verbs',left+head['words'][:1]+right+tail['words'][:1]),
                          ('previous commands',left+head['words'][:2]+right+tail['words'][:2])]:
            add_words(direct,k+label,seq)
        direct[k+' packet pair']=(head['faed']+tail['faed']).encode()
        direct[k+' triples']=(head['faed'][:3]+tail['faed'][:3]).encode()
    for word in ('from','eliminate','select','key','fromfrom','privatekey','eliminateselect','selecteliminate'):
        direct[word]=word.encode()
    # Read the literal unspaced interval in each endpoint convention, also
    # taking the 16 letters immediately before/after the two marked words.
    for rel in (0,1):
        for edge in ('start','end'):
            x,y=[OFFSETS[r['prior_sum']+rel+(edge=='end')] for r in (a,b)]
            k=f'{rel} {edge}'
            binary[k+' interval']=TEXT[x:y].encode()
            for l,r in product((-16,0),repeat=2):
                u=TEXT[x+l:x+l+16].encode()
                v=TEXT[y+r:y+r+16].encode()
                for op,val in [('forward',u+v),('backward',v+u),('xor',bytes(i^j for i,j in zip(u,v))),
                               ('alternating',bytes(t for pair in zip(u,v) for t in pair))]:
                    binary[f'{k} {l} {r} {op}']=val
    return direct,binary


def two_sides(records,targets):
    # Treat a repeated triplet's sum as a request for the previous 16
    # unspaced letters. Use the same positions on the known Beaufort layer.
    p,q=(OFFSETS[records[i-1]['prior_sum']] for i in [13,71])
    key='thematrixhasyou'
    beaufort=''.join(chr(97+(ord(key[i%15])-ord(ch))%26) for i,ch in enumerate(TEXT))
    alphabet=bytes([47,194,91,192,193,195,197,199,209,246,44,37,95,62,63,248,201,202,203,200,205,206,207,204,96,58])
    raw=bytes(alphabet[ord(ch)-97] for ch in beaufort)
    assert sha256(raw).hexdigest()=='bd7a29432546c67c4170e0c523ddbf43ae82d20ee187d1b4dbf7907a0faf4c7b'
    inputs={}
    report={k:dict(attempts=0,padding_success=0,reviews=[]) for k in targets}
    for label,source in [('plain',TEXT.encode()),('uppercase',TEXT.upper().encode()),
                         ('beaufort',beaufort.encode()),('raw',raw)]:
        u,v=source[p-16:p],source[q-16:q]
        assert len(u)==len(v)==16
        inputs[label+' first']=u
        inputs[label+' second']=v
        inputs[label+' xor']=bytes(i^j for i,j in zip(u,v))
        for order,(x,y) in enumerate([(u,v),(v,u)]):
            inputs[f'{label} {order}']=x+y
            inputs[f'{label} {order} interleaved']=bytes(i for pair in zip(x,y) for i in pair)
            for name,blob in targets.items():
                stats=report[name]
                stats['attempts']+=1
                dec=Cipher(algorithms.AES(x),modes.CBC(y)).decryptor()
                val=dec.update(blob[16:])+dec.finalize()
                n=val[-1]
                if 1<=n<=16 and val[-n:]==bytes([n])*n:
                    stats['padding_success']+=1
                    if sum(t in (9,10,13) or 32<=t<127 for t in val[:-n])>=.8*len(val[:-n]):
                        stats['reviews'].append([label,order])
    return inputs,report


def matrix_reads():
    # A separate hypothesis: 976 letters = 61 ordinary slots x 16 blue slots.
    # Parse the 84-slot DBBI reading, consuming b or be only at its prime positions.
    mask=prior['RULE']['parses'][84]
    marker=iter(mask)
    offset=0
    ordinary=''
    for i in range(1,85):
        if PRIME(i):
            token='b' if next(marker)=='B' else 'be'
            assert DBBI.startswith(token,offset)
            offset+=len(token)
        else:
            ordinary+=DBBI[offset]
            offset+=1
    assert offset==len(DBBI) and len(ordinary)==61 and mask.count('B')==16
    x,y=[OFFSETS[END[k-2]+1] for k in (13,71)]
    result={}
    for move in [0,len('from')]:
        span=TEXT[x+move:y+move]
        assert len(span)==61*16
        for layout,rows in [('rows',[span[i:i+16] for i in range(0,976,16)]),
                            ('columns',[span[i::61] for i in range(61)])]:
            tag=f'{layout} {move}'
            for step in (1,-1):
                for direction in (1,-1):
                    letters=''.join(row[::step][ord(sym)-97] for row,sym in zip(rows,ordinary[::direction]))
                    result[f'{tag} {step} {direction}']=letters.encode()
            for axis,lines in [('tall',rows),('wide',list(zip(*rows)))]:
                for base in (0,1):
                    sums=[sum(ord(c)-97+base for c in line) for line in lines]
                    result[f'{tag} {axis} {base} digits']=''.join(map(str,sums)).encode()
                    if max(sums)<=255:
                        result[f'{tag} {axis} {base} bytes']=bytes(sums)
                    if 0<min(sums) and max(sums)<=256:
                        add_words(result,f'{tag} {axis} {base} back',[W[256-n] for n in sums])
    return result


def direct_aes(materials,targets):
    # Test the 32-byte inputs literally as AES keys. With multiple CBC blocks,
    # an invalid final block definitively rejects a key for every possible IV.
    keys=set(value for value in materials.values() if len(value)==32)
    ivs={v[i:i+16] for v in keys for i in [0,16]}|{bytes(16)}
    report={}
    for name,blob in targets.items():
        stats=dict(keys=0,valid_padding=0,full_attempts=0,reviews=[])
        for key in sorted(keys):
            dec=Cipher(algorithms.AES(key),modes.CBC(blob[-32:-16])).decryptor()
            last=dec.update(blob[-16:])+dec.finalize()
            stats['keys']+=1
            n=last[-1]
            if not (1<=n<=16 and last[-n:]==bytes([n])*n):
                continue
            stats['valid_padding']+=1
            for iv in sorted(ivs):
                dec=Cipher(algorithms.AES(key),modes.CBC(iv)).decryptor()
                out=(dec.update(blob[16:])+dec.finalize())[:-n]
                stats['full_attempts']+=1
                if sum(t in (9,10,13) or 32<=t<127 for t in out)>=len(out)*.8:
                    stats['reviews'].append(dict(key_sha256=sha256(key).hexdigest(),
                                                  iv_sha256=sha256(iv).hexdigest(),output_sha256=sha256(out).hexdigest()))
        report[name]=stats
    return report


def main():
    src['get_source']()
    targets,known=prior['envelopes']()
    records=groups()
    structure=structural(records)
    control=controls(records)
    direct,binary=paired_reads(records)
    sides,aes128=two_sides(records,targets)
    tests={'two_groups':direct,'neighboring_16s':binary,'preceding_groups':sides,'running_sums':word_reads(records),'matrix_61_by_16':matrix_reads()}
    data=dict(date='2026-12-12',sources={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in
           (src['HTML'],src['PHASE2'],src['KEYS'],src['SPEECH'],src['LIST'],src['HISTORY'],BASE,src['BASE'],prior['BASE'])},
           decoded_letter_sha256=sha256(TEXT.encode()).hexdigest(),structure=structure,controls=control,
           positive_controls=dict(solved_plaintexts_sha256=known,byte_check='The recovered byte alphabet and Beaufort key reproduced the entire speech before spacing.',address_check='Known compressed and uncompressed P2PKH examples of scalar 1 checked in each test group.'),
           method='Try the literal phrases, their two orders and initials/finals. Test 16-byte sides of each anchor and the intervening text. Read the first and last words at cumulative DBBI cuts by glyph and row or column, with and without restricting to prime positions. Separately test a 61 by 16 matrix using the 61 ordinary slots of the 84-slot DBBI reading, the sums on each axis and direct backwards word distances. This last reshape is exploratory.',
           verification='Each unique answer per group gets the solved lowercase SHA256 hex password convention for each of the three puzzle envelopes. Check the SHA256 scalar and direct 32-byte values in both P2PKH serializations. Also test raw 32-byte AES keys on the final block first, then test both 16-byte ends from the group and the zero IV only when padding permits. Counts across groups include overlaps.',
           counts_only={a:dict(comparisons=0,status='not-run',reason='Order, layout, and segmentation controls alone produce no private key.') for a in grid['TARGETS']},
           additional_test='On the two preceding groups test plain, upper case, Beaufort and original bytes. Also test both assignments of the 16-byte values to AES-128 key and IV.',
           AES128=aes128,checks={})
    for label,materials in tests.items():
        rec=prior['verify_group'](materials,targets)
        rec['direct_AES']=direct_aes(materials,targets)
        rec['recipe_hashes']={tag:sha256(value).hexdigest() for tag,value in materials.items()}
        data['checks'][label]=rec
    data['totals']=dict(password_attempts=sum(a['attempts'] for t in data['checks'].values() for a in t['AES'].values()),
                        aes128_attempts=sum(t['attempts'] for t in aes128.values()),
                        aes128_reviews=sum(len(t['reviews']) for t in aes128.values()),
                        fully_readable=sum(v['readable'] for t in data['checks'].values() for a in t['AES'].values() for v in a['valid_padding']),
                        direct_aes_tests=sum(a['keys'] for t in data['checks'].values() for a in t['direct_AES'].values()),
                        direct_aes_reviews=sum(len(a['reviews']) for t in data['checks'].values() for a in t['direct_AES'].values()),
                        address_results={addr:dict(comparisons=sum(t['address_results'][addr]['compressed']+t['address_results'][addr]['uncompressed'] for t in data['checks'].values()),
                                    matches=sum(len(t['address_results'][addr]['matches']) for t in data['checks'].values())) for addr in grid['TARGETS']})
    Path(__file__).with_suffix('.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data['totals'])


if __name__=='__main__':
    main()
