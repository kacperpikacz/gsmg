"""Reproduce the FAED grid and Architect comparisons locally. Python 3.12, numpy, Pillow, cryptography."""
import json
import re
from collections import Counter
from hashlib import new, sha256
from itertools import combinations, permutations
from math import comb, isqrt
from pathlib import Path

import numpy as np
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PNG = ROOT / 'src/primary-path/phase0/puzzle.png'
HTML = ROOT / 'src/secondary-path/phase.html'
SPEECH = ROOT / 'src/primary-path/phase3/assets/architect_word_message.txt'
LIST = ROOT / 'src/assets/bip39-english.txt'
HISTORY = ROOT / 'research/architect-historical-spacing.json'
PHASE1 = ROOT / 'src/primary-path/phase1/README.md'
ABC = 'abcdefghi'
TARGETS = ['1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe', '17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa']
TRIALS, SEED = 10000, 20261212


def prime(n):
    return n >= 2 and all(n % d for d in range(2, isqrt(n) + 1))


def load_packets():
    area = re.search(r'<textarea[^>]*>(.*?)</textarea>', HTML.read_text(), re.S)[1]
    raw = ''.join(area.split()).split('z')[0]
    m = max(re.finditer('[ab]+', raw), key=lambda x: len(x[0]))
    assert int(m[0].translate(str.maketrans('ab', '01')), 2).to_bytes(13, 'big') == b'matrixsumlist'
    dbbi, faed = raw[:m.start()], raw[m.end():]
    assert (len(dbbi), len(faed)) == (91, 570)
    offset, packets = 0, []
    for pos, k in enumerate(dbbi, 1):
        end = offset + 6 + prime(pos)
        text = faed[offset:end]
        diff = ''.join(ABC[(ABC.index(c) - ABC.index(k)) % 9] for c in text)
        packets.append(dict(pos=pos, start=offset+1, key=k, text=text, diff=diff))
        offset = end
    assert offset == 570
    return packets


def spiral():
    grid = np.arange(196).reshape(14, 14)
    out = []
    while grid.size:
        out.extend(grid[:, 0].tolist())
        grid = np.rot90(grid[:, 1:], -1)
    assert sorted(out) == list(range(196))
    return out


def poster():
    colors = {(255, 255, 255): '0', (0, 0, 0): '1', (63, 72, 204): 'B',
              (255, 242, 0): 'Y', (254, 254, 254): 'X'}
    with Image.open(PNG) as im:
        rgb = im.convert('RGB')
    # One center pixel is on the rabbit. Use the dominant paint of each tile.
    def paint(x, y):
        tile = rgb.crop((x, y, min(x+75, rgb.width), y+75))
        count, color = max(tile.getcolors())
        assert count > tile.width * tile.height / 2
        return colors[color]
    image = ''.join(paint(75*x, 75*y) for y in range(14) for x in range(14))
    centers = ''.join(colors[rgb.getpixel((37+75*x, 37+75*y))] for y in range(14) for x in range(14))
    assert [i for i, j in enumerate(spiral(), 1) if centers[j] != image[j]] == [194]
    assert image == ''.join(re.findall(r"'([0-4]{14})'", (ROOT/'output/original-grid.js').read_text())).translate(str.maketrans('234','BYX'))
    tape = ''.join(image[i] for i in spiral())
    assert [i for i, t in enumerate(tape, 1) if t in 'BY'] == list(range(8, 193, 8))
    assert tape.count('X') == 1 and tape.index('X') == 163 and tape[192:] == '0000'
    bits = tape.translate(str.maketrans('BYX', '100'))
    assert int(bits[:192], 2).to_bytes(24, 'big') == b'gsmg.io/theseedisplanted'
    return image, tape, bits


def digits(rows, field):
    return np.array([[ABC.index(x) for x in r[field]] for r in rows])


def flags(line):
    return ''.join('1' if c in 'abehi' else '0' for c in line)


def score(a, b):
    return sum(x == y for x, y in zip(a, b, strict=True))


def dbbi_palette(packets, rows):
    """Rebuild the two color strings and learn the mirror classes without the PNG."""
    def parse(s, pos=1, paint=''):
        if not s:
            yield pos-1, paint
        elif not prime(pos):
            yield from parse(s[1:], pos+1, paint)
        else:
            for token, color in [('b','B'), ('be','Y')]:
                if s.startswith(token):
                    yield from parse(s[len(token):], pos+1, paint+color)

    parses = dict(parse(''.join(p['key'] for p in packets)))
    assert set(parses)=={83,84}
    learned = {}
    def group(c):
        i = ABC.index(c)
        return min(i,8-i)
    for stop, (r,a,b) in enumerate(zip(rows,parses[83],parses[84]),1):
        assigned = learned.setdefault(group(r['diff'][-1]),a)
        assert a==b==assigned
        if len(learned)==5:
            break
    predicted = ''.join(learned[group(r['diff'][-1])] for r in rows)
    assert stop==15 and ''.join(c for c in ABC if learned[group(c)]=='B')=='abehi'
    return dict(parses=parses, prefix_used=stop, predicted=predicted,
                disagreement_with_84=[i for i,(a,b) in enumerate(zip(predicted,parses[84]),1) if a!=b],
                method='Read b or be at prime slots, skipping a single letter elsewhere. For each seventh-letter residue r use the smaller of r and 8-r as its group. Stop when the common DBBI prefix covers all five groups. These choices were known from earlier poster research.')


def conditional_grid(rows, words, paint):
    """Keep the original image out of construction. These rules were chosen retrospectively."""
    byte, = [j for j,r in enumerate(rows,1) if r['key']=='b' and r['text'][-1]=='e']
    totals = {c:sum(r['pos'] for r,m in zip(rows[::-1],paint) if m==c) for c in 'BY'}
    bit = totals['B'] - totals['Y']
    star = byte*8-bit
    # Take the host and song excerpt separately, never reading the grid bits.
    # The Phase 1 write-up also contains the solved URL, so this is not blind.
    text = PHASE1.read_text()
    prefix = re.search(r'https://([^/]+/)',text)[1]
    lyric = re.search(r'lyric line:\s*```text\s*([^\n]+)',text)[1].replace(' ','').lower()
    def paths(corpus):
        size = len(paint)-len(prefix)
        windows = [prefix+corpus[i:i+size] for i in range(len(corpus)-size+1)]
        return [s for s in windows if ''.join('YB'[ord(c)%2] for c in s)==paint],len(windows)
    matches, n = paths(lyric)
    alternatives, m = paths(''.join(words))
    url, = matches
    partial = ['?'] * 196
    full = list(''.join(f'{ord(c):08b}' for c in url)+'0000')
    for i, marker in enumerate(paint):
        full[8*i+7] = partial[8*i+7] = marker
    assert full[star]=='0'
    full[star] = partial[star] = 'X'
    return dict(method='Use the established spiral and marker convention. The unique DBBI b with seventh FAED e selects a byte. Weight colors by ascending primes, then count the difference from the right. Mark that zero as near-white. Add the public host and a 16-letter window from the saved Phase 1 song line, plus four white cells.',
                caveat='The lyric line is a known clue from the solved Phase 1 write-up. The URL and padding are external inputs. This is a retrospective reconstruction of tile colors only.',
                byte=byte, prime_totals=totals, bit_from_right=bit, step=star+1,
                marker_and_flag=''.join(partial), partial_count=196-partial.count('?'),
                url=url, lyric_windows=n, lyric_matches=len(matches), architect_windows=m,
                architect_matching_paths=alternatives, completed=''.join(full))


def fitted(x, y):
    """Maximum correct if any one lookup table can be learned on the entire target."""
    return sum(max(Counter(b for a, b in zip(x, y) if a == v).values()) for v in set(x))


def free_lanes(rows, target):
    # Relax even the one-to-one assignment constraint. Each target bit can choose
    # any source column and any bit per glyph, independent of all other outputs.
    tables = {}
    for field in ('text', 'diff'):
        for direction, order in [('descending', rows), ('ascending', rows[::-1])]:
            columns = list(zip(*(r[field] for r in order)))
            tables[field+' '+direction] = [
                [fitted(col, t) for col in columns] for t in zip(*target)]
    upper = [max(max(tbl[j]) for tbl in tables.values()) for j in range(len(target[0]))]
    return dict(max_per_bit=upper, max_total=sum(upper), of=sum(map(len, target)), tables=tables)


def byte_test(rows, tape, bits):
    expected = [bits[i:i+8] for i in range(0, 192, 8)]
    inferred = ['0'+flags(row['diff']) for row in rows]
    marker = ''.join('B' if b[-1] == '1' else 'Y' for b in inferred)
    assert marker == tape[7:192:8]
    body = [x[1:7] for x in expected]
    guess = [x[1:7] for x in inferred]
    pairs = [dict(**r, marker=i, predicted=x, measured=y, correct=score(x[1:7], y[1:7]))
             for i, (r, x, y) in enumerate(zip(rows, inferred, expected), 1)]
    # A naive seven-cell version takes the entire packet for bits 1..7 instead.
    direct7 = free_lanes(rows, [x[:7] for x in expected])
    direct6 = free_lanes(rows, body)
    assert direct6['max_total'] < 144 and direct7['max_total'] < 168
    ref = np.array([list(x) for x in body])
    pred = np.array([list(x) for x in guess])
    total = int((ref == pred).sum())
    rng = np.random.default_rng(SEED)
    shuffled = rng.permuted(np.tile(np.arange(24), (TRIALS, 1)), axis=1)
    perm_scores = (pred[shuffled] == ref).sum(axis=(1, 2))
    result = dict(
        method='Descending prime packets. Prepend the standard ASCII 0. Read all seven residues in order with abehi=1, cdfg=0. Only the seventh was previously fitted. Normalize near-white to zero for the bit test.',
        markers=marker, marker_matches=24, six_bits_correct=total, six_bits_total=144,
        correct_by_lane=(ref == pred).sum(axis=0).tolist(),
        full_bytes_correct=[p['marker'] for p in pairs if p['predicted'] == p['measured']],
        constant_per_lane_fitted_to_target=sum(max(Counter(col).values()) for col in ref.T),
        controls=dict(description='Reorder the 24 predicted six-bit bodies while keeping every marker fixed.',
                      at_least_observed=int((perm_scores >= total).sum()), trials=TRIALS,
                      mean=float(perm_scores.mean())),
        flexible_rule='Each output bit may independently reuse any of seven columns, choose raw or residual letters, either direction and any A-I to bit map fitted on all 24 examples. Tables have one row per target bit and one column per source lane.',
        flexible_six=direct6, flexible_seven_nonmarkers=direct7, byte_rows=pairs,
        not_from_packets='The leading ASCII zeros, final four white cells, marker coordinates and #FEFEFE shade are not predicted by this direct bit reading.')
    return result, bytes(int(x, 2) for x in inferred)


def fold_test(packets, image):
    # The 91 unordered pairs of 14 indices are the two triangles of a square.
    # Require predictions only for nonmarkers off the diagonal, saving the
    # other cells as free, even when those cells are black or white.
    results = []
    board = np.array(list(image)).reshape(14, 14)
    pairs = list(combinations(range(14), 2))
    forms = [board, np.fliplr(board)]
    for flip, form in enumerate(forms):
        for turn in range(4):
            grid = np.rot90(form, turn)
            # Original top triangle order and its transpose, including reversed
            # orders, are covered by D4 and packet reversal.
            targets = np.array([[grid[i, j], grid[j, i]] for i, j in pairs])
            keep = np.isin(targets, ['0', '1', 'X'])
            ys = (targets == '1').astype(int)
            lookups = []
            for side in range(2):
                valid = keep[:, side]
                v = ys[valid, side]
                # Net count of ones minus zeros by sum determines minimum errors.
                lookups.append((valid, 2*v-1))
            for field in ('text', 'diff'):
                values = np.array([[ABC.index(c) for c in p[field][:6]] for p in packets])
                for reverse in [False, True]:
                    data = values[::-1] if reverse else values
                    for part in combinations(range(6), 3):
                        cols = [part, tuple(i for i in range(6) if i not in part)]
                        errors = 0
                        for idx, (valid, signs) in zip(cols, lookups):
                            sums = data[:, idx].sum(axis=1)[valid]
                            delta = np.bincount(sums, weights=signs)
                            errors += int((len(sums) - abs(delta).sum()) / 2)
                        results.append(dict(errors=errors, tested=int(keep.sum()), field=field,
                                            reversed=reverse, flip=bool(flip), turns=turn, first_lanes=[i+1 for i in part]))
    canonical = [r for r in results if not (r['flip'] or r['turns'] or r['reversed']) and r['first_lanes']==[1,2,3]]
    return dict(method='Row-major upper triangle, plus its reflection. Test all eight orientations and both packet orders. Ignore the diagonal and already known markers. Split the six regular letters into two triples, allowing each side a separate arbitrary sum-to-bit lookup fitted to the poster. X counts as white.',
                cases=len(results), exact=sum(r['errors']==0 for r in results),
                best=min(results, key=lambda x:x['errors']), canonical=canonical)


def gap_test(packets, bits):
    # A zero-insertion model must generate its own positions. These 91 run
    # lengths suffice to regenerate all 192 bits without supplying a mask.
    runs = [len(t) for t in bits[:192].split('0')[1:]]
    assert len(runs) == 91 and ''.join('0'+'1'*k for k in runs) == bits[:192]
    results = []
    for field in ('text', 'diff'):
        rows = [[ABC.index(x) for x in p[field]] for p in packets]
        for direction in (1, -1):
            for width in range(1, 7):
                for lanes in combinations(range(6), width):
                    vec = [sum(row[j] for j in lanes) for row in rows[::direction]]
                    results.append(dict(field=field, direction=direction, lanes=[j+1 for j in lanes],
                                        matched=fitted(vec, runs)))
            vec = [sum(row) for row in rows[::direction]]
            results.append(dict(field=field, direction=direction, lanes='complete including seventh',
                                matched=fitted(vec, runs)))
    return dict(method='Each of the 91 packets describes how many ones follow one zero. For every nonempty subset of six letters and the full packet, fit any sum-to-run-length rule. Use a=0, raw or residual, both orders.',
                runs=runs, cases=len(results), exact=sum(r['matched']==91 for r in results),
                best=max(results, key=lambda x:x['matched']))


def architect(dbbi84):
    words = SPEECH.read_text().split()
    book = {w:i for i, w in enumerate(LIST.read_text().split())}
    cut = words.index('select') + 1
    assert (len(words), len(book), cut) == (334, 2048, 257)
    rows = [dict(word=w, pos=i, index=book[w], first=words.index(w)+1,
                 last=len(words)-words[::-1].index(w)) for i, w in enumerate(words, 1) if w in book]
    unique = [r for r in rows if r['pos']==r['first']]
    repeat = [r for r in rows if r['pos'] < cut and r['pos'] != r['first']]
    after = [r for r in rows if r['pos'] > cut]
    primes = [r for r in unique if prime(r['index']) or prime(r['index']+1)]
    blue = iter([r for r in primes if prime(r['index']+1)])
    yellow = iter([r for r in primes if prime(r['index'])])
    weave = [next(blue if c=='B' else yellow) for c in dbbi84]
    assert len(weave)==len(set(r['word'] for r in weave))==23
    assert list(map(len, (rows, unique, after, repeat, primes))) == [100, 67, 24, 24, 23]
    return words, book, unique, after, repeat, primes, weave


def count_test(words, book, after, markers, dbbi84):
    novel = ''.join('B' if r['pos']==r['first'] else 'Y' for r in after)
    static = ''.join('B' if r['first']>257 else 'Y' for r in after)
    # Condition on 15 new and 9 repeated entries, with the poster fixed.
    y = sum(a==b=='Y' for a,b in zip(novel,markers))
    null = sum(comb(9,k)*comb(15,9-k) for k in range(y,10)) / comb(24,9)
    old = list(words)
    for change in json.loads(HISTORY.read_text())['changes']:
        n = len(change['current'])
        sites = [i for i in range(len(old)) if old[i:i+n] == change['current']]
        assert len(sites)==1
        i = sites[0]
        old[i:i+n] = change['committed']
    assert ''.join(old)==''.join(words)
    def counts(text):
        c = text.index('select')
        before = [w for w in text[:c] if w in book]
        suffix = [w for w in text[c+1:] if w in book]
        new_words = set(suffix)-set(text[:c+1])
        return dict(words=len(text), select_position=c+1, distinct_BIP39=len(set(text)&set(book)),
                    BIP39_before=len(before), repeats_before=len(before)-len(set(before)),
                    BIP39_after=len(suffix), first_after=len(new_words), repeat_after=len(suffix)-len(new_words))
    # Apply the poster's low-bit and neighboring-byte OR rules to the numbers.
    numeric = {}
    for field in ('index','pos'):
        for origin in [0,1]:
            vals = [r[field]-(field=='pos')+origin for r in after]
            low = ''.join('YB'[v % 2] for v in vals)
            adjacent = ''.join('YB'[(a&1)|((b>>4)&1)] for a,b in zip(vals,vals[1:]))
            numeric[f'{field} base {origin}'] = dict(low=low, matches24=score(low,markers),
                left_low_OR_right_fifth=adjacent, matches23_DBBI84=score(adjacent,dbbi84))
    return dict(current=counts(words), older_spacing=counts(old), numeric=numeric,
                test='B for the first occurrence in the transcript, Y for a repeat. Only BIP39 entries after SELECT are counted.',
                predicted=novel, matches=score(novel,markers), matches_reverse=score(novel[::-1],markers),
                mismatches=[i for i,(a,b) in enumerate(zip(novel,markers),1) if a!=b],
                expected_matches=(15**2+9**2)/24, chance_at_least_observed_given_counts=null,
                best_including_all_rotations_and_reversals=max(score(s[i:]+s[:i],markers)
                     for s in (novel,novel[::-1]) for i in range(24)),
                relative_to_prefix_only=static,
                changes_when_ignoring_within_suffix_repeats=[i for i,(x,y) in enumerate(zip(novel,static),1) if x!=y],
                matches_DBBI84_after_dropping_last=score(static[:-1],dbbi84))


def rank_matrix(x):
    # Average ranks for ties, centered and scaled to unit length.
    d = x[:, :, None] - x[:, None, :]
    ranks = np.sign(d).sum(axis=2).astype(float)
    lengths = np.linalg.norm(ranks, axis=1, keepdims=True)
    return ranks / np.where(lengths == 0, 1, lengths)


def packet_features(rows):
    out = {}
    for field in ('text', 'diff'):
        data = digits(rows, field)
        regular = data[:, :6]
        for j, col in enumerate(data.T):
            out[f'{field} letter {j+1}'] = col
        for name, vec in [('first triple', regular[:, :3]), ('second triple', regular[:, 3:]),
                          ('six', regular)] + ([('seven', data)] if data.shape[1]==7 else []):
            out[f'{field} {name} sum'] = vec.sum(axis=1)
            out[f'{field} {name} base9'] = vec @ 9**np.arange(vec.shape[1]-1, -1, -1)
        out[f'{field} six mirror bits'] = np.isin(regular,[0,1,4,7,8]) @ 2**np.arange(5,-1,-1)
    return out


def corr_test(rows, sequences, edges=False):
    """Align the same 24 packets with multiple readings without treating them as independent."""
    features = packet_features(rows)
    targets = {}
    for name, seq in sequences.items():
        fields = ['pos', 'index'] + (['first', 'last'] if name in ('suffix','prefix repeats') else ['last'])
        for key in fields:
            vals = np.array([r[key] for r in seq])
            targets[name+' '+key] = vals
            if key=='pos':
                targets[name+' successive gaps'] = np.diff(vals, prepend=257 if name=='suffix' else 0)
    # For 23 words, try omitting the first or last packet and sums of neighbors.
    # Permute the 24 whole packets BEFORE forming adjacent pairs in each trial.
    x, y = np.array(list(features.values())), rank_matrix(np.array(list(targets.values())))
    rng = np.random.default_rng(SEED + len(rows) + int(edges))
    routes = ['drop last', 'drop first', 'neighbor sum'] if edges else ['all']
    def route(z, how):
        if how == 'all':
            return z
        if how == 'drop last':
            return z[...,:-1]
        if how == 'drop first':
            return z[...,1:]
        return z[...,:-1]+z[...,1:]
    def normalize(z):
        shape = z.shape
        return rank_matrix(z.reshape(-1, shape[-1])).reshape(shape)
    def measure(z):
        return np.stack([z @ y.T, z @ y[:,::-1].T], axis=-3)
    results, maxima = [], np.zeros(TRIALS)
    shuffles = rng.permuted(np.tile(np.arange(len(rows)), (TRIALS,1)),axis=1)
    xrank = normalize(x)
    for how in routes:
        r = measure(normalize(route(x,how)))
        direction, f, t = np.unravel_index(abs(r).argmax(), r.shape)
        results.append(dict(route=how, target=list(targets)[t], reverse_target=bool(direction),
                            feature=list(features)[f], rho=float(r[direction,f,t])))
        for i in range(0, TRIALS, 100):
            idx = shuffles[i:i+100]
            if how == 'all':
                tests = xrank[:,idx].transpose(1,0,2)
            else:
                tests = normalize(route(x[:,idx].transpose(1,0,2), how))
            trial = abs(measure(tests)).max(axis=(1,2,3))
            maxima[i:i+len(trial)] = np.maximum(maxima[i:i+len(trial)], trial)
    best = max(results, key=lambda a:abs(a['rho']))
    count = int((maxima >= abs(best['rho']) - 1e-12).sum())
    return dict(packets=len(rows), features=list(features), targets=list(targets), route_best=results,
                comparisons=len(routes)*len(features)*len(targets)*2,
                best=best, shuffles_at_least_as_strong=count, trials=TRIALS,
                corrected_p=(count+1)/(TRIALS+1))


def direct_pairs(rows, words, book):
    # A three-digit word position and a four-digit BIP39 index can share one
    # seven-letter packet. Allow every consistent assignment of the seven lanes.
    addresses = np.array([book.get(w, -999) for w in words])
    cols = np.array(list(permutations(range(7))))
    results = []
    for field in ('text','diff'):
        packets = digits(rows, field)
        arrangements = packets[:,cols].transpose(1,0,2)
        for base, offset in [(9,0),(10,1)]:
            v = arrangements + offset
            word = v[:,:,:3] @ [base**2,base,1]
            bip = v[:,:,3:] @ [base**3,base**2,base,1]
            for origin in [0,1]:
                for index_base in [0,1]:
                    for label, pos in [('absolute',word-origin),('back before SELECT',255-word+origin),
                                       ('after SELECT',257+word-origin)]:
                        valid = (pos>=0) & (pos<len(words))
                        if label=='back before SELECT':
                            valid &= pos<256
                        lookup = addresses[np.clip(pos,0,len(words)-1)]
                        match = valid & (lookup==bip-index_base)
                        counts = match.sum(axis=1)
                        j = counts.argmax()
                        results.append(dict(field=field, radix=base, route=label, word_base=origin,
                                            BIP_base=index_base, max_matches=int(counts[j]),
                                            best_lanes=(cols[j]+1).tolist(), full=int((counts==24).sum())))
    return dict(method='All 7! assignments to 3 position digits and 4 BIP39 digits, both origins independently. Base nine a=0 or decimal a=1. The decoded transcript word must have the decoded BIP39 entry. No assumed packet-to-word alignment.',
                rules=len(results)*len(cols), full=sum(r['full'] for r in results),
                best=max(results,key=lambda r:r['max_matches']), details=results)


def packed_pairs(packets, words, book):
    # 9^6=531441. 2^8 positions before SELECT times 2^11 word indices =524288.
    # Count exact word/index pairs, allowing any fixed order of the six lanes.
    addresses = np.array([book.get(w,-999) for w in words[:256]])
    lanes = np.array(list(permutations(range(6))))
    results = []
    for field in ('text','diff'):
        d = np.array([[ABC.index(x) for x in r[field][:6]] for r in packets])
        nums = d[:,lanes].transpose(1,0,2) @ (9**np.arange(5,-1,-1))
        for order in ['word high','index high']:
            if order=='word high':
                loc, idx = divmod(nums,2048)
            else:
                idx, loc = divmod(nums,256)
            for rev in [False,True]:
                expected = addresses[::-1] if rev else addresses
                matches = (loc<256) & (idx==expected[loc.clip(max=255)])
                n = matches.sum(axis=1)
                results.append(dict(field=field,order=order,backward=rev,max_matches=int(n.max()),
                                    full=int((n==91).sum()),lanes=(lanes[n.argmax()]+1).tolist()))
    return dict(method='Pack six base-nine digits as an 8-bit zero-based position among 256 words before SELECT and an 11-bit dictionary index. Try both field orders, both position directions and every lane permutation. Reject overflow.',
                rules=len(results)*len(lanes), full=sum(r['full'] for r in results),
                best=max(results,key=lambda r:r['max_matches']),details=results)


def affine_possible(matrix, target):
    """Check if a constant plus weighted letter values can reproduce target mod 3."""
    arr = np.column_stack((np.ones(len(matrix), dtype=int), matrix, target)) % 3
    k = 0
    for j in range(arr.shape[1]-1):
        ids = np.flatnonzero(arr[k:,j])
        if not len(ids):
            continue
        i = k + ids[0]
        arr[[k,i]] = arr[[i,k]]
        arr[k] = (arr[k] * arr[k,j]) % 3
        arr[k+1:] = (arr[k+1:] - arr[k+1:,j,None]*arr[k]) % 3
        k += 1
    return bool((arr[k:,-1]==0).all())


def position_test(short, long, unique, after, repeat, primes, weave):
    # A relationship over integers, mod 9 or mod 3 has to survive mod 3.
    tests = []
    selections = [('unique',short,unique),('suffix',long,after),('prefix repeats',long,repeat)]
    for name, seq in [('prime',primes),('weave',weave)]:
        selections.extend([(name+' drop last',long[:-1],seq),(name+' drop first',long[1:],seq)])
    for name, packets, seq in selections:
        x = np.column_stack((digits(packets,'text'), [ABC.index(r['key']) for r in packets]))
        assert affine_possible(x, 2*x[:,0]+x[:,-1]+1)
        for key in ('pos','index'):
            v = np.array([r[key] for r in seq])
            for direction in [1,-1]:
                tests.append(dict(group=name, key=key, direction=direction,
                                  possible=affine_possible(x,v[::direction])))
    target = [format(r['pos']-257,'07b') for r in after]
    pred = [flags(r['diff']) for r in long]
    return dict(method='Test every weighted sum of packet digits and the DBBI digit plus a constant modulo 3 by row reduction. Covers raw and subtracted letters and any index origin. A failure rules out exact affine relations over integers or modulo 9 for this alignment.',
                tests=tests, passes=sum(a['possible'] for a in tests),
                suffix_7bit_distance=dict(method='Read the seven prime residues with the marker rule for one-based distances after SELECT.',
                                          exact=sum(a==b for a,b in zip(target,pred)), flexible=free_lanes(long,target)))


def digest(s):
    return sha256(s).digest()


def p2pkh(pub, form):
    data = pub.public_bytes(Encoding.X962, form)
    raw = b'\0'+new('ripemd160',digest(data)).digest()
    encoded = raw+digest(digest(raw))[:4]
    n = int.from_bytes(encoded,'big')
    text = ''
    while n:
        n, i = divmod(n,58)
        text = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'[i]+text
    return '1'*(len(encoded)-len(encoded.lstrip(b'\0')))+text


def verify(candidates):
    formats = {'compressed':PublicFormat.CompressedPoint,'uncompressed':PublicFormat.UncompressedPoint}
    control = ec.derive_private_key(1,ec.SECP256K1()).public_key()
    assert [p2pkh(control,f) for f in formats.values()] == [
        '1BgGZ9tcN4rm9KBzDn7KprQz87SZ26SAMH','1EHNa6Q4Jz2uvNExL497mE43ikXhwF6kZm']
    results = {addr:dict(compressed=0,uncompressed=0,matches=[]) for addr in TARGETS}
    for secret in set(candidates.values()):
        pub = ec.derive_private_key(int.from_bytes(secret,'big'),ec.SECP256K1()).public_key()
        for name, form in formats.items():
            address = p2pkh(pub, form)
            for target, result in results.items():
                result[name] += 1
                if address == target:
                    result['matches'].append(dict(form=name, labels=[k for k,v in candidates.items() if v==secret]))
    for r in results.values():
        r['status'] = 'match' if r['matches'] else 'no-match'
    return dict(distinct_candidates=len(set(candidates.values())), address_results=results)


def suffix_checks(after, marker):
    # Test rearrangements preserving the order of the 15 first appearances and
    # nine repeats. This is a separate hypothesis from literal color equality.
    orders = {'transcript':after}
    for name, mask in [('markers',marker),('markers backwards',marker[::-1])]:
        for d in (1,-1):
            groups = {c:iter([r for r in after if ('B' if r['first']==r['pos'] else 'Y')==c][::d]) for c in 'BY'}
            orders[name+(' forward groups' if d==1 else ' reverse groups')] = [next(groups[c]) for c in mask]
    checks, candidates = {}, {}
    for name, seq in orders.items():
        bits = ''.join(format(r['index'],'011b') for r in seq)
        assert len(bits)==264
        head = int(bits[:256],2).to_bytes(32,'big')
        checks[name] = dict(positions=[r['pos'] for r in seq], expected_checksum=digest(head)[0],
                            actual_checksum=int(bits[256:],2), valid=digest(head)[0]==int(bits[256:],2))
        candidates[name+' first 256 bits'] = head
        for space in ('',' '):
            candidates[name+(' spaced' if space else ' joined')] = digest(space.join(r['word'] for r in seq).encode())
    return dict(method='Use the transcript and four interleaves of first occurrences and repeats by FAED marker color. Reverse the mask or both groups independently. For each read the first 256 bits of 24 zero-based 11-bit indices even if checksum fails, plus SHA-256 of lowercase spaced and joined words. No seed derivation.',
                orders=checks, **verify(candidates))


def main():
    packets = load_packets()
    short = [r for r in packets if len(r['text'])==6]
    long = [r for r in packets if len(r['text'])==7][::-1]
    rule = dbbi_palette(packets,long)
    dbbi84 = rule['parses'][84]
    words, book, unique, after, repeat, primes, weave = architect(dbbi84)
    rebuilt = conditional_grid(long,words,rule['predicted'])
    image, tape, bits = poster()
    rebuilt['exact_colors'] = score(rebuilt['completed'],tape)
    rebuilt['partial_matches'] = score(rebuilt['marker_and_flag'],tape)
    assert rebuilt['exact_colors']==196 and rebuilt['partial_matches']==25
    grid, payload = byte_test(long,tape,bits)
    short_corr = corr_test(short, {'distinct':unique})
    assert affine_possible(np.arange(6)[:,None],np.arange(6)) and not affine_possible(np.arange(6)[:,None],np.arange(6)**2)
    assert fitted('abcabc','001001') == 6 and fitted('abcabc','001000') == 5
    output = dict(
        date='2026-12-12',
        source_sha256={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in (PNG,HTML,SPEECH,LIST,HISTORY,PHASE1,ROOT/'output/original-grid.js')},
        source_note='Read the original HTML and PNG independently. Each tile uses the majority RGB value. The rabbit crosses the center at step 194, the only center differing from majority. All 196 majority colors equal the wiki. Position numbers start at one and BIP39 indices at zero.',
        poster_spiral=tape, marker_rule=rule, conditional=rebuilt,
        byte_test=grid, diagonal_fold=fold_test(packets,image), run_lengths=gap_test(packets,bits),
        counts=count_test(words,book,after,grid['markers'],dbbi84),
        suffix=after, repeated_before=repeat, distinct=[dict(**r,packet=p['pos'],letters=p['text'],
                  letter_sum=sum(1+ABC.index(c) for c in p['text'])) for r,p in zip(unique,short)],
        correlation_method='Spearman ranks with average ties. Compare letter values, sums, base-9 numbers and mirror bits against word positions, gaps, BIP39 indices and occurrence positions. Native short packets are ascending, long packets descending. Also reverse targets. Refit the maximum absolute correlation in every shuffle of whole packets separately per family. For 23 words test first appearances and the proposed DBBI 16/7 order. Weave gaps are signed differences. The controls measure selection within each family, not author intent.',
        seed=SEED, short_packets=short_corr,
        long_packets=corr_test(long,{'suffix':after,'prefix repeats':repeat}),
        prime_words=corr_test(long,{'prime words':primes,'weave':weave},True),
        positions=position_test(short,long,unique,after,repeat,primes,weave),
        split_3_4=direct_pairs(long,words,book), packed_8_11=packed_pairs(packets,words,book),
        checks=dict(grid=dict(method='SHA-256 of the directly emitted 24 bytes including the assumed ASCII leading zeros.',
                              **verify({'direct payload':digest(payload)})),
                    architect=suffix_checks(after,grid['markers']),
                    structural=dict(method='The conditional public URL replay, fit bounds, correlations and position tests yield no new key material.',
                                    address_results={a:dict(status='not-run',comparisons=0) for a in TARGETS})),
        controls=['Recovered the original URL and every marker from the PNG. The 91 measured run lengths regenerate all 192 URL bits.',
                  'Verified both P2PKH forms of scalar one, a planted affine expression and an inconsistent target, and exact and conflicting lookup examples.'])
    Path(__file__).with_suffix('.json').write_text(json.dumps(output,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps(output['checks'],indent=2))


if __name__ == '__main__':
    main()
