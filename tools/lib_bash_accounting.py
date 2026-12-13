"""Census scores and known differences: neither can make a failed case pass."""
import re

from lib_bash_oracle import Refused


COUNTS = ("identical", "differing", "blocked", "not-run", "mixed", "unstable", "known-different")
DISPOSITIONS = {"accepted-boundary", "not-yet-implemented", "bug", "oracle-build-specific"}
ID = re.compile(r"[a-z0-9][a-z0-9.-]*")
SHA = re.compile(r"[a-f0-9]{64}")
HEX = re.compile(r"(?:[a-f0-9]{2})*")


def text(value):
    return isinstance(value, str) and bool(value.strip())


def unique_text_list(values):
    return (isinstance(values, list) and all(text(value) for value in values)
            and len(values) == len(set(values)))


def validate_ledger(ledger, manifests):
    if ledger["schema"] != 1 or not isinstance(ledger["entries"], list):
        raise Refused("ledger schema must be 1 with an entries list")
    index = {}
    surfaces = {manifest["surface"] for manifest in manifests}
    fields = {"id", "surfaces", "platforms", "locales", "domain", "reproducer", "status",
              "observed", "reason", "severity", "workaround", "prerequisite", "disposition", "cases"}
    for entry in ledger["entries"]:
        name = entry["id"]
        if not ID.fullmatch(name) or name in index or set(entry) != fields:
            raise Refused(f"ledger: invalid, duplicate or incomplete entry {name!r}")
        for key in ("surfaces", "platforms", "locales", "cases"):
            if not unique_text_list(entry[key]) or (key != "cases" and not entry[key]):
                raise Refused(f"ledger {name}: invalid {key}")
        if not set(entry["surfaces"]) <= surfaces:
            raise Refused(f"ledger {name}: unknown affected surface")
        if entry["domain"] not in ("documented", "unspecified") or entry["disposition"] not in DISPOSITIONS:
            raise Refused(f"ledger {name}: unclassified domain or disposition")
        for key in ("reason", "severity", "reproducer"):
            if not text(entry[key]):
                raise Refused(f"ledger {name}: missing {key}")
        for key in ("workaround", "prerequisite"):
            if entry[key] is not None and not text(entry[key]):
                raise Refused(f"ledger {name}: invalid {key}")
        observed = entry["observed"]
        if entry["status"] == "planned":
            if observed is not None or entry["cases"]:
                raise Refused(f"ledger {name}: planned entry cannot claim observed executions")
        elif entry["status"] == "unresolved":
            if (not isinstance(observed, dict) or set(observed) != {"bash", "pelt"}
                    or not all(text(value) for value in observed.values()) or observed["bash"] == observed["pelt"]):
                raise Refused(f"ledger {name}: missing distinct observed outcomes")
        else:
            raise Refused(f"ledger {name}: unknown status")
        index[name] = entry
    for manifest in manifests:
        refs = [ref["id"] for ref in manifest["known_differences"]]
        if len(refs) != len(set(refs)):
            raise Refused(f"ledger: duplicate links from {manifest['surface']}")
        for name in refs:
            if name not in index or manifest["surface"] not in index[name]["surfaces"]:
                raise Refused(f"ledger: {manifest['surface']} has a missing or misapplied link: {name}")
    return index


def diff_verdict(mismatch, case, difference, ledger):
    if not mismatch:
        if difference is not None:
            raise Refused(f"{case}: now matches; update the ledger link {difference}")
        return "pass"
    entry = ledger.get(difference)
    if not entry or entry["status"] != "unresolved" or case not in entry["cases"]:
        raise Refused(f"{case}: deterministic mismatch ({', '.join(mismatch)}) needs an unresolved ledger entry")
    return "known-different"  # A separate, nonpassing result.


def check_outcome(outcome):
    if (not isinstance(outcome, dict) or type(outcome.get("status")) is not int or outcome.get("timed_out") is not False
            or not all(isinstance(outcome.get(key), str) and HEX.fullmatch(outcome[key]) is not None
                       for key in ("stdout_hex", "stderr_hex")) or not isinstance(outcome.get("files"), dict)):
        raise Refused("a completed execution needs raw stdout, stderr, status and file effects")
    for captured in outcome["files"].values():
        if captured is not None and (not isinstance(captured, dict) or set(captured) != {"hex", "mode"}
                                     or not isinstance(captured["hex"], str) or not HEX.fullmatch(captured["hex"])
                                     or not isinstance(captured["mode"], str) or not re.fullmatch(r"[0-7]{4}", captured["mode"])):
            raise Refused("invalid captured file bytes or mode")


def classify_runs(runs, source, dependency_kind):
    if not isinstance(runs, dict) or set(runs) != {"bash", "pelt"}:
        raise Refused("need executions under both shells")
    mixed = False
    outcomes = {}
    for shell, attempts in runs.items():
        if not isinstance(attempts, list) or len(attempts) < 2:
            raise Refused(f"{shell}: need repeat executions")
        results = []
        for run in attempts:
            if run["action"] != "execute":
                raise Refused(f"{shell}: must execute, not only parse")
            if run["source_sha256"] != source:
                raise Refused(f"{shell}: did not execute the original source")
            if run["dependencies"] != dependency_kind:
                raise Refused(f"{shell}: wrong dependency class")
            argv, options = run["argv"], run["options"]
            if (not isinstance(argv, list) or not argv or not all(isinstance(arg, str) for arg in argv)
                    or not isinstance(options, dict) or options.get("posix") is not False
                    or type(run["nested_bash"]) is not bool):
                raise Refused(f"{shell}: missing executed argv, default mode or interpreter evidence")
            check_outcome(run["outcome"])
            results.append((argv, options, run["outcome"], run["nested_bash"]))
            mixed |= shell == "pelt" and run["nested_bash"]
        outcomes[shell] = results
    if mixed:
        return "mixed"
    if any(any(result != results[0] for result in results) for results in outcomes.values()):
        return "unstable"
    return "identical" if outcomes["bash"][0][2] == outcomes["pelt"][0][2] else "differing"


def census_report(inventory, rows, *, ledger=None):
    """Partition a fixed inventory, not whatever rows an execution returned.

    Scanner coverage and fixture-backed agreement are independent counts.
    C1 exercises this with synthetic records, not an uploaded script census.
    """
    by_id = {}
    for row in rows:
        name = row["id"]
        if not ID.fullmatch(name.lower()) or name in by_id:
            raise Refused(f"duplicate or invalid census ID: {name}")
        by_id[name] = row
    if not inventory or set(inventory) != set(by_id):
        raise Refused("census inventory differs from the fixed denominator")
    groups = {group: dict.fromkeys((*COUNTS, "total", "fixture-identical", "predicted"), 0)
              for group in ("all", "living", "evidence")}
    for name, frozen in inventory.items():
        row = by_id[name]
        stratum, source = frozen["stratum"], frozen["sha256"]
        if stratum not in ("living", "evidence") or not SHA.fullmatch(source):
            raise Refused(f"{name}: invalid frozen inventory identity")
        status = row["status"]
        if status not in COUNTS or type(row["predicted"]) is not bool:
            raise Refused(f"{name}: unclassified result or scanner prediction")
        if status in ("blocked", "not-run"):
            if not text(row.get("reason")) or "runs" in row:
                raise Refused(f"{name}: {status} requires a reason, not executed results")
        else:
            classified = classify_runs(row.get("runs"), source, "real")
            if status == "known-different" and classified == "differing":
                classified = diff_verdict(["execution"], name, row.get("difference"), ledger or {})
            if status != classified:
                raise Refused(f"{name}: claims {status}, but real executions show {classified}")
        fixture = ("fixture_runs" in row and classify_runs(row["fixture_runs"], source, "fixture") == "identical")
        for group in (groups["all"], groups[stratum]):
            group["total"] += 1
            group[status] += 1
            group["fixture-identical"] += int(fixture)
            group["predicted"] += int(row["predicted"])
    return groups
