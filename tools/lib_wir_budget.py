"""The per-command path's static WIR budgets (pelt#295).

The pinned compiler's WIR of src/pelt.lu (conform-run --phase=wir --dump=wir: nothing is built or run) is read
for two counts, each held at or under its budget in tools/wir-budget.json:

  constructions  calls that make a new runtime list or map in the fast path's shadow builder (sh.run_fast);
  aggregates     whole-state aggregates built by the functions of the per-command path: `agg.make` of the
                 widest aggregate in the program, the shell state, which a call taking the state by read mode
                 builds field by field on the caller's stack.

The budgets start at d9b3eaf2's counts and may only go down: a change that lowers a count lowers its budget
in the same commit. A listed function the dump does not have is refused, so a rename cannot drop out of the
count unseen.

One check reads the source instead (src/sh/): the array and process-substitution state lives in one optional
extension, the shell state's `ext: Ext` field, and the functions that build a shadow (sh.run_fast,
sh.shadow_of, sh.shadow_read and the constructor they start from, sh.new_sh_in) never read it and set it
only to `Ext.Absent`. A shadow then costs nothing for features the command does not use.

usage: python3 -I -B tools/lib_wir_budget.py --selftest
       python3 -I -B tools/lib_wir_budget.py --wolf WOLF --std STD [--wir FILE]   (tools/wir-budget fills these)
"""
import argparse
import collections
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUDGET = ROOT / "tools/wir-budget.json"
REFERENCE = {"constructions": 47, "aggregates": 30}  # d9b3eaf2's counts: no budget may exceed them
FUNCTION = re.compile(r"fn @([^(]+)\(")
CONSTRUCTION = re.compile(r"call @__wolf_rt_(?:list[0-9]*|map[0-9]*)_new\(")
AGGREGATE = " = agg.make "
OPERAND = re.compile(r"%[0-9]+")
WIDEST_FLOOR = 150
EXT_FIELD = "    ext: Ext,"
EXT_ABSENT = "ext: Ext.Absent,"
SHADOW_BUILDERS = ("run_fast", "shadow_of", "shadow_read", "new_sh_in")
EXT_READ = re.compile(r"\.ext\b")
EXT_NAMED = re.compile(r"\bext\s*:")


class Refused(ValueError):
    """The dump or the budget file cannot be counted as asked."""


def load_budget(path=BUDGET):
    budget = json.loads(path.read_text(encoding="utf-8"))
    if set(budget) != {"reference", "constructions", "aggregates"}:
        raise Refused("budget file keys")
    cons, aggs = budget["constructions"], budget["aggregates"]
    if set(cons) != {"function", "budget"} or set(aggs) != {"path", "budget"}:
        raise Refused("budget entry keys")
    for key, entry in (("constructions", cons), ("aggregates", aggs)):
        if type(entry["budget"]) is not int or not 0 <= entry["budget"] <= REFERENCE[key]:
            raise Refused(f"{key} budget must be a count no higher than d9b3eaf2's {REFERENCE[key]}")
    path = aggs["path"]
    if not path or len(set(path)) != len(path) or not all(isinstance(f, str) and f.startswith("sh.") for f in path):
        raise Refused("the per-command path must name distinct sh. functions")
    return budget


def count(lines, budget):
    """-> (constructions, aggregates per path function, widest aggregate width) for a WIR dump."""
    path = set(budget["aggregates"]["path"])
    builder = budget["constructions"]["function"]
    seen = set()
    cons = 0
    widths = collections.Counter()
    sites = collections.defaultdict(collections.Counter)  # function -> width -> sites
    current = None
    for line in lines:
        m = FUNCTION.match(line)
        if m:
            current = m.group(1)
            seen.add(current)
            continue
        if current is None:
            continue
        if current == builder:
            cons += len(CONSTRUCTION.findall(line))
        if AGGREGATE in line:
            width = len(OPERAND.findall(line.split(AGGREGATE, 1)[1]))
            widths[width] += 1
            if current in path:
                sites[current][width] += 1
    missing = sorted((path | {builder}) - seen)
    if missing:
        raise Refused("the dump has no " + ", ".join(missing) + ": rename it in tools/wir-budget.json")
    widest = max(widths, default=0)
    if widest <= WIDEST_FLOOR:
        raise Refused(f"no aggregate wider than {WIDEST_FLOOR}: the shell state is not where this check looks")
    per = {f: sites[f][widest] for f in budget["aggregates"]["path"]}
    return cons, per, widest


def body_of(sources, name):
    """-> the lines of `fn name(` from a column-0 header to its column-0 closing brace."""
    found = []
    for path, text in sorted(sources.items()):
        lines = text.split("\n")
        for i, line in enumerate(lines):
            if line.startswith(f"fn {name}(") or line.startswith(f"pub fn {name}("):
                end = next((j for j in range(i + 1, len(lines)) if lines[j] == "}"), None)
                if end is None:
                    raise Refused(f"fn {name} in {path} has no closing brace at column 0")
                found.append(lines[i:end + 1])
    if len(found) != 1:
        raise Refused(f"src/sh has {len(found)} definitions of fn {name}, not one")
    return found[0]


def extension(sources):
    """-> problems: the state has no extension field, or a shadow builder reads it or sets it to anything but absent."""
    state = "\n" + sources.get("state.lu", "")
    if "\nstruct Sh {\n" not in state:
        raise Refused("src/sh/state.lu has no struct Sh")
    fields = state.split("\nstruct Sh {\n", 1)[1].split("\n}\n", 1)[0].split("\n")
    problems = [] if fields.count(EXT_FIELD) == 1 else ["Sh has no extension field (`ext: Ext`)"]
    for name in SHADOW_BUILDERS:
        for line in body_of(sources, name):
            text = line.split("//", 1)[0].strip()
            if EXT_READ.search(text):
                problems.append(f"sh.{name} reads the extension: {text}")
            elif EXT_NAMED.search(text) and text != EXT_ABSENT:
                problems.append(f"sh.{name} sets the extension to other than Ext.Absent: {text}")
    return problems


def read_sources(root=ROOT):
    return {p.name: p.read_text(encoding="utf-8") for p in sorted((root / "src/sh").glob("*.lu"))}


def verdict(cons, per, widest, budget, problems):
    """-> (report lines, failed check names)."""
    lines = [f"WIR-BUDGET widest aggregate {widest} values (the shell state)"]
    failed = []
    limit = budget["constructions"]["budget"]
    ok = cons <= limit
    lines.append(f"WIR-BUDGET constructions {budget['constructions']['function']} {cons} budget {limit} "
                 + ("PASS" if ok else "FAIL"))
    if not ok:
        failed.append("constructions")
    for function, n in per.items():
        if n:
            lines.append(f"WIR-BUDGET aggregates {function} {n}")
    total = sum(per.values())
    limit = budget["aggregates"]["budget"]
    ok = total <= limit
    lines.append(f"WIR-BUDGET aggregates total {total} budget {limit} " + ("PASS" if ok else "FAIL"))
    if not ok:
        failed.append("aggregates")
    for problem in problems:
        lines.append(f"WIR-BUDGET extension {problem}")
    lines.append(f"WIR-BUDGET extension shadow builders {len(SHADOW_BUILDERS)} problems {len(problems)} "
                 + ("FAIL" if problems else "PASS"))
    if problems:
        failed.append("extension")
    lines.append("WIR-BUDGET-FAILURES " + (" ".join(failed) if failed else "none"))
    return lines, failed


def dump(wolf, std, out):
    """Write the pinned compiler's static WIR of src/pelt.lu to `out`; refuse anything but a clean pass."""
    with out.open("wb") as err:
        run = subprocess.run([wolf, "conform-run", "src/pelt.lu", "--phase=wir", "--dump=wir", "--json",
                              "--deny-warnings", "--std-root", std], cwd=ROOT, stdout=subprocess.PIPE, stderr=err,
                             timeout=900)
    try:
        report = json.loads(run.stdout)
    except ValueError:
        raise Refused(f"conform-run exited {run.returncode} with no JSON verdict") from None
    if (report.get("verdict") != "pass" or report.get("phase_reached") != "wir" or report.get("diagnostics")
            or report.get("warnings")):
        raise Refused(f"conform-run did not pass the wir phase cleanly: {json.dumps(report)[:400]}")


def selftest():
    """Synthetic dumps with known counts; every refusal and both sides of each budget."""
    wide = ", ".join("%" + str(i) for i in range(151, 151 + 189))
    narrow = ", ".join("%" + str(i) for i in range(1, 103))

    def program(builder_calls=2, simple_wide=1, extra=""):
        return (["fn @sh.run_fast({i64}) -> i64 {"]
                + ["  %1 = call @__wolf_rt_list32_new()"] * (builder_calls - 1)
                + ["  %2 = call @__wolf_rt_map_new()", "  %3 = call @__wolf_rt_list32_copy(%1)",
                   "  %4 = call @__wolf_rt_list32_push(%1, %2)", "}",
                   "fn @sh.run_simple({i64}) -> i64 {"]
                + ["  %9 = agg.make " + wide] * simple_wide
                + ["  %10 = agg.make " + narrow, "  %11 = agg.make %1, %2", "}",
                   "fn @sh.param({i64}) -> i64 {", "  ret %1", "}",
                   "fn @sh.elsewhere({i64}) -> i64 {", "  %9 = agg.make " + wide, "  %5 = call @__wolf_rt_map_new()",
                   "}"] + ([extra] if extra else []))

    budget = {"reference": "synthetic", "constructions": {"function": "sh.run_fast", "budget": 2},
              "aggregates": {"path": ["sh.run_simple", "sh.param"], "budget": 1}}
    cons, per, widest = count(program(), budget)
    assert (cons, per, widest) == (2, {"sh.run_simple": 1, "sh.param": 0}, 189), (cons, per, widest)
    lines, failed = verdict(cons, per, widest, budget, [])
    assert not failed and lines[-1] == "WIR-BUDGET-FAILURES none", lines
    for calls, wides, want in ((3, 1, ["constructions"]), (2, 2, ["aggregates"]), (3, 2, ["constructions", "aggregates"])):
        lines, failed = verdict(*count(program(calls, wides), budget), budget, [])
        assert failed == want and lines[-1] == "WIR-BUDGET-FAILURES " + " ".join(want), (calls, wides, lines)
    lines, failed = verdict(cons, per, widest, budget, ["sh.run_fast reads the extension: x"])
    assert failed == ["extension"] and lines[-1] == "WIR-BUDGET-FAILURES extension", lines

    def sources(field="    ext: Ext,", fast="        ext: Ext.Absent,", extra=None):
        state = ("struct Sh {\n    mode: ShellMode,\n" + field + "\n    fds: List[int],\n}\n\n"
                 "fn new_sh_in(name: str, mode: ShellMode) -> Sh {\n    Sh {\n        mode: mode,\n"
                 "        ext: Ext.Absent,\n        fds: List[int](),\n    }\n}\n")
        exec_ = ("fn run_fast(sh: Sh) -> Fast {\n    var t = Sh {\n" + fast
                 + "\n        // ext: a comment\n    }\n}\n\n"
                 "fn shadow_of(sh: Sh) -> Sh {\n    var t = new_sh_in(sh.name, sh.mode)\n    t\n}\n\n"
                 "fn shadow_read(sh: Sh) -> Sh {\n    var t = new_sh_in(sh.name, sh.mode)\n    t\n}\n\n"
                 "fn uses(mut sh: Sh) {\n    let e = sh.ext\n}\n")
        files = {"state.lu": state, "exec.lu": exec_}
        if extra:
            files["more.lu"] = extra
        return files

    assert extension(sources()) == [], extension(sources())
    for args, phrase in (({"field": "    other: int,"}, "no extension field"),
                         ({"fast": "        ext: sh.ext,"}, "sh.run_fast reads the extension"),
                         ({"fast": "        ext: Ext.Present(xs),"}, "sh.run_fast sets the extension"),
                         ({"fast": "        ext: Ext.Absent,\n        ok: ext_live(sh.ext),"}, "sh.run_fast reads")):
        found = extension(sources(**args))
        assert len(found) == 1 and phrase in found[0], (args, found)
    for broken, phrase in ((dict(sources(), **{"state.lu": "struct Other {\n}\n"}), "no struct Sh"),
                           ({k: v for k, v in sources().items() if k != "exec.lu"}, "0 definitions of fn run_fast"),
                           (sources(extra="fn shadow_read(sh: Sh) -> Sh {\n    sh\n}\n"),
                            "2 definitions of fn shadow_read"),
                           (dict(sources(), **{"exec.lu": "fn run_fast(sh: Sh) -> Fast {\n    sh\n"}),
                            "no closing brace")):
        try:
            extension(broken)
        except Refused as error:
            assert phrase in str(error), (phrase, str(error))
        else:
            raise AssertionError("accepted sources: " + phrase)
    refusals = (
        (lambda: count(program(), dict(budget, aggregates={"path": ["sh.run_simple", "sh.renamed"], "budget": 1})),
         "sh.renamed"),
        (lambda: count([line.replace("agg.make " + wide, "agg.make " + narrow) for line in program()], budget),
         "no aggregate wider"),
        (lambda: count([line for line in program() if not line.startswith("fn @sh.run_fast")], budget),
         "sh.run_fast"),
    )
    for fn, phrase in refusals:
        try:
            fn()
        except Refused as error:
            assert phrase in str(error), (phrase, str(error))
        else:
            raise AssertionError("accepted: " + phrase)
    with tempfile.TemporaryDirectory() as tmp:
        bad = Path(tmp) / "budget.json"
        for broken, phrase in ((dict(budget, constructions={"function": "sh.run_fast", "budget": 48}), "no higher"),
                               (dict(budget, aggregates={"path": ["sh.a", "sh.a"], "budget": 1}), "distinct"),
                               (dict(budget, extra=1), "keys")):
            bad.write_text(json.dumps(broken))
            try:
                load_budget(bad)
            except Refused as error:
                assert phrase in str(error), (phrase, str(error))
            else:
                raise AssertionError("accepted budget: " + phrase)
    load_budget()
    print("WIR-BUDGET-SELFTEST PASS", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--wolf")
    parser.add_argument("--std")
    parser.add_argument("--wir", type=Path, help="count an existing dump instead of making one")
    args = parser.parse_args()
    try:
        if args.selftest:
            selftest()
            return 0
        budget = load_budget()
        if args.wir is None:
            if not args.wolf or not args.std:
                raise Refused("--wolf and --std are needed to make the dump")
            with tempfile.TemporaryDirectory() as tmp:
                wir = Path(tmp) / "wir.txt"
                dump(args.wolf, args.std, wir)
                with wir.open(errors="replace") as lines:
                    result = count(lines, budget)
        else:
            with args.wir.open(errors="replace") as lines:
                result = count(lines, budget)
        lines, failed = verdict(*result, budget, extension(read_sources()))
        print("\n".join(lines), flush=True)
        return 1 if failed else 0
    except (Refused, OSError, ValueError, subprocess.TimeoutExpired) as error:
        print(f"WIR-BUDGET REFUSED: {error}", flush=True)
        return 2


if __name__ == "__main__":
    sys.exit(main())
