#!/usr/bin/env python3
"""Check a paired CPU record for two ways of passing an array to a function.

--script array|guard prints the exact 100,000-call input. Run it in the
selected Bash mode. Require status 0, stdout 100000 plus newline and
empty stderr before recording a sample. Interleave a baseline, a second
invocation of that same binary, and a candidate on one quiet CPU.

--results DIR reads selected-{array,guard}.jsonl. Each line has `round`
(-2 and -1 for warmups, then consecutive pairs from 0) and `values`, a
map from arm to [wall_ns, child_user_plus_system_us, peak_KiB]. Require
both workloads, paired medians, and a separate same-binary comparison.
"""
import argparse
import json
from pathlib import Path
import statistics


CALLS = {'array': 'check "${a[@]}"', 'guard': 'check ${a[@]+"${a[@]}"}'}
BOUND = 1.01


def script(row):
    return ('a=(one two three four)\ncheck() { [ "$#" = 4 ] || exit 81; }\n'
            'i=0\nwhile [ "$i" -lt 100000 ]; do ' + CALLS[row] +
            '; i=$((i+1)); done\necho "$i"\n')


def ratios(records, baseline, control, candidate):
    if len({baseline, control, candidate}) != 3:
        raise ValueError('three distinct arms required')
    if len(records) < 20:
        raise ValueError('need two warmups and at least 18 measured rounds')
    paired, repeat = [], []
    for n, record in enumerate(records, -2):
        if not isinstance(record, dict) or type(record.get('round')) is not int or record['round'] != n:
            raise ValueError(f'expected round {n}')
        values = record.get('values')
        for arm in (baseline, control, candidate):
            sample = values.get(arm) if isinstance(values, dict) else None
            if not (isinstance(sample, list) and len(sample) == 3 and
                    all(type(x) is int and x > 0 for x in sample)):
                raise ValueError(f'invalid {arm} sample at round {n}')
        if n >= 0:
            paired.append(values[candidate][1] / values[baseline][1])
            repeat.append(values[control][1] / values[baseline][1])
    return statistics.median(paired), statistics.median(repeat)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--script', choices=CALLS)
    action.add_argument('--results', type=Path)
    parser.add_argument('--baseline', default='rows')
    parser.add_argument('--control', default='rows-copy')
    parser.add_argument('--candidate', default='fix')
    args = parser.parse_args()
    if args.script:
        print(script(args.script), end='')
        return 0
    failed = False
    for row in CALLS:
        path = args.results / f'selected-{row}.jsonl'
        try:
            records = [json.loads(line) for line in path.read_text().splitlines()]
            cpu, repeat = ratios(records, args.baseline, args.control, args.candidate)
        except (ValueError, OSError, OverflowError) as error:
            print(f'FAIL array-call-{row} record: {error}')
            failed = True
            continue
        ok = cpu <= BOUND
        print(f'{"PASS" if ok else "FAIL"} array-call-{row} pairs={len(records)-2} '
              f'cpu={cpu:.6f} same_binary={repeat:.6f} bound={BOUND:.2f}')
        failed |= not ok
    return int(failed)


if __name__ == '__main__':
    raise SystemExit(main())
