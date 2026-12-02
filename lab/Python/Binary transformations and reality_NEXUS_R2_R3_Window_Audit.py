"""NEXUS Ring 2 / Ring 3 audit of the original uploaded workbook.

No synthetic inputs. Reads the workbook via artifact_tool; confirms the cached
spreadsheet windows and independently evaluates cyclic bit-window invariants.
"""
from collections import Counter, defaultdict
from pathlib import Path
from artifact_tool import Blob, SpreadsheetFile

SOURCE = Path('/mnt/data/nested_ring_beyond_2bit.xlsx')
wb = SpreadsheetFile.import_xlsx(Blob.load(str(SOURCE)))

for name, n, cycle_cell, drawn_cell, last_row in (
    ('Ring 2', 8, 'B9', 'B3', 88),
    ('Ring 3', 24, 'B13', 'B3', 636),
):
    sheet = wb.worksheets.get_item(name)
    seq = sheet.get_range(cycle_cell).values[0][0]
    drawn = sheet.get_range(drawn_cell).values[0][0]
    assert len(seq) == len(drawn) == n
    assert seq == ''.join('1' if b == '0' else '0' for b in drawn[::-1])
    data = sheet.get_range(f'A1:S{last_row}').values
    starts = [i for i, row in enumerate(data) if row[0] == 'Sample size (bits)']
    assert [data[i][1] for i in starts] == list(range(2, n + 1))
    assert seq.count('0') == seq.count('1') == n // 2
    adjacency = Counter(seq[i] + seq[(i+1)%n] for i in range(n))
    assert adjacency == {z: n // 4 for z in ('00', '01', '10', '11')}
    print(f'[{name}] ring circumference {n} bits')
    print(f'  drawn={drawn}')
    print(f'  sheet={seq}')
    print(f'  8-bit blocks={[seq[i:i+8] for i in range(0,n,8)]}')
    print(f'  adjacent bit pairs={dict(sorted(adjacency.items()))}')
    overall = Counter()
    first_unique = None
    one_collision = None
    all_checks = 0
    for start in starts:
        w = data[start][1]
        entries = data[start+2:start+2+n]
        assert len(entries) == n
        windows = [''.join(seq[(i+j) % n] for j in range(w)) for i in range(n)]
        observed_windows = [r[0] for r in entries]
        observed_decimals = [r[1] for r in entries]
        assert windows == observed_windows
        assert observed_decimals == [int(z,2) for z in windows]
        all_checks += 2*n
        seen = defaultdict(list)
        for i, win in enumerate(windows):
            seen[win].append(i)
            next_i = (i+1)%n
            old_bit = int(seq[i]); new_bit = int(seq[(i+w)%n])
            actual = observed_decimals[next_i] - 2*observed_decimals[i]
            assert actual == -(1<<w)*old_bit + new_bit
            pair = str(old_bit)+str(new_bit)
            overall[pair] += 1
            all_checks+=1
            if i > 0:
                assert (entries[i][2] is True) == (observed_decimals[i] == 2*observed_decimals[i-1])
                all_checks += 1
            hnow=entries[i][7]
            hprev=entries[i-1][7]
            assert (entries[i][8] is True) == (hnow == 2*hprev)
            all_checks += 1
        if len(seen) == n and first_unique is None:
            first_unique = w
        if len(seen) == n-1:
            multi=[(key,indexes) for key,indexes in seen.items() if len(indexes)>1]
            assert len(multi)==1 and len(multi[0][1])==2
            one_collision = (w,multi[0])
        if w in {2,3,4,5,8,10,11,n}:
            print(f'  window width={w:>2}: {len(seen):>2} distinct starts out of {n}')
    expected = n*(n-1)//4
    assert all(overall[k] == expected for k in ('00','01','10','11'))
    print(f'  across W=2..{n}, bit-pair transitions: {dict(sorted(overall.items()))}')
    print(f'  full-circumference values (first five)={[int("".join(seq[(i+j)%n] for j in range(n)),2) for i in range(5)]}')
    print(f'  last ambiguous window={one_collision}')
    print(f'  smallest window giving all {n} positions distinct: W={first_unique}')
    print(f'  PASS; checks: {all_checks}')
    print()
print('ALL RING 2 / RING 3 ASSERTIONS PASSED')
