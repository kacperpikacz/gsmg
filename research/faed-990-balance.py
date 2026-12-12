"""Reproduce the two color masks and audit the retrospective 990/990 observation.
Run from the project root using Python 3. No external packages or network.
"""
from collections import Counter
from itertools import permutations, accumulate
from math import gcd, factorial, prod, sqrt
from pathlib import Path
import hashlib
import json
import random
import re

source = Path('src/secondary-path/phase.html')
speech = Path('src/primary-path/phase3/assets/architect_word_message.txt')
prior = Path('research/faed-502-architect-sums.json')
archive = Path('research/author-telegram/sowut_messages.json')
previous = json.loads(prior.read_text())
raw = re.search(r'<textarea[^>]*>(.*?)</textarea>', source.read_text(), re.S)[1]
s = ''.join(raw.split())
p = s.index('faed')
assert p == 195
dbbi = s[:91]
faed = s[p:s.index('z', p)]
assert len(faed) == 570
digest = lambda b: hashlib.sha256(b).hexdigest()
primes = [n for n in range(2, 95) if all(n % k for k in range(2, n))]
taps = {6*k for k in primes[1:]} | {6*k+1 for k in primes[:-1]}
packets = []
extras = set()
keys = []
digit = lambda c: ord(c)-97
for i, c in enumerate(dbbi, 1):
    start = len(keys)
    keys.extend([digit(c)] * 6)
    if i in primes:
        extras.add(len(keys))
        keys.append(digit(c))
    packets.append([j for j in range(start, start+6) if j not in taps])
mask = extras | taps
assert sorted(j+1 for j in mask) == previous['zeroCheck']['excluded_faed_sites_1based']
sites = sum(packets, [])
assert len(sites) == 502 and digest(''.join(faed[i] for i in sites).encode()) == previous['input']['sha256']
rank = {j: i for i, j in enumerate(sites)}
val = [(digit(c)-k) % 9 for c, k in zip(faed, keys)]
def pair(seq):
    return [sum(seq[::2]), sum(seq[1::2])]
obs = {}
for name, removed in [('neither', set()), ('poster', extras), ('fixed', taps), ('both',mask)]:
    obs[name] = dict(compact=pair([v for j,v in enumerate(val) if j not in removed]),
                     in_place=pair([v if j not in removed else 0 for j,v in enumerate(val)]))
assert obs['both'] == dict(compact=[990,990],in_place=[958,1022])
words = speech.read_text().split()
before = words[:words.index('select')]
edges = set(accumulate(map(len,before))) | {0}
assert ''.join(before)[479:511] == 'privatekeyyouveearneditbutplease'

# Exact conditional distribution. Each packet preserves its own multiset of
# unused letters. Odd slots are even indices in zero-based Python arrays.
# For 90 packets, in-place and compact odd slots coincide or are complements.
# This lets us convolve the two one-dimensional distributions separately.
def convolve(a,b):
    out = Counter()
    for x,n in a.items():
        for y,m in b.items():
            out[x+y] += n*m
    return out
same = Counter({0:1})
flip = Counter({0:1})
flip_total = 0
mixed = Counter({(0,0):1})
mixed_ids = []
marginal = Counter({0:1})
place = Counter({0:1})
for idx, row in enumerate(packets,1):
    counts = Counter((sum(val[j] for i,j in zip(row,order) if rank[i]%2==0),
                      sum(val[j] for i,j in zip(row,order) if i%2==0))
                     for order in permutations(row))
    assert sum(counts.values()) == factorial(len(row))
    common = gcd(*counts.values())
    counts = Counter({z:v//common for z,v in counts.items()})
    a,b = Counter(), Counter()
    for (x,y),n in counts.items():
        a[x]+=n
        b[y]+=n
    marginal = convolve(marginal,a)
    place = convolve(place,b)
    if all(rank[j]%2 == j%2 for j in row):
        same = convolve(same,a)
    elif all(rank[j]%2 != j%2 for j in row):
        flip = convolve(flip,a)
        flip_total += sum(val[j] for j in row)
    else:
        mixed_ids.append(idx)
        updated = Counter()
        for (x,y),n in mixed.items():
            for (u,v),m in counts.items():
                updated[x+u,y+v] += n*m
        mixed = updated
ways = prod(sum(t.values()) for t in (same,flip,mixed))
assert ways == sum(marginal.values()) == sum(place.values())
given_tie = Counter()
for (x,y),n in mixed.items():
    for left, m in same.items():
        right = 990-left-x
        given_tie[left+flip_total-right+y] += n*m*flip[right]
assert sum(given_tie.values()) == marginal[990]
def prob(n,d=ways):
    g=gcd(n,d)
    return dict(numerator=str(n//g), denominator=str(d//g), frequency=n/d)
def complete_words(z):
    return z%2==0 and z<990 and z//2 in edges and (1980-z)//2 in edges
joint = given_tie[958]
exact = dict(
    null='Independently permute the retained letters within each of the 91 original variable-length packets. All 68 color inputs remain fixed. The sum is always 1980. Any compact tie must be 990 each.',
    method='Count all indexed permutations within each packet. Convolve their distributions of odd-position sums using integers. Compute the joint distribution conditional on a compact tie by separating packets that preserve, invert, or mix the two parities.',
    mixed_packet_ids=mixed_ids,
    compact_tie=prob(marginal[990]), in_place_observed_order=prob(place[958]),
    compact_tie_and_observed_in_place=prob(joint),
    given_compact_tie=dict(
        exact_observed_in_place_order=prob(joint,marginal[990]),
        either_order_32_letters_after_halving=prob(joint+given_tie[1022],marginal[990]),
        any_forward_nonempty_whole_words_after_exact_halving=prob(sum(n for z,n in given_tie.items() if complete_words(z)),marginal[990]),
        possible_forward_whole_word_windows=[(z//2,(1980-z)//2) for z,n in sorted(given_tie.items()) if n and complete_words(z)]),
    caution='The in-place values, halving, and reference text were selected retrospectively. Their exact joint frequency is descriptive only. No global author-intent probability follows.')
# Re-run the ten earlier scoring/split checks and the uniqueness comparison.
# Each slot of a Python bigint holds a signed difference biased by 8192.
# Even with all 502 terms at 9 the bias prevents carries across 16-bit slots.
score_names=list(previous['balanceAnalysis']['sums'])
key=list(map(digit,dbbi))
orientations=[k[r:]+k[:r] for k in (key,key[::-1]) for r in range(91)]
assert len({tuple(k) for k in orientations}) == 182
def pack(values):
    return sum(int(x) << (16*i) for i,x in enumerate(values))
def deltas(idx,row,order):
    signs=[1-2*(rank[i]%2) for i in row]
    halves=[1 if rank[i]<251 else -1 for i in row]
    vals=[digit(faed[i]) for i in order]
    scores=[[x+1 for x in vals],vals,[val[i] for i in order],
            [int(faed[i] in 'beh') for i in order],[int(faed[i] in 'abehi') for i in order]]
    totals=[sum(u*v for u,v in zip(z,sign)) for z in scores for sign in (signs,halves)]
    alt=[sum(((x-k)%9)*y for x,y in zip(vals,signs)) for k in range(9)]
    return pack(totals+[alt[k[idx]] for k in orientations])
size=192
offset=pack([8192]*size)
def unpack(v):
    return (v+offset).to_bytes(2*size,'little').decode('utf-16-le')
zero=chr(8192)
observed=unpack(sum(deltas(i,row,row) for i,row in enumerate(packets)))
ref=[a-b for v in previous['balanceAnalysis']['sums'].values() for a,b in v.values()]
assert [ord(ch)-8192 for ch in observed[:10]]==ref
assert observed[10]==zero and zero not in observed[11:]
# Assignments to the three possible groups (parity and half). Collapse
# identical assignments, preserving multiplicities for unbiased sampling.
pool=[]
for i,row in enumerate(packets):
    def signature(order):
        return tuple((rank[j]%2,rank[j]//251) for j in order)
    assignments={}
    for order in permutations(row):
        # Record which positions receive each source digit.
        sig=signature([row[order.index(j)] for j in row])
        if sig not in assignments:
            assignments[sig]=deltas(i,row,order)
    pool.append(list(assignments.values()))
seed=990502
rng=random.Random(seed)
draws=200000
tally=Counter()
for _ in range(draws):
    x=unpack(sum(rng.choice(opts) for opts in pool))
    assert x[4]==x[10]
    fixed=x[4]==zero
    tally['specified_tie']+=fixed
    tally['tie_any_of_original_ten']+=zero in x[:10]
    tally['tie_any_arithmetic']+=zero in x[:6]
    tally['any_of_182_alignments_tied']+=zero in x[10:]
    tally['only_original_alignment_tied']+=fixed and zero not in x[11:]
def sim(n,d):
    f=n/d
    return dict(events=n,trials=d,frequency=f,monte_carlo_standard_error=sqrt(f*(1-f)/d))
controls={k:sim(v,draws) for k,v in tally.items()}
controls['unique_given_original_tied']=sim(tally['only_original_alignment_tied'],tally['specified_tie'])
assert abs(controls['specified_tie']['frequency']-exact['compact_tie']['frequency']) < .0015
# Second null: reassign all 502 raw letters to the 502 free sites. The
# DBBI key at the destination stays fixed. The total is now free to vary.
def unrestricted(count):
    rng=random.Random(502990)
    original=[digit(faed[i]) for i in sites]
    digits=original[:]
    key_at=[keys[i] for i in sites]
    names=['compact_tie','compact_990_each','any_arithmetic','any_of_ten','in_place_958_1022','joint_exact']
    out=dict.fromkeys(names,0)
    def splits(v):
        total=sum(v)
        return total==2*sum(v[::2]) or total==2*sum(v[:251])
    for _ in range(count):
        rng.shuffle(digits)
        residual=[(x-k)%9 for x,k in zip(digits,key_at)]
        a,b=pair(residual)
        raw_a,raw_b=pair(digits)
        # A constant 1 per term changes neither difference. The five-symbol
        # mask has odd total, so it can never tie in either split.
        arith=(a==b or a+b==2*sum(residual[:251]) or raw_a==raw_b or
               raw_a+raw_b==2*sum(digits[:251]))
        out['compact_tie']+=a==b
        out['compact_990_each']+=a==b==990
        out['any_arithmetic']+=arith
        out['any_of_ten']+=arith or splits([x%3==1 for x in digits])
        if a+b==1980 and sum(x for j,x in zip(sites,residual) if j%2==0)==958:
            out['in_place_958_1022']+=1
            out['joint_exact']+=a==b
    return {k:sim(v,count) for k,v in out.items()}
assert sum(faed[j] in 'abehi' for j in sites)%2==1
free=unrestricted(100000)
messages=json.loads(archive.read_text())
bits=''.join(re.findall('[01]{8}',next(m['text'] for m in messages if m['id']==8446)))[::-1]
hint=''.join(chr(int(bits[i:i+8],2)) for i in range(0,len(bits),8))
assert 'yinyang' in hint
addresses=['1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe','17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa']
report=dict(
    date='2026-12-12',sources={str(f):digest(f.read_bytes()) for f in (source,speech,prior,archive)},
    question='How surprising is a compact odd/even tie for FAED minus DBBI modulo 9?',
    hints=dict(messages=len(messages),ids=[8000,8446,39224,3923],decoded_8446=hint,
               numeric_mentions=[m['id'] for m in messages if re.search(r'\b(990|1980|502|251)\b',m['text'] or '')],
               scope='Local author messages only, excluding quoted replies. The references to primes, zeroing, matrixsumlist and yinyang do not specify this split or a target of 990.'),
    mask_sensitivity=obs,exact=exact,
    simulation=dict(seed=seed,method='Independent uniform shuffles within packets as above, sampling the distinct equally likely assignments to parity and half. The same draw evaluates all tests. Ten checks use the five earlier scoring rules on both alternating positions and contiguous halves. Alignment comparison holds packet boundaries and masks fixed across all 91 rotations and 91 reversed rotations of DBBI.',
                    prior_scores=score_names,observed_differences=ref,controls=controls,
                    caveat='The ten checks are dependent. This is a local family, not a reconstruction of every hypothesis ever examined. Other key rotations need not preserve the colors. Uniqueness given the native tie is the relevant check for added evidence.'),
    alternative_null=dict(seed=502990,method='Uniformly shuffle all 502 raw letters across the retained positions, keeping both color models fixed. Recompute the modulo-9 differences at destination packets. The overall sum may change. The exact value of 990 was not a predeclared target.',controls=free),
    address_results={a:dict(status='not-run',comparisons=0,reason='Statistical controls only. No candidate private keys or passwords derived in this test.') for a in addresses},
    prior_verification_file=str(prior),conclusion='The balance is real but exploratory. Treat it as a weak clue until it predicts an independent fact.')
Path('research/faed-990-balance.json').write_text(json.dumps(report,indent=2)+chr(10))
print(json.dumps([controls,free],indent=2))
