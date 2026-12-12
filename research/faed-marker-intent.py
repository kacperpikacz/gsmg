"""Rebuild faed-marker-intent.json from the original puzzle and creator archive.
Run with Python 3.10+, Pillow and NumPy 2.3. No network or key material is used.
"""
from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import product
from math import factorial, isqrt, prod
from pathlib import Path
import json
import re

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PNG = ROOT / 'src/primary-path/phase0/puzzle.png'
HTML = ROOT / 'src/secondary-path/phase.html'
ARCHIVE = ROOT / 'research/author-telegram/sowut_messages.json'
ALPHA = 'abcdefghi'
SPLIT = 15
N = 100_000
SEED = 8446


def prime(n):
    return n > 1 and all(n % i for i in range(2, isqrt(n) + 1))


def source():
    area = re.search(r'<textarea[^>]*>(.*?)</textarea>', HTML.read_text(), re.S)[1]
    raw = ''.join(area.split()).split('z')[0]
    run = max(re.finditer('[ab]+', raw), key=lambda m: len(m[0]))
    bits = run[0].translate(str.maketrans('ab', '01'))
    assert int(bits, 2).to_bytes(13, 'big') == b'matrixsumlist'
    dbbi, faed = raw[:run.start()], raw[run.end():]
    assert (len(dbbi), len(bits), len(faed)) == (91, 104, 570)

    im = Image.open(PNG).convert('RGB')
    palette = {(63, 72, 204): 'B', (255, 242, 0): 'Y', (0, 0, 0): '1',
               (255, 255, 255): '0', (254, 254, 254): '0'}
    # Peel the left column downwards and rotate the remaining grid clockwise.
    grid = [[palette[im.getpixel((37 + 75*x, 37 + 75*y))] for x in range(14)]
            for y in range(14)]
    spiral = ''
    while grid:
        spiral += ''.join(row[0] for row in grid)
        grid = list(zip(*(row[1:] for row in grid[::-1])))
    assert [i+1 for i, t in enumerate(spiral) if t in 'BY'] == list(range(8, 193, 8))
    url = int(spiral[:192].translate(str.maketrans('BY', '10')), 2).to_bytes(24, 'big').decode()
    assert url == 'gsmg.io/theseedisplanted'
    poster = spiral[7:192:8]
    messages = {m['id']: m['text'] for m in json.loads(ARCHIVE.read_text())}
    hint = bytes(int(b[::-1], 2) for b in messages[8446].split()[::-1]).decode()
    assert hint.startswith('yellowblueprimesmatrixsumlist')
    facts = {'sha256': {str(p.relative_to(ROOT)): sha256(p.read_bytes()).hexdigest()
                        for p in (PNG, HTML, ARCHIVE)},
             'field_lengths': [len(dbbi), len(bits), len(faed)], 'url': url, 'poster': poster,
             'creator_8446_reversed_prefix': hint[:29], 'creator_1710': messages[1710].splitlines()[1:3]}
    return dbbi, faed, poster, facts


def parses(text, slot=1, out=''):
    if not text:
        yield slot-1, out
    elif not prime(slot):
        yield from parses(text[1:], slot+1, out)
    else:
        for token, color in [('b', 'B'), ('be', 'Y')]:
            if text.startswith(token):
                yield from parses(text[len(token):], slot+1, out+color)


def orbit(x):
    return min(x % 9, 8 - x % 9)


def counts(extra, keys, target, lookup, frozen=()):
    """Count distinct permutations exactly. Repeated copies are indistinguishable."""
    moving = [i for i in range(len(extra)) if i not in frozen]
    assert all(lookup[(extra[i]-keys[i]) % 9] == target[i] for i in frozen)
    inventory = tuple(extra.count(x) - sum(extra[i] == x for i in frozen) for x in range(9))
    allowed = [[x for x in range(9) if lookup[(x-keys[i]) % 9] == target[i]] for i in moving]
    allowed.sort(key=len)

    @cache
    def solve(left):
        if not any(left):
            return 1
        return sum(solve(left[:x] + (left[x]-1,) + left[x+1:])
                   for x in allowed[len(moving)-sum(left)] if left[x])

    size = factorial(len(moving)) // prod(factorial(n) for n in inventory)
    hits = solve(inventory)
    solve.cache_clear()
    return {'movable': len(moving), 'full_matches': hits, 'orders': size, 'fraction': hits/size}


def replay(dbbi, faed, poster):
    # Derive the labels from the common prefix of the two DBBI parses alone.
    readings = dict(parses(dbbi))
    assert set(readings) == {83, 84}
    prefix = readings[84][:SPLIT]
    assert readings[83][:SPLIT] == prefix == poster[:SPLIT]
    primes = [p for p in range(1, len(dbbi)+1) if prime(p)]
    sites = [6*p + j for j, p in enumerate(primes)][::-1]  # zero based
    extra = [ALPHA.index(faed[i]) for i in sites]
    keys = [ALPHA.index(dbbi[p-1]) for p in primes[::-1]]
    residual = [(x-k) % 9 for x, k in zip(extra, keys)]
    labels = {}
    for i, c in enumerate(prefix):
        assigned = labels.setdefault(orbit(residual[i]), c)
        assert assigned == c
    lookup = ''.join(labels[orbit(r)] for r in range(9))
    predicted = ''.join(lookup[r] for r in residual)
    assert predicted == poster and len(set(residual)) == 9
    # Positions used by the separate six-letter OR reading, counting from zero.
    adjacent = list(zip(primes[::-1], primes[::-1][1:]))
    pairs = [(6*p, 6*q+1) for p, q in adjacent]
    occupied = {i for pair in pairs for i in pair}
    assert ''.join('B' if faed[i] in 'beh' or faed[j] in 'beh' else 'Y'
                   for i, j in pairs) == readings[83]
    shared = [i for i, site in enumerate(sites) if site in occupied]
    choices = [''.join(ALPHA[x] for x in range(9) if lookup[(x-k) % 9] == c)
               for k, c in zip(keys, poster)]
    assert all(faed[i] in options for i, options in zip(sites, choices))
    first = [orbit(r) for r in residual]
    return occupied, {
        'dbbi_readings': readings, 'first_complete_prefix': max(first.index(i) for i in range(5))+1,
        'extra_sites_1based': [i+1 for i in sites], 'extras': ''.join(ALPHA[i] for i in extra),
        'raw_dbbi_at_descending_primes': ''.join(ALPHA[i] for i in keys),
        'differences': ''.join(ALPHA[i] for i in residual), 'lookup_a_to_i': lookup,
        'prediction': predicted, 'suffix': predicted[SPLIT:],
        'dbbi84_disagreements_1based': [i+1 for i, c in enumerate(readings[84]) if c != predicted[i]],
        'allowed_extras_by_marker': choices, 'unrestricted_encodings_with_regular_letters_fixed':
            prod(map(len, choices)), 'sites_shared_with_sextet_rule_1based': [sites[i]+1 for i in shared],
        'fixed_rule_exact_permutations': {
            'suffix_only': counts(extra[SPLIT:], keys[SPLIT:], poster[SPLIT:], lookup),
            'all_extras': counts(extra, keys, poster, lookup),
            'preserve_sextet_inputs': counts(extra, keys, poster, lookup, shared)}}


def families(dbbi):
    # For p the j-th prime (j starts at zero), inline packet starts at 6*(p-base)+j.
    # Head/tail variants store the 24 extras together before/after 91 sextets.
    for base in (1, 0):
        pos = [i for i in range(91) if prime(i + base)]
        keys = [ALPHA.index(dbbi[i]) for i in pos]
        for lane in range(9):
            sites = [(6*i+j+lane if lane < 7 else j + (546 if lane == 8 else 0))
                     for j, i in enumerate(pos)]
            for direction, sign in product((1, -1), (-1, 1)):
                yield (base, lane+1 if lane < 7 else ('head' if lane == 7 else 'tail'),
                       direction, sign), sites[::direction], [sign*x for x in keys[::direction]]


def masks():
    # A bit in a 9-bit mask represents a residue. For each possible pair of color
    # masks, record which of nine shifts avoid an opposite-color mirror collision.
    valid = np.zeros((512, 512), dtype=np.uint16)
    complete = np.zeros(512, dtype=np.uint16)
    for shift in range(9):
        groups = np.array([sum(1 << g for g in {orbit(i+shift) for i in range(9) if m >> i & 1})
                           for m in range(512)], dtype=np.uint16)
        valid |= ((groups[:, None] & groups[None, :]) == 0).astype(np.uint16) << shift
        complete |= (groups == 31).astype(np.uint16) << shift
    return valid, complete


def experiment(dbbi, faed, poster, occupied):
    specs, sites, keys = zip(*families(dbbi))
    sites = np.array(sites).T
    keys = np.array(keys, dtype=np.int16).T
    # The original eight cases use shifts 0 and 8. Negating the difference
    # gives exactly the same mirror classes as adding 8 before reflection.
    original = np.array([base == 1 and lane in (7, 'tail') and sign == -1
                         for base, lane, _, sign in specs])
    valid, complete = masks()
    letters = np.array(list(map(ALPHA.index, faed)), dtype=np.int16)
    groups = {c: [i for i, x in enumerate(poster) if x == c] for c in 'BY'}
    names = ('prefix_fit_8', 'prefix_fit_648', 'original_8', 'expanded_648',
             'expanded_any_start', 'free_lookup_any_start')
    results = {}
    rng = np.random.Generator(np.random.PCG64(SEED))

    def check(block, actual=False, rotations=False):
        # Dimensions are marker, draw, layout. For each draw, credit at most
        # one success in each search, even if several layouts or shifts work.
        r = (block[:, sites].transpose(1, 0, 2) + keys[:, None, :]) % 9
        bits = np.ascontiguousarray(1 << r, dtype=np.uint16)
        any_mirror = np.zeros(len(block), bool)
        any_free = np.zeros(len(block), bool)
        for start in range(24):
            def combine(indices):
                return np.bitwise_or.reduce(bits[[(i+start) % 24 for i in indices]], axis=0)

            pb, py = (combine([i for i in groups[c] if i < SPLIT]) for c in 'BY')
            seen = pb | py
            b = pb | combine([i for i in groups['B'] if i >= SPLIT])
            y = py | combine([i for i in groups['Y'] if i >= SPLIT])
            hits = valid[b, y] & complete[seen]
            any_mirror |= np.any(hits, axis=1)
            any_free |= np.any((b & y) == 0, axis=1)
            if start == 0:
                fits = valid[pb, py] & complete[seen]
                train8 = np.any(fits[:, original] & 257, axis=1)
                train648 = np.any(fits, axis=1)
                narrow = np.any(hits[:, original] & 257, axis=1)
                wider = np.any(hits, axis=1)
                if rotations:
                    # A different lane can undo a shift of the entire FAED string.
                    original_sites = sites[:, specs.index((1, 7, -1, -1))]
                    matches = []
                    for i, j in zip(*np.nonzero(hits)):
                        distance = int(i)+1
                        same = np.array_equal((sites[:, j]-distance) % len(faed), original_sites)
                        matches.append({'right_shift': distance, 'lane': specs[j][1],
                                        'uses_same_original_sites': same})
                    results['rotation_matches_648'] = matches
                if actual:
                    results['prefix_fits_8'] = sum(int(v & 257).bit_count() for v in fits[0, original])
                    results['prefix_fits_648'] = sum(int(v).bit_count() for v in fits[0])
                    for j, v in enumerate(fits[0]):
                        for s in range(9):
                            if v >> s & 1:
                                classes = [orbit(int(a)+s) for a in r[:, 0, j]]
                                fitted = dict(zip(classes, poster[:SPLIT]))
                                out = ''.join(fitted[k] for k in classes)
                                assert out[:SPLIT] == poster[:SPLIT]
                                results['prefix_candidates'].append({
                                    'rule': [*specs[j], s, 0], 'suffix': out[SPLIT:],
                                    'score': sum(a == b for a, b in zip(out[SPLIT:], poster[SPLIT:]))})
            if actual:
                for j, v in enumerate(hits[0]):
                    for s in range(9):
                        if v >> s & 1:
                            results['exact_rules'].append([*specs[j], s, start])
        screens = (train8, train648, narrow, wider, any_mirror, any_free)
        return Counter({name: int(np.count_nonzero(test)) for name, test in zip(names, screens)})

    results['exact_rules'] = []
    results['prefix_candidates'] = []
    actual = check(letters[None, :], actual=True)
    assert actual['original_8'] == 1
    results['exact_rule_fields'] = ['base', 'lane_or_pool', 'direction', 'DBBI_sign', 'shift', 'start0']
    rotations = np.array([np.roll(letters, i) for i in range(1, len(letters))])
    results['nonzero_circular_shifts_of_faed'] = dict(check(rotations, rotations=True))
    assert N % 500 == 0
    for mode in ('shuffle_95_sextets', 'shuffle_within_six_columns_fixing_OR_inputs'):
        tallies = Counter()
        for _ in range(N // 500):
            if mode == 'shuffle_95_sextets':
                order = rng.permuted(np.tile(np.arange(95), (500, 1)), axis=1)
                block = letters.reshape(95, 6)[order].reshape(500, 570)
            else:
                block = np.tile(letters, (500, 1))
                for col in range(6):
                    index = [i for i in range(col, 570, 6) if i not in occupied]
                    block[:, index] = rng.permuted(block[:, index], axis=1)
            tallies.update(check(block))
        results[mode] = dict(tallies)
    return results


def main():
    dbbi, faed, poster, facts = source()
    occupied, details = replay(dbbi, faed, poster)
    data = {
        'date': '2026-12-12', 'sources': facts, 'reconstruction': details,
        'history': {'0944223': '2026-12-03. output/faed-record-checkpoint.html already gives the full poster and abehi.',
                    'df6561e': '2026-12-08. First commit of the 15/9 audit and prediction page.'},
        'method': [
            'Keep DBBI and the PNG fixed. Prefix counts require a fit at 1 to 15. Other control counts require all 24. Count each successful draw once per search.',
            'Mirror searches require all five classes to be learned consistently at markers 1 to 15 and the learned labels to match 16 to 24.',
            'Original 8: one-based primes, seventh or trailing extras, two directions and both subtraction orders.',
            'Expanded 648: two prime index bases, seven lanes or head/tail pool, two directions, add or subtract the DBBI digit, nine reflection shifts.',
            'Expanded any start: also rotate the 24 pairs. Free lookup permits any consistent residue palette after seeing all 24, without a prefix requirement.',
            'Check all 569 nontrivial FAED rotations. Separately shuffle 95 intact six-letter blocks or independently permute each column of that layout except all 46 positions read by the OR rule.',
            'These retrospective families do not recover all past searches. No frequency estimates the probability of author intent.'
        ],
        'trials_per_random_control': N, 'numpy': np.__version__, 'PCG64_seed': SEED,
        'search': experiment(dbbi, faed, poster, occupied),
        'address_results': {a: {'status': 'not-run', 'comparisons': 0,
                               'reason': 'Color reconstruction and controls only. No private-key candidates derived.'}
                            for a in ('1GSMG1JC9wtdSwfwApgj2xcmJPAwx7prBe', '17ucy1K9ZUAaoY6JVtM932W9jUp5LXfyHa')}
    }
    Path(__file__).with_suffix('.json').write_text(json.dumps(data, indent=2) + '\n')
    print(data['search'])


if __name__ == '__main__':
    main()
