"""Reproduce the SELECT word tests using local sources and faed-grid-architect.py's helpers.
Run with Python 3.12, cryptography, NumPy and Pillow. No network calls.
"""
from base64 import b64decode
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import json
import re
import runpy

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

HERE = Path(__file__).resolve().parent
BASE = HERE / 'faed-grid-architect.py'
grid = runpy.run_path(str(BASE))
ROOT, SPEECH, LIST, HISTORY, HTML = [grid[k] for k in ('ROOT','SPEECH','LIST','HISTORY','HTML')]
PHASE2 = ROOT / 'src/primary-path/phase2/phase.html'
KEYS = ROOT / 'puzzle_architecture.json'
BOOK = {w:i for i,w in enumerate(LIST.read_text().split())}
WORDS = SPEECH.read_text().split()
PACKETS = grid['load_packets']()
LONG = [p for p in PACKETS if len(p['text'])==7][::-1]
PRIMES = [p['pos'] for p in LONG]
RULE = grid['dbbi_palette'](PACKETS,LONG)
PAINT = RULE['predicted']
changed, = RULE['disagreement_with_84']
absent = len(RULE['parses'][84])+1
assert (changed,absent)==(21,24) and len(BOOK)==2048


def repeated(words):
    return {word for word,n in Counter(words).items() if n>1}


def lists(words):
    cut = words.index('select')
    a,b = words[:cut],words[cut+1:]
    positions = [i for i,x in enumerate(a,1) if x in BOOK]
    pre = [a[i-1] for i in positions]
    post = [x for x in b if x in BOOK]
    earlier = [x for i,x in enumerate(pre) if x in pre[i+1:]]
    later = [x for i,x in enumerate(pre) if x in pre[:i]]
    return a,b,positions,pre,post,earlier,later


def parts(words):
    a,b,_,pre,post,early,late = lists(words)
    other = [x for x in a if x not in BOOK]
    return dict(pre_choice=len(a), distinct_BIP=len(set(pre)), repeated_BIP_entries=len(early),
                repeated_BIP_types=len(set(late)), distinct_other=len(set(other)), other_repeats=len(other)-len(set(other)),
                post_choice=len(b), post_BIP=len(post), post_BIP_new=len(set(post)-set(pre)),
                post_repeated_types=len(repeated(b)), post_extra_occurrences=len(b)-len(set(b)))


def sensitivity():
    changes=json.loads(HISTORY.read_text())['changes']
    cases=Counter()
    for switches in product([0,1],repeat=len(changes)):
        variant=WORDS.copy()
        for change,use_old in zip(changes,switches):
            if use_old:
                n=len(change['current'])
                i,=[i for i in range(len(variant)) if variant[i:i+n]==change['current']]
                variant[i:i+n]=change['committed']
        assert ''.join(variant)==''.join(WORDS)
        a,b,_,pre,post,early,late=lists(variant)
        n24=len(early)==len(post)==24
        ends=n24 and early[changed-1]==late[absent-1]=='will'
        targets=ends and post[14]==post[20]=='result'
        width=len(b)
        mirrors=[i for i,(l,r) in enumerate(zip(reversed(a),b),1) if l==r]
        span=''.join(variant[len(a)-54:len(a)+55])
        echo=(mirrors==[54] and a[-54]=='will')
        aligned=len(span)==11*sum(x in BOOK for x in variant[len(a)-width:])
        cases.update(dict(variants=1, lengths_256_77=int((len(a),len(b))==(256,77)),
                          both_lists_24=int(n24), will_21_24=int(ends), plus_result_15_21=int(targets),
                          also_word_203_is_will=int(targets and a[202]=='will'),
                          only_echo_is_will_at_54=int(echo),
                          echo_and_length_fit=int(echo and aligned),
                          echo_and_length_fit_256_77=int(echo and aligned and (len(a),len(b))==(256,77))))
    return dict(method='All combinations of 11 documented word-break changes. The letters never change. The variants are dependent, not a random sample.',**cases)


def controls(pre,slots):
    # Move the two WILL tokens among the 75 dictionary slots, leaving the
    # other 73 dictionary entries in their original relative order.
    base = [x for x in pre if x!='will']
    hits=[]
    placements=0
    for i,j in combinations(range(len(pre)),2):
        test=base.copy()
        test.insert(i,'will')
        test.insert(j,'will')
        placements+=1
        if sum(x in test[q+1:] for q,x in enumerate(test[:i])) == changed-1 and \
           sum(x in test[:q] for q,x in enumerate(test[:j])) == absent-1:
            hits.append([slots[i],slots[j]])
    return dict(method='Reinsert just the two pre-choice WILL tokens in the 75 fixed BIP39 slots, retaining every other word in relative order. Count 21 and 24 in the two deletion lists. The rule and targets were selected after observation.',
                placements=placements, hits=len(hits), pairs=hits)


def boundary_test(a,b,pre,post,early,late):
    # Test whether any of the new 24-item lists independently calls the colors.
    readings={}
    for name,seq in [('omit last',early),('omit first',late),
                     ('post repeated words including firsts',[w for w in b if w in repeated(b)])]:
        assert len(seq)==24 and len(set(seq))==9
        for direction in (1,-1):
            order=seq[::direction]
            for last in (False,True):
                paint=''.join('B' if w in (order[i+1:] if last else order[:i]) else 'Y' for i,w in enumerate(order))
                readings[f'{name}, {direction}, yellow on '+('last' if last else 'first')]=dict(colors=paint,
                    matches=grid['score'](paint,PAINT))
    links=[]
    for j,k in combinations(range(24),2):
        if post[j]!=post[k]:
            continue
        n=PRIMES[j]*PRIMES[k]
        links.append(dict(word=post[j],slots=[j+1,k+1],descending_packet_positions=[PRIMES[j],PRIMES[k]],
                          product=n,prefix_word=a[n-1] if n<=len(a) else None))
    back=[]
    for i,x in enumerate(a,1):
        if x not in repeated(pre):
            continue
        for p,q in combinations(PRIMES,2):
            if p*q==i:
                back.append(dict(position=i,word=x,factors=[p,q],post_words=[post[PRIMES.index(v)] for v in (p,q)]))
    return dict(method='Use the prime positions of the 24 long FAED packets in marker order. For every equal pair of suffix BIP39 words, multiply its two packet positions. Look up that one-based position before SELECT without wrapping. Also factor every pre-choice occurrence of a repeated BIP39 word into two different packet primes.',
                repeated_pairs=links,reverse_lookup=back,paint=PAINT,
                repeat_color_rules=readings,max_color_agreement=max(v['matches'] for v in readings.values()))


def digest(b):
    return sha256(b).digest()


def envelope(s):
    data=b64decode(s,validate=True)
    assert data.startswith(b'Salted__') and len(data)%16==0
    return data


def decode(data,answer):
    # Established GSMG convention used by the earlier public puzzle stages.
    seed=sha256(answer).hexdigest().encode()+data[8:16]
    key=digest(seed)
    iv=digest(key+seed)[:16]
    dec=Cipher(algorithms.AES(key),modes.CBC(iv)).decryptor()
    clear=dec.update(data[16:])+dec.finalize()
    n=clear[-1]
    if 1<=n<=16 and clear[-n:]==bytes([n])*n:
        return clear[:-n]
    return None


def envelopes():
    def fields(path):
        return [''.join(t.split()) for t in re.findall(r'<textarea[^>]*>(.*?)</textarea>',path.read_text(),re.S)]
    def embedded(data):
        return envelope(b''.join(re.search(rb'U2FsdGVkX1[A-Za-z0-9+/=\r\n]+',data)[0].split()))
    p2,p3=map(envelope,fields(PHASE2))
    steps=json.loads(KEYS.read_text())['primary_path']['steps']
    stage=next(s for s in steps if s['id']=='phase3')
    solved=[decode(p2,b'causality'),decode(p3,stage['password'].encode())]
    solved.append(decode(embedded(solved[-1]),stage['phase32']['password'].encode()))
    assert [len(t) for t in solved]==[648,4090,2422]
    base,cosmic=fields(HTML)
    bits=base[959:999].translate(str.maketrans('ab','01'))
    assert int(bits,2).to_bytes(5,'big')==b'enter'
    targets={'Phase 3.2 terminal':embedded(solved[2]),'SalPhaseIon':envelope(base[895:959]+base[999:1063]),
             'Cosmic Duality':envelope(cosmic)}
    return targets, [sha256(t).hexdigest() for t in solved]


def pack(bits):
    assert len(bits)%8==0
    return int(bits,2).to_bytes(len(bits)//8,'big')


def verify_group(materials,targets):
    answers=set(materials.values())
    keys={name+' SHA256':digest(value) for name,value in materials.items()}
    keys.update({name+' direct':v for name,v in materials.items() if len(v)==32})
    probes={}
    for label,blob in targets.items():
        valid=[]
        for answer in sorted(answers):
            text=decode(blob,answer)
            if text is not None:
                valid.append(dict(length=len(text), printable=sum(c in (9,10,13) or 32<=c<127 for c in text),
                                  sha256=sha256(text).hexdigest(), readable=bool(text) and all(32<=c<127 or c in (9,10,13) for c in text)))
        probes[label]=dict(attempts=len(answers),valid_padding=valid)
    return dict(distinct_answers=len(answers),AES=probes,**grid['verify'](keys))


def mirror(targets):
    mid = WORDS.index('select')
    width = len(WORDS)-mid-1
    windows = []
    for i in range(width,len(WORDS)-width):
        hits = [j for j in range(1,width+1) if WORDS[i-j]==WORDS[i+j]]
        size = 11*sum(t in BOOK for t in WORDS[i-width:i+width+1])
        for j in hits:
            windows.append(dict(center=i+1,distance=j,word=WORDS[i-j],
                                letters=len(''.join(WORDS[i-j:i+j+1])),bits=size))
    actual, = [r for r in windows if r['center']==mid+1]
    d=actual['distance']
    left,right=mid-d,mid+d
    inner=WORDS[left:right+1]
    outside=WORDS[mid-width:left],WORDS[right+1:mid+width+1]
    text=''.join(inner)
    entries=[x for x in WORDS[mid-width:mid+width+1] if x in BOOK]
    assert len(entries)==48 and len(text)==528 and list(map(len,outside))==[23,23]
    assert len(''.join(WORDS[:left]))==899 and len(''.join(WORDS[:right+1]))==1427
    materials={}
    for name,words in [('inner',inner),('left wing',outside[0]),('right wing',outside[1]),
                       ('both wings',outside[0]+outside[1]),('BIP39',entries)]:
        for joined in [True,False]:
            materials[f'{name} joined={joined}']=('' if joined else ' ').join(words).encode()
    bounds=[]
    checks=[]
    for order in ['given','reverse left half','reverse right half','reverse whole']:
        seq={'given':entries,'reverse left half':entries[23::-1]+entries[24:],
             'reverse right half':entries[:24]+entries[:23:-1],'reverse whole':entries[::-1]}[order]
        for bitstep in [1,-1]:
            name=f'{order}, bit direction {bitstep}'
            bits=''.join(format(BOOK[w],'011b')[::bitstep] for w in seq)
            # A common letter map can do no better than each letter's majority
            # target value, even if it is allowed to see every target bit.
            counts=Counter(zip(text,bits))
            missed=sum(min(counts[c,'0'],counts[c,'1']) for c in set(text))
            bounds.append(dict(order=name,errors=missed))
            materials[name+' full']=pack(bits)
            for bit in '01':
                materials[name+' keep '+bit]=''.join(c for c,v in zip(text,bits) if v==bit).encode()
            for label,offset in [('A odd',0),('A even',1)]:
                body=''.join(str((ord(c)+offset)%2 ^ int(v)) for c,v in zip(text,bits))
                materials[name+' xor '+label]=pack(body)
            for label,side in [('left',bits[:264]),('right',bits[264:]),
                               ('both xor',''.join(str(int(x)^int(y)) for x,y in zip(bits[:264],bits[264:])))]:
                packed=pack(side)
                checks.append(dict(order=name,side=label,valid_checksum=digest(packed[:32])[0]==packed[-1]))
                materials[name+label+' packed']=packed
                materials[name+label+' first32']=packed[:32]
                materials[name+label+' last32']=packed[-32:]
    return dict(method='The suffix has 77 words. Compare all 77 opposite pairs about SELECT. Count letters between matching endpoints inclusive and 11 bits per BIP39 occurrence across all 155 words, including SELECT. Repeat at every center with 77 words on both sides.',
                actual=actual, endpoints=[left+1,right+1], outer_word_range=[mid-width+1,mid+width+1],
                outer_word_counts=list(map(len,outside)), BIP39=entries,
                source_offsets_zero_based_half_open=[899,1427],
                centers=len(WORDS)-2*width, equal_pairs=len(windows),
                equal_length_hits=[r for r in windows if r['letters']==r['bits']],
                limit='The center, window width, endpoints and bit comparison are exploratory. Nearby centers overlap and this is not a probability of intention.',
                mapping='Allow any shared letter-to-bit map fitted on all 528 positions against each index ordering. Test text, outer wings, 0/1-selected letters, parity XOR, packed halves and their XOR. No candidate seed derivation.',
                lookup_errors=bounds, checksum_tests=checks, **verify_group(materials,targets))


def test_words(a,b,early,late,post,targets):
    literal={}
    def add(name,seq):
        for sep,style in [('','joined'),(' ','spaced')]:
            literal[name+' '+style]=sep.join(seq).encode()
    marks=[i for i,x in enumerate(a) if x=='last']
    for i in (-1,1):
        add('neighbors '+str(i),[a[k+i] for k in marks])
    for width in (2,3):
        add('last phrases '+str(width),[s for k in marks for s in a[k+2-width:k+2]])
    for term in ('will','result','will result','will not be','will be','not','ultimately','free will',
                 'willpower','will to live','will ultimately result','will not be will be',
                 'will result will ultimately result','not ultimately','say will','will say',
                 'system will','will system','result result','will result result'):
        add(term,term.split())
    for name,seq in [('pre nonfinal',early),('pre nonfirst',late),('post repeated',[x for x in b if x in repeated(b)])]:
        add(name,seq)
        add(name+' first order',list(dict.fromkeys(seq)))
        add(name+' last order',list(dict.fromkeys(seq[::-1]))[::-1])
    masks={}
    for direction in (1,-1):
        stream=a[::direction]
        # All 14 nonconstant Boolean functions of BIP membership and repetition.
        for rule in range(1,15):
            seq=''.join(str((rule >> (2*(x in BOOK)+(x in stream[:i]))) & 1) for i,x in enumerate(stream))
            masks[f'{direction} table {rule}']=pack(seq)
            masks[f'{direction} table {rule} reversed']=pack(seq[::-1])
    pairs={}
    checksums=[]
    for name,seq in [('pre nonfinal',early),('pre nonfirst',late)]:
        for step in (1,-1):
            x=[BOOK[w] for w in seq[::step]]
            y=[BOOK[w] for w in post]
            schemes={'before':x,'xor':[v^u for v,u in zip(x,y)],
                     'sum':[(v+u)%2048 for v,u in zip(x,y)],
                     'difference':[(v-u)%2048 for v,u in zip(x,y)],
                     'opposite difference':[(u-v)%2048 for v,u in zip(x,y)]}
            for c in 'BY':
                schemes['pick before on '+c]=[v if m==c else u for v,u,m in zip(x,y,PAINT)]
            for method,nums in schemes.items():
                tag=f'{name} {step} {method}'
                raw=pack(''.join(f'{i:011b}' for i in nums))
                checksums.append(dict(rule=tag,valid=digest(raw[:32])[0]==raw[-1]))
                pairs[tag+' packed']=raw
                pairs[tag+' first 32']=raw[:32]
                pairs[tag+' last 32']=raw[-32:]
    return dict(method='Each distinct answer is tested locally with SHA-256 lowercase hex as the password and AES-256-CBC with SHA-256 EVP. SHA-256 of every answer and each direct 32-byte value were checked as puzzle scalars in both P2PKH forms against both published targets. Counts are per group. No mnemonic seed derivation.',
                last_neighbor_words=[a[k+1] for k in marks], literal=verify_group(literal,targets),
                mask_rule='Read 256 words before SELECT in each direction and apply every nonconstant binary truth table of BIP39 membership and prior occurrence. Also reverse each bit stream.',
                masks=verify_group(masks,targets),
                pairing='Align either 24-word pre-choice list in either direction with the 24 BIP39 words after SELECT. Use dictionary indices on their own, XOR, sum or difference modulo 2048, or choose sides by the FAED color. Test packed bytes and either 32-byte end.',
                checksums=checksums,paired=verify_group(pairs,targets))


def main():
    a,b,slots,pre,post,early,late=lists(WORDS)
    assert repeated(pre)&repeated(post)=={'will'}
    assert len(early)==len(late)==len(post)==24
    targets,controls_sha=envelopes()
    data=dict(date='2026-12-12',sources={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
              for p in (HTML,PHASE2,KEYS,SPEECH,LIST,HISTORY,BASE)},
              scope='Test literal LAST and last occurrences before SELECT, using the existing transcript spacing and English BIP39 list. Exploratory after marker positions 21 and 24 were known.',
              counts=parts(WORDS),repeated_before=sorted(repeated(pre)),repeated_after=sorted(repeated(post)),
              before_nonfinal=early,before_nonfirst=late,after=post,marker_positions=[changed,absent],
              will_positions=[i for i,w in enumerate(WORDS,1) if w=='will'],
              result_positions=[i for i,w in enumerate(WORDS,1) if w=='result'],
              comparisons=boundary_test(a,b,pre,post,early,late),spacing=sensitivity(),mirror=mirror(targets),
              pre_order_control=controls(pre,slots),positive_controls=dict(solved_stage_sha256=controls_sha,
                 addresses='Compressed and uncompressed scalar-one P2PKH controls rerun in each group.'),
              checks=test_words(a,b,early,late,post,targets),
              structure_only={t:dict(comparisons=0,status='not-run',reason='Spacing, position and color counts alone supply no private key.') for t in grid['TARGETS']},
              limits='The product rule was noticed after inspection. Its second WILL gives different words. Counts and rank coincidences depend on spacing, and cannot be multiplied into a probability of design.')
    HERE.joinpath('architect-last-occurrences.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data['spacing'],data['pre_order_control'])
    print('Checksums',sum(item['valid'] for item in data['checks']['checksums']))
    for k in ['literal','masks','paired']:
        print(k,data['checks'][k])


if __name__=='__main__':
    main()
