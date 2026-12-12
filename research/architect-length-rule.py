"""One fixed bit per word length, in the authentic order before SELECT.
Local puzzle only. Requires Python 3.12, numpy, Pillow and cryptography.
"""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import runpy
from cryptography.hazmat.primitives.asymmetric import ec

HERE=Path(__file__).resolve().parent
BASE=HERE/'architect-select-from.py'
src=runpy.run_path(str(BASE))
prior=src['prior']
prime=src['prime']
words=src['words'][:src['pivot']-1]
lengths=list(map(len,words))
assert len(words)==256 and set(lengths)==set(range(1,14))
observed=tuple(n for n in range(1,14) if prime(n))


def packed(ones):
    bits=''.join('1' if n in ones else '0' for n in lengths)
    return prior['pack'](bits)


def verify(group, targets):
    results={name:dict(attempts=0,padding=Counter(),readable=[]) for name in targets}
    out_of_range=[]
    keys={}
    for label,value in group.items():
        keys[label+' SHA256']=sha256(value).digest()
        if len(value)==32:
            if 0<int.from_bytes(value,'big')<ec.SECP256K1().group_order:
                keys[label+' raw']=value
            else:
                out_of_range.append(label)
        for name,blob in targets.items():
            clear=prior['decode'](blob,value)
            a=results[name]
            a['attempts']+=1
            if clear is not None:
                a['padding'][16-len(clear)%16]+=1
                if sum(t in (9,10,13) or 32<=t<127 for t in clear)>=.8*len(clear):
                    a['readable'].append(label)
    return dict(answers=len(group),raw_out_of_range=out_of_range,AES=results,**prior['grid']['verify'](keys))


def main():
    src['get_source']()
    targets,controls=prior['envelopes']()
    # Enumerate functions of length, not permutations of the speech or alphabet.
    binary={}
    for mask in range(1,2**13-1):
        chosen=tuple(i+1 for i in range(13) if mask>>i&1)
        binary[str(chosen)]=packed(chosen)
    assert len(set(binary.values()))==8190
    assert packed(observed)==int(''.join(str(int(prime(n))) for n in lengths),2).to_bytes(32,'big')
    grid=[lengths[i:i+16] for i in range(0,256,16)]
    matrices={'lengths':grid,'prime flag':[[int(prime(x)) for x in row] for row in grid]}
    sums={}
    for name,matrix in matrices.items():
        rows=bytes(map(sum,matrix))
        cols=bytes(map(sum,zip(*matrix)))
        sums[name+' rows then columns']=rows+cols
        sums[name+' columns then rows']=cols+rows
    groups={
        'prime_lengths':{'prime lengths':packed(observed),'other lengths':packed(set(lengths)-set(observed))},
        'remaining_length_rules':{k:v for k,v in binary.items() if k not in {str(observed),str(tuple(sorted(set(lengths)-set(observed))))}},
        'binary_text':{k:format(int.from_bytes(v,'big'),'0256b').encode() for k,v in binary.items()},
        'row_and_column_sums':sums,
    }
    out=dict(date='2026-12-12',hypothesis='Give each of the 256 words before SELECT one bit using only its length. Retain the original word order and read each byte most significant bit first.',
             controls=controls,source_sha256=sha256(src['text'].encode()).hexdigest(),
             word_counts_by_length=dict(sorted(Counter(lengths).items())),prime_lengths=observed,
             prime_words=sum(n in observed for n in lengths),
             method='Test prime length and its complement first, then all other nonconstant maps. Each valid 32-byte scalar was checked directly. Every answer was checked via SHA-256, including the corresponding ASCII bit strings. Raw values outside the curve range are recorded separately. The two constant rules are excluded. The separate 16x16 test concatenates row and column sums, with each sum one byte. Every answer follows the solved AES convention on three puzzle messages. Flag any output with at least 80% printable bytes. The imported verifier also checks both forms of scalar one on each call.',
             matrix_sums={k:list(v) for k,v in sums.items()},checks={})
    for key,group in groups.items():
        r=verify(group,targets)
        out['checks'][key]=r
        print(key,r['address_results'],r['raw_out_of_range'],r['AES'],flush=True)
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
