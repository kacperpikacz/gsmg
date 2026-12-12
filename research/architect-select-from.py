"""Reproduce the SELECT FROM investigation with Python 3.12, numpy, Pillow and cryptography.
Inputs and published-target checks are local. Only writes the evidence JSON alongside this file.
"""
from base64 import b64decode, b64encode
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
import json
import re
import runpy

import numpy as np
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

HERE = Path(__file__).resolve().parent
BASE = HERE/'architect-last-occurrences.py'
prior=runpy.run_path(str(BASE))
ROOT, SPEECH, LIST, HISTORY, HTML, PHASE2, KEYS = [prior[k] for k in ('ROOT','SPEECH','LIST','HISTORY','HTML','PHASE2','KEYS')]
grid, words, book, rule, paint = [prior[k] for k in ('grid','WORDS','BOOK','RULE','PAINT')]
prime = grid['prime']
mask = rule['parses'][84]
pivot = words.index('select')+1
assert words[pivot-1:pivot+1]==['select','from'] and mask.count('Y')==7
text=''.join(words)
offsets=np.cumsum([0]+list(map(len,words))).tolist()
start,split,stop=[offsets[i] for i in [pivot-24,pivot,pivot+24]]
assert (start,split,stop)==(1021,1149,1277)
window=words[pivot-24:pivot+24]
plain=''.join(window)
assert plain==text[start:stop] and len(plain)==256


def get_source():
    fields=re.findall(r'<textarea[^>]*>(.*?)</textarea>',PHASE2.read_text(),re.S)
    step=next(i for i in json.loads(KEYS.read_text())['primary_path']['steps'] if i['id']=='phase3')
    clear3=prior['decode'](prior['envelope'](''.join(fields[1].split())),step['password'].encode())
    data=b''.join(re.search(rb'U2FsdGVkX1[A-Za-z0-9+/=\r\n]+',clear3)[0].split())
    clear=prior['decode'](prior['envelope'](data),step['phase32']['password'].encode())
    raw=clear.split(b'\r\n\r\n')[2]
    assert sha256(raw).hexdigest()=='bd7a29432546c67c4170e0c523ddbf43ae82d20ee187d1b4dbf7907a0faf4c7b'
    # Existing recovered byte alphabet, followed by the solved Beaufort step.
    alphabet=bytes([47,194,91,192,193,195,197,199,209,246,44,37,95,62,63,248,201,202,203,200,205,206,207,204,96,58])
    cipher=''.join(chr(97+alphabet.index(b)) for b in raw)
    key='thematrixhasyou'
    decoded=''.join(chr(97+(ord(key[i%15])-ord(c))%26) for i,c in enumerate(cipher))
    assert decoded==text
    return raw[start:stop],cipher[start:stop].encode()


def counts(seq):
    pos=seq.index('select')+1
    ends=np.cumsum([0]+list(map(len,seq))).tolist()
    left=seq[pos-24:pos][::-1]
    right=seq[pos:pos+24]
    def lengths(w):
        return [sum(len(x) for x,t in zip(w[1:],mask) if t==color) for color in 'BY']
    return dict(word_counts=[len(left),len(right)],left=ends[pos]-ends[pos-24],right=ends[pos+24]-ends[pos],
                edges=[left[-1],right[-1]],colors=[lengths(left),lengths(right)],
                full_hits=[i for i in range(24,len(seq)-23) if ends[i]-ends[i-24]==ends[i+24]-ends[i]==128],
                width_hits=[i+1 for i in range(len(seq)-47) if ends[i+48]-ends[i]==256])


def spacing():
    variants=Counter()
    changes=json.loads(HISTORY.read_text())['changes']
    for flags in product((False,True),repeat=len(changes)):
        seq=words[:]
        for c,change in zip(changes,flags):
            if change:
                n=len(c['current'])
                i,=[i for i in range(len(seq)) if seq[i:i+n]==c['current']]
                seq[i:i+n]=c['committed']
        info=counts(seq)
        match=(info['left']==info['right']==128)
        variants.update(dict(variants=1,split_128_128=match,blue_80_both=all(b==80 for b,y in info['colors']),
                             both_properties=match and all(b==80 for b,y in info['colors'])))
    return variants


def evidence():
    left=window[:24][::-1]
    right=window[24:]
    choices=np.array(list(combinations(range(23),7)))
    controls=[]
    for a,b in product([1,-1],repeat=2):
        hit=[]
        for side in [left[1:][::a],right[1:][::b]]:
            v=np.array(list(map(len,side)))
            hit.append(v.sum()-v[choices].sum(axis=1)==80)
        controls.append(dict(left=a,right=b,both=hit[0]&hit[1]))
    s=counts(words)
    assert s['colors']==[[80,42],[80,44]]
    table=[dict(position=i,paint=c,left=x,right=y) for i,(x,y,c) in enumerate(zip(left[1:],right[1:],mask),1)]
    readings={label:{c:' '.join(r[label] for r in table if r['paint']==c) for c in 'YB'} for label in ('left','right')}
    return dict(source_check='The byte alphabet and Beaufort key reproduce every decrypted letter before applying the existing word breaks.',
                transcript_sha256=sha256(text.encode()).hexdigest(),word_count=len(words),offsets0=[start,split,stop],
                word_intervals1=[[pivot-23,pivot],[pivot+1,pivot+24]],center=['select','from'],
                windows_checked=len(words)-47,counts=s,rows=table,readings=readings,
                mask_rule='Keep SELECT FROM as the hinge. Number the other 23 words on each side outwards, with the 84-slot DBBI colors. The two blue sets contain 80 letters each. Include each hinge word with yellow to get 48 letters on each side.',
                controls=dict(masks=len(choices),both_outward=int(controls[0]['both'].sum()),
                              either_direction_per_side=int(np.logical_or.reduce([r['both'] for r in controls]).sum()),
                              description='All choices of seven yellow slots with the remaining sixteen blue. Counts are conditional on this split and these two target lengths, selected during exploration. They are not odds of author intent.'),
                spacing_test=dict(description='Revert any subset of the eleven recorded word-break differences. These share the same underlying letters.',**spacing()),
                right_split=[''.join(right[1:17]),''.join(right[17:])],
                first_private=text.find('privatekey'),second_private=text.rfind('privatekey'),
                select_aligned_key=('thematrixhasyou'*103)[split-6:split])


def word_forms(targets):
    materials={}
    def add(tag,ws):
        for sep in ('',' '):
            materials[tag+repr(sep)]=sep.join(ws).encode()
        materials[tag+' heads']=''.join(w[0] for w in ws).encode()
        materials[tag+' tails']=''.join(w[-1] for w in ws).encode()
    left,right=window[:24][::-1],window[24:]
    for name,side in [('left',left),('right',right)]:
        for step in (1,-1):
            for desc,seq in [('all',side),('23',side[1:]),('16',side[1:17]),('7',side[17:])]:
                add(f'{name} {step} {desc}',seq[::step])
            for row,pattern in rule['parses'].items():
                for desc,seq in [('outer23',side[1:]),('inner23',side[:-1])]:
                    for c in 'BY':
                        selected=[w for w,t in zip(seq,pattern) if t==c]
                        add(f'{name} {step} {row} {desc} {c}',selected[::step])
        for a,b in product([1,-1],repeat=2):
            streams={'B':iter(side[1:17][::a]),'Y':iter(side[17:][::b])}
            add(f'{name} weave {a} {b}',[next(streams[c]) for c in mask])
    for dl,dr in product([1,-1],repeat=2):
        for desc,pat in [('DBBI84',mask),('DBBI83',rule['parses'][83]),('poster',paint)]:
            l,r=left[24-len(pat):][::dl],right[24-len(pat):][::dr]
            for c in 'BY':
                fl=[x if v==c else y for x,y,v in zip(l,r,pat)]
                fr=[y if v==c else x for x,y,v in zip(l,r,pat)]
                tag=f'{dl} {dr} {desc} {c}'
                add(tag,fl)
                add(tag+' both',fl+fr)
                add(tag+' interleave',[t for pair in zip(fl,fr) for t in pair])
    return dict(method='Test literal spans, initials, finals, the 16/7 phrase in both directions, DBBI readings as selectors, weaving the 16 and 7 words in DBBI order, and mirrored word choices by both DBBI parses and the poster colors.',
                **prior['verify_group'](materials,targets))


def split_fields(data):
    fields=[]
    off=0
    for w in window:
        fields.append(data[off:off+len(w)])
        off+=len(w)
    assert off==256
    return fields[:24][::-1],fields[24:]


def raw_layouts(sources,targets):
    keys={}
    fields={}
    materials={}
    def record(label,data):
        materials[label]=data
        if len(data)==32:
            keys[label]=data
    for data_name,raw in sources.items():
        halves=split_fields(raw)
        for side,ordered in enumerate(halves):
            for d in (1,-1):
                tag=f'{data_name} {side} {d}'
                base=b''.join(ordered[::d])
                record(tag,base)
                for k in range(4):
                    record(f'{tag} quarter{k}',base[32*k:32*k+32])
                record(tag+' xor quarters',bytes(a^b^c^e for a,b,c,e in zip(base[:32],base[32:64],base[64:96],base[96:])))
                if data_name=='plain':
                    decoded=b64decode(base,validate=True)
                    record(tag+' as base64',decoded)
                    for k in range(3):
                        record(f'{tag} base64 third{k}',decoded[32*k:32*k+32])
                for c in 'BY':
                    part=[x for x,v in zip(ordered[1:],mask) if v==c]
                    record(tag+c,b''.join(part[::d]))
                    if c=='Y':
                        part=[ordered[0]]+part
                    units=b''.join(part[::d])
                    fields[tag+c]=units
                    record(tag+c+' with center',units)
                    if c=='Y':
                        assert len(units)==48
                        for idx in (0,16):
                            record(f'{tag} yellow32 {idx}',units[idx:idx+32])
                    else:
                        assert len(units)==80
        for direction in (1,-1):
            L,R=raw[:128],raw[128:][::direction]
            record(f'{data_name} xor {direction}',bytes(x^y for x,y in zip(L,R)))
            for width in (16,32):
                for j in range(0,128,width):
                    val=bytes(x^y for x,y in zip(L[j:j+width],R[j:j+width]))
                    record(f'{data_name} xor {direction} width{width} offset{j}',val)
    # The direct key test uses the final ciphertext block. In CBC, its
    # decryption is independent of the IV when the envelope has multiple blocks.
    raw_results={}
    for name,blob in targets.items():
        hits=[]
        for k in sorted(set(keys.values())):
            dec=Cipher(algorithms.AES(k),modes.CBC(blob[-32:-16])).decryptor()
            out=dec.update(blob[-16:])+dec.finalize()
            n=out[-1]
            if 1<=n<=16 and out[-n:]==bytes([n])*n:
                hits.append(k)
        ivs={blob[8:16]*2,bytes(16)}
        for v in fields.values():
            if len(v)==48:
                ivs.update([v[:16],v[32:]])
        valid=[]
        for k,iv in product(hits,sorted(ivs)):
            dec=Cipher(algorithms.AES(k),modes.CBC(iv)).decryptor()
            raw=dec.update(blob[16:])+dec.finalize()
            clear=raw[:-raw[-1]]
            if all(c in (9,10,13) or 32<=c<127 for c in clear):
                valid.append(sha256(clear).hexdigest())
        raw_results[name]=dict(distinct_keys=len(set(keys.values())),padding_success=len(hits),
                               ivs=len(ivs),full_attempts=len(hits)*len(ivs),readable=valid)
    # Also test the two hypothetical in-text 80-byte ciphertext fields with
    # the 48-byte field supplying 32 bytes of key and 16 bytes of IV.
    local={'attempts':0,'valid_padding':0,'readable':[]}
    for secret in set(t for t in fields.values() if len(t)==48):
        for key,iv in ((secret[:32],secret[32:]),(secret[16:],secret[:16])):
            for cipher in set(t for t in fields.values() if len(t)==80):
                local['attempts']+=1
                dec=Cipher(algorithms.AES(key),modes.CBC(iv)).decryptor()
                out=dec.update(cipher)+dec.finalize()
                n=out[-1]
                if 1<=n<=16 and out[-n:]==bytes([n])*n:
                    local['valid_padding']+=1
                    if all(c in (9,10,13) or 32<=c<127 for c in out[:-n]):
                        local['readable'].append(sha256(out[:-n]).hexdigest())
    return dict(method='Plaintext, capitals, Beaufort and original bytes. Test each side in both word orders, 32-byte quarters, Base64 thirds of the lowercase sides, XOR halves, and 80/48 DBBI selections including 32-byte ends. Compare direct 32-byte keys using the final block first, then both 16-byte ends of the 48-byte fields, zero IV and repeated salt for any padding successes.',
                direct=raw_results,internal_80_48=local,**prior['verify_group'](materials,targets))


def masks_and_sums(sources,targets):
    """Test 256 bits on the literal passage. Every mask has a recorded origin."""
    materials={}
    zero_masks={}
    alphabet=''.join(sorted(set(plain)))
    assert len(alphabet)==24 and set('abcdefghijklmnopqrstuvwxyz')-set(alphabet)=={'j','z'}
    def add(name,bits,zero=False):
        assert len(bits)==256 and set(bits)<=set('01')
        if zero:
            zero_masks[name]=bits
        for direction in (1,-1):
            t=bits[::direction]
            materials[name+f' bits {direction}']=prior['pack'](t)
            materials[name+f' complement {direction}']=prior['pack'](t.translate(str.maketrans('01','10')))
    patterns={'paint':paint}
    for size,code in rule['parses'].items():
        for c in 'BY':
            patterns[f'{size} center {c}']=c+code
            patterns[f'{size} outer {c}']=code+c
    for name,pattern in patterns.items():
        binary=pattern.translate(str.maketrans('BY','10'))
        for label,s in [('sorted',alphabet),('encountered',''.join(dict.fromkeys(plain))),
                        ('last',''.join(dict.fromkeys(plain[::-1])))]:
            add(f'{name} alphabet {label}',plain.translate(str.maketrans(s,binary)))
        for a,b in product([1,-1],repeat=2):
            cols=binary[::a]+binary[::b]
            add(f'{name} per word {a} {b}',''.join(t*len(w) for w,t in zip(window,cols)),True)
    for base in (0,1):
        for label,seq in [('transcript',list(range(start+base,stop+base))),('window',list(range(base,256+base))),
                          ('half',list(range(base,128+base))*2)]:
            add(f'prime {label} {base}',''.join('1' if prime(i) else '0' for i in seq),True)
    for name,seq in [('initial',['1'+'0'*(len(w)-1) for w in window]),
                     ('final',['0'*(len(w)-1)+'1' for w in window]),
                     ('BIP39',[('1' if w in book else '0')*len(w) for w in window]),
                     ('prime length',[('1' if prime(len(w)) else '0')*len(w) for w in window]),
                     ('inside word',[''.join('1' if prime(i) else '0' for i in range(1,len(w)+1)) for w in window])]:
        add(name,''.join(seq),True)
    for boundary,m in zero_masks.items():
        for keep in '01':
            selected=''.join(t for t,v in zip(plain,m) if v==keep)
            if selected:
                materials[boundary+' select '+keep]=selected.encode()
                materials[boundary+' literal 0 '+keep]=''.join(t if v==keep else '0' for t,v in zip(plain,m)).encode()
    for c in ('aeiou','aeiouy','matrixsumlist','yinyang','yingyang','thematrixhasyou','enter','privatekey',
              'thispassword','lastwordsbeforearchichoice','followthewhiterabbit','abcdefghi','abehi','beh'):
        add('keep '+c,''.join('1' if ch in c else '0' for ch in plain))
    for label,seq in sources.items():
        if label=='caps':
            continue
        for j in range(8):
            b=''.join(str((v>>j)&1) for v in seq)
            if len(set(b))==2:
                add(f'{label} bit {j}',b)
        if label=='raw':
            continue
        for offset in (0,1):
            nums=np.array([v-97+offset for v in seq])
            add(f'{label} prime {offset}',''.join('1' if prime(int(n)) else '0' for n in nums))
            for shape in ((16,16),(8,32),(32,8)):
                matrix=nums.reshape(shape)
                for axis in (0,1):
                    values=matrix.sum(axis=axis).tolist()
                    tag=f'{label} {offset} {shape} {axis}'
                    materials[tag+' numbers']=''.join(map(str,values)).encode()
                    materials[tag+' low bytes']=bytes(n%256 for n in values)
                    materials[tag+' letters']=bytes(97+(n-offset)%26 for n in values)
                    if all(1<=n<=pivot-1 for n in values):
                        materials[tag+' backwards']=''.join(words[pivot-1-n] for n in values).encode()
    # Read a 14 by 14 poster inside a 16 by 16 text square. Test the rim as
    # either polarity rather than imposing another inferred 60-letter code.
    image,tape,bits=grid['poster']()
    m=np.array([int(t in '1B') for t in image]).reshape(14,14)
    for turn,flip,rim in product(range(4),[False,True],[0,1]):
        matrix=np.pad(np.rot90(m[:,::-1] if flip else m,turn),1,constant_values=rim)
        for label,chars in [('plain',plain),('cipher',sources['cipher'].decode())]:
            for base in (0,1):
                f=np.array([int(prime(ord(c)-97+base)) for c in chars])
                add(f'overlay {turn} {flip} {rim} {label} {base}',''.join(map(str,matrix.ravel()^f)))
    # Ignore all-zero or all-one scalars. No valid key can have either form.
    materials={n:v for n,v in materials.items() if v and v not in (bytes(32),bytes([255])*32)}
    return dict(method='Pack the 256 positions directly as bits using DBBI/FAED colors by word and by the 24-letter alphabet, prime positions or values, literal clue letters, word edges, BIP39 flags and individual bit planes. Reverse and complement. Also remove or replace masked letters, take row and column sums and compare prime flags with the centered original poster. No padding of short output into a key.',
                alphabet=alphabet,**prior['verify_group'](materials,targets))


def equal_masks(targets):
    """Check all simultaneous length fits, without relying on a choice of DBBI."""
    left=window[:24][::-1]
    right=window[24:]
    materials={}
    hits=[]
    for yellow in combinations(range(1,24),7):
        if sum(len(left[i]) for i in yellow)!=42 or sum(len(right[i]) for i in yellow)!=44:
            continue
        code=''.join('Y' if i in yellow else 'B' for i in range(1,24))
        hits.append(code)
        for label,side in [('left',left),('right',right)]:
            blue=''.join(w for w,c in zip(side[1:],code) if c=='B')
            materials[code+label+' blue']=blue.encode()
            materials[code+label+' yellow']=(side[0]+''.join(side[i] for i in yellow)).encode()
        bits=''.join(str(int(c=='B'))*len(w) for c,w in zip(code[::-1]+'YY'+code,window))
        materials[code+' packed']=prior['pack'](bits)
        materials[code+' inverted']=prior['pack'](bits.translate(str.maketrans('01','10')))
    assert mask in hits and len(hits)==350
    return dict(method='For all 350 colorings giving two 80-letter blue groups read each 80- and 48-letter sequence outwards. Encode the colors of the words in the original passage as one bit per letter, assigning the two center words to yellow. Test both bit polarities.',
                **prior['verify_group'](materials,targets))


def paired_sources(sources,targets):
    """Pair the two halves with the original 128-character Base64 texts and raw payloads."""
    alphabet=b'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/'
    direct={k:v for k,v in targets.items() if len(v)==96}
    assert len(direct)==2
    inputs={}
    probes={}
    def combine(a,b):
        assert len(a)==len(b)
        return bytes(x^y for x,y in zip(a,b))
    def store(name,data):
        inputs[name]=data
        printable=sum(t in (9,10,13) or 32<=t<127 for t in data)
        probes[name]=[len(data),printable,data.startswith(b'Salted__')]
    for source in ('plain','caps','cipher'):
        for side,parts in enumerate(split_fields(sources[source])):
            for direction in (1,-1):
                whole=b''.join(parts[::direction])
                eighty=b''.join([word for word,c in zip(parts[1:],mask) if c=='B'][::direction])
                assert len(eighty)==80
                tag=f'{source} {side} {direction}'
                for extra in [False,True]:
                    chosen=[prime(n) or (n==1 and extra) for n in range(1,129)]
                    for invert in [False,True]:
                        inputs[f'{tag} primes {extra} {invert}']=bytes(t for t,k in zip(whole,chosen) if k!=invert)
                for name,blob in direct.items():
                    base=b64encode(blob)
                    key=tag+name
                    store(key+' 80',combine(eighty,blob[16:]))
                    store(key+' 96',combine(b64decode(whole,validate=True),blob))
                    store(key+' 128',combine(whole,base))
                    for sign in (-1,1):
                        value=bytes(alphabet[(alphabet.index(x)+sign*alphabet.index(y))%64] for x,y in zip(base,whole))
                        store(f'{key} mod64 {sign}',b64decode(value,validate=True))
    return dict(method='Hold the two 96-byte envelopes fixed. Compare each passage side in either word order with each envelope using XOR on the 80 raw ciphertext bytes, the 96 decoded bytes and the 128 Base64 characters, plus addition and subtraction of Base64 indices. Also take the prime positions and their complements, with or without the leading character. Use all resulting values as inputs to the same three gates.',
                direct_outputs=len(probes),direct_salted=sum(s for _,_,s in probes.values()),
                direct_fully_printable=sum(n==k for n,k,_ in probes.values()),
                **prior['verify_group'](inputs,targets))


def paired_words(targets):
    left,right=window[:24][::-1],window[24:]
    materials={}
    # Keep the 23 pairs between SOURCE and MIGHT in outward order.
    # Read each color separately, keeping both columns in play.
    for c in 'YB':
        pairs=[(x,y) for x,y,v in zip(left[1:],right[1:],mask) if v==c]
        for d,e,swap in product((1,-1),(1,-1),(False,True)):
            a,b=zip(*pairs)
            a,b=a[::d],b[::e]
            if swap:
                a,b=b,a
            tag=f'{c} {d} {e} {swap}'
            for path,seq in [('separate',a+b),('intertwined',[t for pair in zip(a,b) for t in pair])]:
                for sep in ('',' '):
                    materials[tag+path+sep]=sep.join(seq).encode()
            x,y=''.join(a).encode(),''.join(b).encode()
            if len(x)==len(y):
                materials[tag+' xor']=bytes(i^j for i,j in zip(x,y))
            for origin in [0,1]:
                for unit in ['word','letters']:
                    values=[sum(ord(t)-97+origin for t in l+r) if unit=='letters' else len(l+r)
                            for l,r in zip(a,b)]
                    label=f'{tag} {origin} {unit}'
                    materials[label+' sums']=''.join(map(str,values)).encode()
                    materials[label+' before']=''.join(words[pivot-1-n] for n in values).encode()
    # The first four yellow words form a candidate short instruction. Test
    # all prefixes rather than choosing a stopping point by readability.
    for side in (left,right):
        yellow=[v for v,c in zip(side[1:],mask) if c=='Y']
        for i in range(1,len(yellow)+1):
            seq=''.join(yellow[:i])
            materials['prefix '+seq]=seq.encode()
    return dict(method='For each color try the two columns joined, interleaved or XORed at equal length, in both directions. Test pair lengths and A0/A1 letter sums as literal numbers and backwards distances before SELECT. Include all joined yellow prefixes.',
                **prior['verify_group'](materials,targets))


def main():
    targets,controls=prior['envelopes']()
    raw,cipher=get_source()
    sources={'plain':plain.encode(),'caps':plain.upper().encode(),'cipher':cipher,'raw':raw}
    data=dict(date='2026-12-12',sources={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in
                    (SPEECH,LIST,HISTORY,HTML,PHASE2,KEYS,BASE,prior['BASE'],grid['PNG'],ROOT/'output/original-grid.js')},
              checks='Three earlier AES stages reopened. Each distinct answer in each group was tested using the SHA-256 lowercase hex password convention on all three original envelopes. For each answer test the SHA-256 scalar and also any direct 32-byte value, in both P2PKH forms against both published targets. Scalar-one controls run per group. Totals count group overlaps.',
              controls=controls,structure=evidence(),
              structure_only={k:dict(status='not-run',comparisons=0,reason='Word counts and matching lengths yield no key on their own.') for k in grid['TARGETS']},
              experiments=dict(words=word_forms(targets),byte_layouts=raw_layouts(sources,targets),
                               paired_sources=paired_sources(sources,targets),paired_words=paired_words(targets),
                               masks_and_sums=masks_and_sums(sources,targets),equal_length_controls=equal_masks(targets)))
    groups=data['experiments'].values()
    data['totals']=dict(password_attempts=sum(a['attempts'] for t in groups for a in t['AES'].values()),
                        fully_readable=sum(v['readable'] for t in groups for a in t['AES'].values() for v in a['valid_padding']),
                        direct_key_padding_tests=sum(r['distinct_keys'] for r in data['experiments']['byte_layouts']['direct'].values()),
                        address_results={addr:dict(comparisons=sum(t['address_results'][addr]['compressed']+t['address_results'][addr]['uncompressed'] for t in groups),
                                    matches=sum(len(t['address_results'][addr]['matches']) for t in groups)) for addr in grid['TARGETS']})
    Path(__file__).with_suffix('.json').write_text(json.dumps(data,indent=2)+'\n')
    print(data['totals'])


if __name__=='__main__':
    main()
