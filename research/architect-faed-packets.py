"""Reproduce the 67/24, reverse-order and KEY boundary checks, offline.
Run with Python 3.12, numpy, Pillow and cryptography. Uses both previous local audits.
"""
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
import json
import runpy

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE/'architect-last-occurrences.py'
prior = runpy.run_path(str(BASE))
ROOT, SPEECH, LIST, HISTORY, HTML = [prior[k] for k in ('ROOT','SPEECH','LIST','HISTORY','HTML')]
grid, words, book, packets, long, paint = [prior[k] for k in ('grid','WORDS','BOOK','PACKETS','LONG','PAINT')]
short = [p for p in packets if len(p['text'])==6]
vocab = list(dict.fromkeys(t for t in words if t in book))
back = list(dict.fromkeys(t for t in reversed(words) if t in book))
cut = words.index('select')
after = [t for t in words[cut+1:] if t in book]
left = [t for t in words[cut-(len(words)-cut-1):cut+1] if t in book]
ABC = 'abcdefghi'
assert [len(x) for x in (short,long,vocab,after,left)]==[67,24,67,24,24]
assert len(set(after))==21 and set(after)<=set(vocab)
assert sum(len(p['text']) for p in packets)==67*6+24*7==570


def cuts(text):
    """Count BIP39 occurrences on each side of every candidate anchor."""
    count = sum(x in book for x in text)
    prev = 0
    out=[]
    for i,x in enumerate(text):
        following=count-prev-(x in book)
        d=min(i,len(text)-i-1)
        if prev==24 or following==24 or x in {'or','key','select','ciphers','passwords','seven','sixteen'}:
            equal=[k for k in range(1,d+1) if text[i-k]==text[i+k]]
            out.append(dict(word=x,position=i+1,before=prev,after=following,words_after=len(text)-i-1,
                            pair_distances=equal,paired_words=[text[i+k] for k in equal]))
        prev+=x in book
    return dict(word_positions_scanned=len(text),
                after_24=[r['position'] for r in out if r['after']==24],
                before_24=[r['position'] for r in out if r['before']==24],
                selected_rows=out)


def history():
    changes=json.loads(HISTORY.read_text())['changes']
    flags=Counter()
    for switches in product([0,1],repeat=len(changes)):
        text=words[:]
        for c,bit in zip(changes,switches):
            if bit:
                k=len(c['current'])
                i,=[j for j in range(len(text)) if text[j:j+k]==c['current']]
                text[i:i+k]=c['committed']
        assert ''.join(text)==''.join(words)
        i,j=[n for n,x in enumerate(text) if x=='key']
        midslice=text[j-1-84:j-1]
        fit402=len(''.join(midslice))==402 and midslice[0]=='denial' and midslice[-1]=='actual'
        anchors=[n for n,x in enumerate(text) if x in ('key','be')]
        after_count=sum(x in book for x in text[text.index('select')+1:])
        distinct=len(set(text)&set(book))
        fit=distinct==67 and after_count==24
        gap=j-i==168
        ends=gap and text[i+147]=='be' and text[i+141]=='prime'
        common=len({n%7 for n in anchors})==1
        flags.update(dict(variants=1, counts_67_24=fit, width_equation_only=6*distinct+7*after_count==570,
                          key_gap_168=gap, prime_to_be_at_row21=ends, all_be_and_keys_on_same_column=common,
                          counts_plus_gap=fit and gap, counts_plus_gap_plus_row21=fit and ends,
                          counts_plus_gap_plus_row21_plus_all_be=fit and ends and common,
                          denial_actual_84_402=fit402, gap_plus_402=gap and fit402, counts_gap_and_402=fit and gap and fit402))
    return dict(method='All combinations of 11 recorded spacing changes. They preserve the same unspaced plaintext and are not independent random trials.',**flags)


def key_span():
    start,stop=[i+1 for i,t in enumerate(words) if t=='key']
    assert (start,stop)==(107,275)
    span=words[start:stop]
    assert len(span)==168
    rows=[]
    for i,r in enumerate(long):
        n=start+7*i+1
        block=span[7*i:7*i+7]
        pair=r['key']+r['text'][-1]
        rows.append(dict(row=i+1,word_start=n,word_end=n+6,words=block,
                         packet_position=r['pos'],packet=r['text'],pair=pair,match=block[-1]==pair,
                         forward=after[i],reverse=after[-i-1],right_rank=back.index(after[-i-1])+1))
    # Compare every possible translation of the same 168-word test.
    tests=[]
    for j in range(len(words)-168):
        aligned=[i+1 for i,r in enumerate(rows) if words[j+7*(i+1)]==r['pair']]
        tests.append(dict(starting_anchor=j+1,word=words[j],same_endpoints=words[j]==words[j+168],
                          matched_rows=aligned))
    phrase_pairs=[dict(start=i+1,phrase=words[i:i+2]) for i in range(len(words)-169)
                  if words[i:i+2]==words[i+168:i+170]]
    return dict(method='Exclude the first KEY and include the second. Keep words in speech order. Assign the 24 prime FAED packets in descending order. For each row compare DBBI letter plus seventh FAED letter with the final word.',
                key_words=[start,stop],private_key_occurrences=[[pos-1,pos] for pos in (start,stop)],
                BIP39_ordinal_pairs=[[sum(x in book for x in words[:pos-1]),sum(x in book for x in words[:pos])] for pos in (start,stop)],
                rows=rows,match_rows=[r['row'] for r in rows if r['match']],
                all_BE_positions=[i+1 for i,x in enumerate(words) if x=='be'],
                offsets_from_first_key_in_sevens=[(i+1-start)//7 for i,x in enumerate(words) if x=='be'],
                equal_word_gaps=[r for r in tests if r['same_endpoints']], repeated_bigrams_at_gap=phrase_pairs,
                other_two_letter_pairs_in_transcript=sorted(set(words)&{r['pair'] for r in rows}-{'be'}),
                translated_windows=len(tests), maximum_literal_matches=max(len(r['matched_rows']) for r in tests),
                position_warning='The location of packet 21 and the word BE were known beforehand. A match on that row cannot independently verify the other 23.')


def digits(x,n):
    assert 0<=x<9**n
    return ''.join(ABC[x//9**j%9] for j in reversed(range(n)))


def shape(v):
    return tuple(sorted(Counter(v).values()))


def common_shapes(source,expected):
    return sum((Counter(map(shape,source))&Counter(map(shape,expected))).values())


def capacity_tests():
    # The counts of repeated digits per packet cannot be changed by any
    # reordering, or by any bijective relabeling within the packet.
    short_reads=[]
    for occurrence in ('first','last'):
        d=[abs(cut-(words.index(t) if occurrence=='first' else len(words)-1-words[::-1].index(t))) for t in vocab]
        assert max(d)<=255
        for high in ('index','distance'):
            expected=[digits(book[t]*256+offset if high=='index' else offset*2048+book[t],6)
                      for t,offset in zip(vocab,d)]
            short_reads.append(dict(occurrence=occurrence,high=high,
                    max_by_shape=common_shapes([p['text'] for p in short],expected)))
    long_reads=[]
    for left_step,right_step,swap in product((1,-1),(1,-1),(False,True)):
        pairs=list(zip(left[::left_step],after[::right_step]))
        if swap:
            pairs=[(b,a) for a,b in pairs]
        expected=[digits(book[a]*2048+book[b],7) for a,b in pairs]
        long_reads.append(dict(left_step=left_step,right_step=right_step,swap=swap,
                    max_by_shape=common_shapes([p['text'] for p in long],expected),
                    all_distinct_required=[[a,b,s] for (a,b),s in zip(pairs,expected) if len(set(s))==7]))
    results=[]
    # Permit ANY pair of the 67, including repeated words. No truncation or wrapping.
    valid=np.zeros(2048,dtype=bool)
    valid[[book[w] for w in vocab]]=True
    lanes=np.asarray(list(permutations(range(7))))
    for field in ('text','diff'):
        data=grid['digits'](long,field)
        values=data[:,lanes].transpose(1,0,2) @ (9**np.arange(6,-1,-1))
        hi,lo=np.divmod(values,2048)
        counts=((hi<2048)&valid[hi.clip(max=2047)]&valid[lo]).sum(axis=1)
        results.append(dict(field=field,layouts=len(lanes),natural_order_out_of_range=int((hi[0]>=2048).sum()),
                            best_pair_count=int(counts.max()),full_matches=int((counts==24).sum())))
    assert common_shapes([p['text'] for p in long],[p['diff'][::-1] for p in reversed(long)])==24
    return dict(short_rule='Pack a zero-based 11-bit BIP39 index and the eight-bit absolute word distance from SELECT in six base-nine digits. Try first or last occurrence, either field first.',
                long_rule='Pack two zero-based BIP39 indices as a 22-bit number in seven base-nine digits. Pair the 24 BIP39 items through SELECT in its 77-word left window with the 24 after it. Test each side in either direction and either field first.',
                bound='Count matching digit multiplicities, even allowing arbitrary packet order, arbitrary letter positions and a separate bijective symbol substitution per packet. DBBI subtraction preserves this invariant.',
                short_cases=short_reads,long_cases=long_reads,
                long_all_distinct_observed=sum(len(set(p['text']))==7 for p in long),
                arbitrary_pair_rule='All 7! common lane orders, raw and DBBI-subtracted, allowing any two of the 67 dictionary words per row.',
                arbitrary_pair_results=results)


def dictionary_test():
    # Primary hypothesis: the same word keeps its six-letter code on re-use.
    # Alternative: a seven-letter record points to its vocabulary rank.
    cases=[]
    for name,v in [('first',vocab),('last encountered first',back),('alphabetical',sorted(vocab))]:
        for direction in (1,-1):
            order=v[::direction]
            for base in (0,1):
                labels=[f'{order.index(x)+base:07b}' for x in after]
                upper=grid['free_lanes'](long,labels)
                cases.append(dict(vocabulary=name,step=direction,base=base,
                                  best_per_bit=upper['max_per_bit'],max_bits=upper['max_total']))
    examples={}
    for t in ('will','result'):
        examples[t]=dict(short=short[-1-back.index(t)]['text'],long=[p['text'] for p,x in zip(long,after[::-1]) if x==t])
    return dict(rule='Assign short packets from the end of FAED to distinct BIP39 words in reverse encounter order. Assign long packets from the end to suffix occurrences from the end. Order-independent intersections below test the first six letters.',
                long_bodies_distinct=len({p['text'][:6] for p in long}),
                overlaps={field:len({p[field] for p in short}&{p[field][:6] for p in long}) for field in ('text','diff')},
                reverse_examples=examples,
                pointer_rule='Try seven bits as a rank in the 67-word list. Each bit can choose any one letter column, either packet direction, raw or residual and an arbitrary symbol-to-bit table learned from every target. The sum is an upper bound.',
                best_bits_of_168=max(c['max_bits'] for c in cases),cases=cases)


def key_grid_words(rows,targets):
    """Align the twenty-four seven-letter packets with 168 words, both ways."""
    readings={}
    before=words[:cut]
    def keep(tag,seq):
        for sep in ('',' '):
            readings[tag+repr(sep)]=sep.join(seq).encode()
        readings[tag+' initials']=''.join(x[0] for x in seq).encode()
        readings[tag+' finals']=''.join(x[-1] for x in seq).encode()
    keep('row 21',rows[20]['words'])
    keep('row 21 reversed',rows[20]['words'][::-1])
    keep('rows 21 to 24',sum((r['words'] for r in rows[20:]),[]))
    keep('from PRIME to SELECT',before[before.index('prime'):])
    available=[]
    fits=[]
    for step in (1,-1):
        for inner in (1,-1):
            order=[r['words'][::inner] for r in rows[::step]]
            flat=sum(order,[])
            label=f'rows {step} within {inner}'
            keep(label,flat)
            for i in range(7):
                keep(label+' column '+str(i+1),[r[i] for r in order])
            selected=[(j,ABC.index(r['packet'][-1])) for j,r in enumerate(rows) if r['pair'][0]=='b']
            assert sorted(k for j,k in selected)==list(range(7))
            keep(label+' seven b rows',[order[j][k] for j,k in selected])
            for field in ('text','diff'):
                glyphs=''.join(p[field] for p in long)
                valid=sum(ABC.index(c)<len(t) for c,t in zip(glyphs,flat))
                available.append(dict(order=label,field=field,valid=valid))
                for name,prop in [('BIP39',[t in book for t in flat]),('odd length',[len(t)%2 for t in flat])]:
                    maximum=grid['fitted'](glyphs,prop)
                    fits.append(dict(order=label,field=field,property=name,matched=maximum))
                for mask in ['abehi','beh']:
                    for flag in (True,False):
                        keep(f'{label} {field} {mask} {flag}',[x for x,c in zip(flat,glyphs) if (c in mask)==flag])
                    bits=''.join('1' if c in mask else '0' for c in glyphs)
                    readings[f'{field} {mask} bits']=prior['pack'](bits)
                for origin in (0,1):
                    sums=[sum(ABC.index(c)+origin for c in p[field]) for p in long]
                    keep(f'{label} {field} sums {origin}',[r[v%7] for r,v in zip(order,sums)])
    return dict(method='Test literal row 21, the last four rows, seven columns, b-key row selectors a-g, regular flags and packet sums modulo seven. Reverse rows or words independently. Separately test direct within-word indexing and how well any single A-I bit map predicts dictionary membership or length parity across the 168 words.',
                valid_index_bounds=available, max_direct_indices=max(r['valid'] for r in available),
                best_by_property={name:max(t['matched'] for t in fits if t['property']==name) for name in ['BIP39','odd length']},
                **prior['verify_group'](readings,targets))


def rank_and_mirror(targets):
    """Use the two packet sizes as a dictionary and a list of references."""
    materials={}
    checksum={}
    def pack_order(label,seq):
        assert len(seq)==24
        packed=prior['pack'](''.join(f'{book[t]:011b}' for t in seq))
        materials[label+' packed']=packed
        materials[label+' head']=packed[:32]
        materials[label+' tail']=packed[-32:]
        materials[label+' words']=''.join(seq).encode()
        materials[label+' spaced']=' '.join(seq).encode()
        checksum[label]=sha256(packed[:32]).digest()[0]==packed[-1]
    # The first KEY is independently bounded by 24 dictionary occurrences on
    # its left. Compare both ends of the speech, and both sides of SELECT.
    first=[w for w in words[:words.index('key')] if w in book]
    for name,half in [('first 24',first),('left through SELECT',left)]:
        for d in (1,-1):
            pack_order(f'{name} {d}',half[::d])
            for other in (1,-1):
                for flag in 'BY':
                    pack_order(f'{name} {d} against suffix {other} keep left {flag}',
                               [u if c==flag else v for u,v,c in zip(half[::d],after[::other],paint)])
    for d in (1,-1):
        pack_order(f'suffix {d}',after[::d])
    # Align a long packet with the six-letter packet of the same word.
    # This is conditional on the word labels, not an independent decoding.
    for name,labels,records in [('forward',vocab,short),('backward',back,short[::-1])]:
        by_name=dict(zip(labels,records))
        for d in (-1,1):
            aligned=[by_name[t] for t in after[::d]]
            for field in ('text','diff'):
                x=grid['digits'](long,field)
                y=grid['digits'](aligned,field)
                prefix=f'{name} {d} {field}'
                for arrangement,b in [('same',y),('mirrored',y[:,::-1])]:
                    tag=prefix+' '+arrangement
                    matrix=np.hstack([x,b])
                    for origin in (0,1):
                        for axis in (0,1):
                            v=(matrix+origin).sum(axis=axis).tolist()
                            materials[f'{tag} sums {origin} {axis}']=bytes(v)
                            materials[f'{tag} sums {origin} {axis} digits']=''.join(map(str,v)).encode()
                            materials[f'{tag} sums {origin} {axis} words']=''.join(words[cut-max(1,k)] for k in v).encode()
                    for method,z in [('minus',(x[:,:6]-b)%9),('plus',(x[:,:6]+b)%9)]:
                        bits=np.isin(z,[0,1,4,7,8])
                        materials[tag+method+' bits']=np.packbits(bits).tobytes()
                        materials[tag+method+' letters']=bytes(97+int(v) for v in z.flat)
    # A primary literal interpretation of matrixsumlist as a sorting key for
    # the 67 entries. Stable ordering breaks ties by source order.
    for name,labels,records in [('forward',vocab,short),('backward',back,short[::-1])]:
        for field in ('text','diff'):
            table={w:sum(ABC.index(c) for c in p[field]) for w,p in zip(labels,records)}
            for d in (1,-1):
                for direction in (1,-1):
                    pack_order(f'sorted {name} {field} {d} {direction}',sorted(after[::d],key=lambda t:direction*table[t]))
    return dict(method='For 24-word sequences, test packed 11-bit indices, first/last 32 bytes and joined/spaced words. Try both reading directions, FAED colors choosing between sides, and stable ordering by short-packet sums. Also join each long record to the short record of the same word, test 13-column matrix sums as bytes, decimal strings and backwards word distances from SELECT (zero treated as one), and plus/minus mod 9 on the two six-letter bodies. These are exploratory operations.',
                orders_tested=len(checksum),checksum_passes=[k for k,v in checksum.items() if v],
                **prior['verify_group'](materials,targets))


def anchor_answers(targets):
    inputs={}
    locations=[]
    for i,x in enumerate(words):
        if x not in ('key','select','from','or','ciphers','sixteen','seven','passwords') or (x=='from' and i!=cut+1):
            continue
        locations.append([i+1,x])
        for side,seq in [('forward',words[:i]),('reverse',words[i+1:][::-1])]:
            for mode,available in [('speech',seq),('BIP39',[t for t in seq if t in book])]:
                for n in (1,3,7,16,23,24,len(available)):
                    if n<=0 or n>len(available):
                        continue
                    for sep in ('',' '):
                        inputs[f'{i+1} {side} {mode} {n} {sep!r}']=sep.join(available[-n:]).encode()
    return dict(method='Take words immediately before each named anchor, reading the speech in normal or reverse word order. Also filter for BIP39 first. Use the last 1, 3, 7, 16, 23, 24 or all available words, with and without spaces.',
                locations=locations,**prior['verify_group'](inputs,targets))


def poster_alignment(targets):
    # Step one is the word immediately after the first KEY. Use the actual
    # spiral from the PNG, including the near-white value distinct from zero.
    _,tape,bits=grid['poster']()
    start,end=[i for i,t in enumerate(words) if t=='key']
    star=tape.index('X')+1
    marker=next(i for i,c in enumerate(tape,1) if i>=star and c in 'BY')
    assert (star,marker,end-start)==(164,168,168)
    window=words[start+1:start+197]
    phrase=window[star-1:marker]
    assert phrase==['find','the','actual','private','key']
    text=''.join(phrase)
    assert len(text)==book['actual']==23
    # Account for the fact that KEY as an endpoint supplies the final word.
    placements=[]
    for j in range(len(words)-marker):
        test=words[j+star:j+marker+1]
        if words[j]==test[-1] or test[0]=='find':
            placements.append(dict(anchor=j+1,word=words[j],span=test,equal_ends=words[j]==test[-1]))
    directions={}
    for label,idx,step in [('after first KEY',start+1,1),('including first KEY',start,1),
                           ('before second KEY backwards',end-1,-1),('including second KEY backwards',end,-1)]:
        directions[label]=[words[idx+(i-1)*step] for i in range(star,marker+1)]
    inputs={}
    def read(label,seq):
        for direction in (1,-1):
            seq1=seq[::direction]
            for name,t in [('joined',''.join(seq1)),('spaced',' '.join(seq1)),
                           ('initials',''.join(w[0] for w in seq1)),('finals',''.join(w[-1] for w in seq1))]:
                inputs[f'{label} {name} {direction}']=t.encode()
    for a,b in [(161,168),(164,168),(165,168),(164,192),(169,192),(165,196),(164,195),
                (169,176),(177,184),(185,192),(169,196),(164,196)]:
        seq=window[a-1:b]
        read(f'{a}-{b}',seq)
        if len(seq)==32:
            inputs[f'lengths {a}']=bytes(map(len,seq))
            for base in (0,1):
                for which in (0,-1):
                    inputs[f'letters {a} {base} {which}']=bytes(ord(w[which])-97+base for w in seq)
    for name,value in [('from FIND',''.join(window[star-1:])),('through KEY',''.join(window[:marker]))]:
        inputs[name]=(value[:32] if name=='from FIND' else value[-32:]).encode()
    for c in 'BY':
        read('markers '+c,[x for x,v in zip(window,tape) if v==c])
        read('tail masked '+c,[x for x,v in zip(window[168:192],paint) if v==c])
        read('tail reversed '+c,[x for x,v in zip(window[168:192],paint[::-1]) if v==c])
        for rule,mask in prior['RULE']['parses'].items():
            inputs[f'phrase {c} {rule}']=''.join(x for x,m in zip(text,mask) if m==c).encode()
    read('all painted',[x for x,v in zip(window,tape) if v in 'BY'])
    for c in '01':
        read('byte 21 bit '+c,[x for x,v in zip(window[160:168],bits[160:168]) if v==c])
    tail=''.join('Y' if w in book else 'B' for w in window[168:192])
    return dict(method='Map each spiral step to one word after KEY at 107. Step 164 is the near-white tile. The end of byte 21 is step 168. Check the phrase and adjacent rows, markers, DBBI letter selections from the 23-letter phrase, the next 32 words as initials, finals and lengths, two adjacent 32-letter slices, and complements by marker or bit.',
                flag_step=star,byte_end_step=marker,phrase=phrase,letters=len(text),actual_BIP39_index=book['actual'],
                directions=directions,cases_with_equal_ends_or_find=placements,
                byte21=[dict(step=i,position=start+1+i,word=window[i-1],tile=tape[i-1]) for i in range(161,169)],
                after_FLAG=window[164:],remaining_after_marker_to_192=window[168:192],
                tail_BIP39_as_yellow=tail,tail_fit_forward=grid['score'](tail,paint),tail_fit_reversed=grid['score'](tail[::-1],paint),
                caution='The word KEY is fixed by the endpoint. The last five words depend on where that endpoint falls in the existing phrase. The two factorizations of 168 are the same length observation.',
                **prior['verify_group'](inputs,targets))


def halves(targets):
    a,b=[i for i,t in enumerate(words) if t=='private']
    first,second=words[a:a+84],words[a+84:b]
    text=''.join(second)
    assert len(text)==402 and second[0]=='denial' and second[-1]=='actual'
    assert len(first)==len(second)==84
    windows=[]
    for j in range(len(words)-83):
        segment=words[j:j+84]
        chars=len(''.join(segment))
        ends=[book.get(t,-1) for t in (segment[0],segment[-1])]
        if chars==402 or all(grid['prime'](q) for q in ends):
            windows.append(dict(start=j+1,end=j+84,letters=chars,first=segment[0],last=segment[-1],indices=ends))
    def summary(v):
        return dict(first=v[0],last=v[-1],length=len(''.join(v)),bip_count=sum(x in book for x in v))
    aligned=[]
    inputs={}
    def save(name,t):
        inputs[name]=t.encode()
    for orientation in (1,-1):
        lhs,rhs=first[::orientation],second[::orientation]
        for label,seq in [('first',lhs),('second',rhs)]:
            for sep in ('',' '):
                save(f'{label} {orientation} {sep!r}',sep.join(seq))
        for reflected in (1,-1):
            choices=[(x,y) for i,(x,y) in enumerate(zip(lhs,rhs[::reflected]),1) if grid['prime'](i)]
            for k,colors in prior['RULE']['parses'].items():
                for blue in 'BY':
                    pick=[x if c==blue else y for (x,y),c in zip(choices,colors)]
                    tag=f'{orientation} {reflected} {k} {blue}'
                    save(tag+' joined',''.join(pick))
                    save(tag+' initials',''.join(t[0] for t in pick))
                    save(tag+' finals',''.join(t[-1] for t in pick))
    chunks=[text[i:i+6] for i in range(0,len(text),6)]
    for field,direction,inside in product(('text','diff'),(1,-1),(1,-1)):
        code=''.join(p[field][::inside] for p in short[::direction])
        tag=f'{field} {direction} {inside}'
        best=grid['fitted'](text,code)
        aligned.append(dict(order=tag,consistent_letters=best))
        for mask in ['abehi','beh']:
            for flag in (True,False):
                save(f'{tag} {mask} {flag}',''.join(t for t,x in zip(text,code) if (x in mask)==flag))
        for sign in (-1,1):
            save(f'{tag} shift {sign}',''.join(chr(97+(ord(c)-97+sign*ABC.index(s))%26) for c,s in zip(text,code)))
        # Apply the same 570-letter mask to a mixed alignment. Keep the two
        # starting conventions explicit, since one uses PRIVATE and one KEY.
        for start in [a,a+2]:
            for side in [0,-1]:
                body=iter(chunks)
                tails=iter([''.join(w[side] for w in words[j:j+7]) for j in range(start,start+168,7)])
                blocks=[(p,next(tails) if len(p['text'])==7 else next(body)) for p in packets[::direction]]
                assert sum(len(t) for _,t in blocks)==570
                for flag in (True,False):
                    save(f'{tag} {start} {side} {flag}',''.join(t for p,s in blocks for x,t in zip(p[field][::inside],s)
                                                            if (x in 'abehi')==flag))
    return dict(method='Start on the first PRIVATE, exclude the second PRIVATE, then bisect at 84 words. Test both parts, a color selection between the halves at the 23 prime positions, mirror and middle-column masks, and letter shifts. Mixed masks align 67 six-letter chunks and 24 sets of word initials or finals with their respective packets, from PRIVATE or just after KEY.',
                first=summary(first),second=summary(second),word_positions=[a+1,a+84,a+85,b],
                scope_84_windows=len(words)-83,windows_with_402_letters_or_two_zero_based_prime_endpoints=windows,
                same_mirrored_words=sum(u==v for u,v in zip(first,second[::-1])),
                comparison='The PRIVATE window is words 106-273. The poster window is words 108-275. They overlap. 402 counts letters and 168 counts words.',
                simple_map_rule='One fixed mapping from each plaintext letter to an A-I symbol, fitted to all 402 letters. Try both orientations of packets and letters, raw and DBBI-subtracted.',
                best_simple_map=max(t['consistent_letters'] for t in aligned),simple_maps=aligned,
                **prior['verify_group'](inputs,targets))


def main():
    targets,controls=prior['envelopes']()
    key=key_span()
    assert words[-3:][::-1]==['o','bella','ciao']
    values=dict(date='2026-12-12',sources={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in
                    (HTML,SPEECH,LIST,HISTORY,BASE,prior['BASE'],prior['PHASE2'],prior['KEYS'])},
                scope='Does the 67 by six plus 24 by seven split carry the Architect words? Test the reversed sign-off, the SELECT mirror, and other possible choice boundaries.',
                counts=dict(letters=570,short_letters=len(short)*6,long_letters=len(long)*7,distinct_BIP=len(vocab),
                            after_select_occurrences=len(after),after_select_types=len(set(after)),
                            first_appearances_after_select=len(set(after)-set(words[:cut+1])),
                            reverse_end=words[-3:][::-1],forward_vocab=vocab,backward_vocab=back),
                boundaries=cuts(words),key_span=key,spacing=history(),
                rank_test=dictionary_test(),packing=capacity_tests(),
                reversed_seven='SEVEN is the fourth BIP39 occurrence after SELECT. Seven is the fourth prime. Both are 21st when both 24-item lists reverse. This pairing cannot resolve direction.',
                checks=dict(method='Run the previous three solved AES controls. For each distinct answer in each group attempt each of the three puzzle envelopes using SHA-256 hex as the password and AES-256-CBC with SHA-256 EVP. Test SHA-256 of every answer and 32-byte answers directly in both P2PKH forms against both published targets. Counts can overlap across groups.',
                    solved_stage_sha256=controls,structural={a:dict(status='not-run',comparisons=0,reason='Spacing, bit bounds and word counts alone provide no new key material.') for a in prior['grid']['TARGETS']},
                    key_layout=key_grid_words(key['rows'],targets),poster=poster_alignment(targets),halves=halves(targets),mirror_dictionary=rank_and_mirror(targets),
                    alternate_choices=anchor_answers(targets)))
    Path(__file__).with_suffix('.json').write_text(json.dumps(values,indent=2)+'\n')
    print(values['boundaries'])
    for family in ['key_layout','mirror_dictionary','alternate_choices','poster','halves']:
        print(family,{k:v for k,v in values['checks'][family].items() if k not in ('method','valid_index_bounds')})


if __name__=='__main__':
    main()
