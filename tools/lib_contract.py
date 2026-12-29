"""lib_contract: the validator behind tools/contract-test.

It checks documents and a manifest as text and data. It runs no shell, reads
no pelt state, and decides nothing a user can run.
"""
import copy
import hashlib
import json
import re

SURFACE = "bash-core-1"
STARTUP = "--bash-subset=bash-core-1"
STATUSES = ("planned", "implemented", "known-difference")
FAMILIES = ("local", "array", "conditional", "procsub", "builtins", "assignment", "special-parameters", "expansion", "redirection", "arithmetic")
# 0.1.0's changelog section as released; it is history and does not change.
CHANGELOG_0_1_0_SHA256 = "896a2126de2ab895554d569eecd050681672e223fb7f7f7d5dca20c7077ccc65"

# Every feature the first surface must name, so that a manifest cannot pass
# by listing less than the surface.
REQUIRED = [
    "local.scalar-scope", "local.bare-default", "array.indexed", "array.associative",
    "array.subscript-arith", "array.compound-list", "array.append", "array.values", "array.keys",
    "array.length", "array.guards", "array.trim", "array.slice", "array.unset", "array.declare-a",
    "builtin.export-function",
    "array.declare-A", "array.declare-p", "array.readonly", "array.declare-g", "read.array",
    "mapfile.basic", "mapfile.opt-d", "mapfile.opt-n", "mapfile.opt-O", "mapfile.opt-s",
    "mapfile.opt-t", "mapfile.opt-u", "mapfile.opt-C", "mapfile.opt-c", "special.pipestatus",
    "special.time", "special.bash-source", "special.funcname", "special.bash-rematch", "conditional.basic",
    "conditional.nosplit", "conditional.pattern", "conditional.boolean",
    "conditional.arithmetic-operands", "conditional.regex", "procsub.input", "procsub.output",
    "procsub.redirect",
    "source.scalar",
    "assign.scalar-append",
    "special.seconds",
    "special.random",
    "expand.scalar-substring",
    "builtin.echo",
    "redir.here-string",
    "expand.scalar-replacement",
    "expand.scalar-indirection",
    "printf.shell-quote",
    "expand.brace-list",
    "arith.command",
    "arith.for",
    "arith.operators",
    "arith.bases",
    "array.element",
    "array.index-expression",
    "array.indexed-append",
    "array.indexed-keys",
    "array.index-operators",
    "conditional.indexed-elements",
    "array.indexed-slice",
    "array.indexed-unset",
    "array.indexed-nounset",
    "array.indexed-readonly",
    "array.indexed-export",
    "array.indexed-list-guards",
    "array.implicit-declaration",
    "conditional.scalar-arithmetic",
    "procsub.status",
    "procsub.mapfile",
    "builtin.ulimit-core",
    "printf.assign",
    "type.class-and-path",
    "builtin.bypass",
]

REGEX_FEATURES = ("conditional.regex", "special.bash-rematch")


def load_manifest(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def prose_ids(prose):
    """The feature ids the surface document's list names, in order: the first
    column of each table row of the list, in backticks."""
    ids = []
    in_list = False
    for line in prose.splitlines():
        if line.startswith("## "):
            in_list = line.strip() == "## The surface list"
            continue
        m = re.match(r"\|\s*`([A-Za-z0-9.-]+)`\s*\|", line)
        if in_list and m:
            ids.append(m.group(1))
    return ids


def surface_problems(manifest, prose):
    out = []
    if manifest.get("surface") != SURFACE:
        out.append("surface identifier is not %s" % SURFACE)
    if manifest.get("startup") != STARTUP:
        out.append("startup spelling is not %s" % STARTUP)
    if manifest.get("default") != "off":
        out.append("the surface is not off by default")
    for fam in FAMILIES:
        if fam not in manifest.get("families", []):
            out.append("family %s is not named" % fam)
    feats = manifest.get("features", [])
    seen = {}
    for ft in feats:
        fid = ft.get("id", "<no id>")
        seen[fid] = seen.get(fid, 0) + 1
        if ft.get("family") not in FAMILIES:
            out.append("%s: unclassified family %r" % (fid, ft.get("family")))
        st = ft.get("status")
        if st not in STATUSES:
            out.append("%s: unknown status %r" % (fid, st))
        rows = ft.get("rows")
        if not isinstance(rows, list) or not rows or not all(isinstance(r, str) and r for r in rows):
            out.append("%s: no required-row slot" % fid)
        if st == "implemented" and not ft.get("evidence"):
            out.append("%s: claimed implemented with no evidence" % fid)
        if st != "implemented" and ft.get("evidence"):
            out.append("%s: evidence given for a feature that is %s" % (fid, st))
    for fid, n in sorted(seen.items()):
        if n > 1:
            out.append("%s: listed %d times" % (fid, n))
    for fid in REQUIRED:
        if fid not in seen:
            out.append("%s: missing from the manifest" % fid)
    for fid in seen:
        if fid not in REQUIRED:
            out.append("%s: not a feature the surface defines" % fid)
    listed = prose_ids(prose)
    for fid in sorted(set(listed) - set(seen)):
        out.append("%s: in the surface list but not in the manifest" % fid)
    for fid in sorted(set(seen) - set(listed)):
        out.append("%s: in the manifest but not in the surface list" % fid)
    for fid in sorted({x for x in listed if listed.count(x) > 1}):
        out.append("%s: listed more than once in the surface list" % fid)
    pre = {p.get("id"): p for p in manifest.get("prerequisites", [])}
    reg = pre.get("regex-engine-audit")
    if reg is None:
        out.append("the regex-engine prerequisite is not declared")
    else:
        for fid in REGEX_FEATURES:
            if fid not in reg.get("blocks", []):
                out.append("the regex-engine prerequisite does not block %s" % fid)
    if not manifest.get("known_differences"):
        out.append("no known-difference reference")
    later = manifest.get("later_surfaces", [])
    if [s.get("id") for s in later] != ["bash-core-%d" % n for n in range(2, 10)]:
        out.append("later surfaces are not bash-core-2 through bash-core-9 in order")
    oracle = manifest.get("oracle", {})
    if oracle.get("mode") != "default" or oracle.get("version") != "5.3.20-1":
        out.append("the oracle is not default-mode bash 5.3.20-1")
    return out


def negative_fixture_problems(manifest, prose):
    """The validator must refuse each of these damaged copies; a copy it
    accepts is a problem of the validator."""
    out = []
    feats = manifest["features"]

    def drop(m):
        m["features"] = [f for f in m["features"] if f["id"] != "array.associative"]

    def dup(m):
        m["features"].append(copy.deepcopy(m["features"][0]))

    def unclassified(m):
        m["features"][0]["status"] = "maybe"

    def implemented(m):
        # A real feature may already be implemented and carry evidence.
        m["features"][0].update(status="implemented", evidence=[])

    def noslot(m):
        m["features"][0]["rows"] = []

    def stranger(m):
        extra = copy.deepcopy(m["features"][0])
        extra["id"] = "array.unlisted"
        m["features"].append(extra)

    for name, mutate in (("a dropped entry", drop), ("a duplicated entry", dup),
                         ("an unclassified status", unclassified),
                         ("an implemented claim without evidence", implemented),
                         ("a missing row slot", noslot), ("an entry the list lacks", stranger)):
        copy_ = copy.deepcopy(manifest)
        mutate(copy_)
        if not surface_problems(copy_, prose):
            out.append("negative fixture accepted: %s" % name)
    if not feats:
        out.append("the manifest has no features")
    return out


REQUIRED_PROSE = [
    ("the startup spelling", re.escape(STARTUP)),
    ("off by default", r"off by default"),
    ("the sh lock", r"named `sh`.*lock"),
    ("the posix lock", r"`--posix`.*lock|lock.*`--posix`"),
    ("conflicting request rejected before user code", r"conflicts.*rejected before any user code"),
    ("script input", r"script file"),
    ("-c input", r"`-c`"),
    ("streamed input", r"streamed input"),
    ("interactive prompt", r"interactive prompt"),
    ("friendly independence", r"independent of the friendly mode"),
    ("pelt identity", r"still identifies itself as pelt"),
    ("no bash name or version", r"does not answer to the name bash"),
    ("no startup file", r"reads no `\.bashrc`"),
    ("no shebang activation", r"#!/bin/bash` line.*never selects"),
    ("no default activation", r"environment variable or a default startup file never selects"),
    ("default-bash oracle", r"bash 5\.3\.20-1 in its default mode, not `--posix`"),
    ("dash corpus unchanged", r"recorded against dash and `bash --posix`, is unchanged"),
    ("C locale first", r"C locale"),
    ("UTF-8 separate", r"UTF-8.*covered separately"),
    ("no arbitrary byte claim", r"no claim about arbitrary bytes"),
    ("experimental and incomplete", r"planned, experimental and incomplete"),
    ("implemented needs evidence", r"never means the feature works"),
    ("differential corpus", r"differential corpus"),
    ("differences ledger", r"ledger of known differences"),
    ("executed census", r"executed census number"),
    ("three separate measures", r"none replaces another"),
    ("not bash", r"not a claim that pelt is bash"),
]

PRIVATE = [
    ("a ruling number", r"\bR-\d{4}-\d+"),
    ("a home path", r"/Users/|/home/[a-z]"),
    ("a planning path", r"sprints/|planning/|~/lanes"),
    ("a lane id", r"\b(pl|px|sc|tl|pk|wl|fn|yw|r4)\d{2,3}[a-z]?\b"),
]


def nonclaims_problems(prose, changelog, manifest_text):
    out = []
    flat = " ".join(prose.split())
    for label, rx in REQUIRED_PROSE:
        if not re.search(rx, flat):
            out.append("boundary prose lacks %s" % label)
    m = re.search(r"^## 0\.1\.0 .*?(?=^## |\Z)", changelog, re.M | re.S)
    if not m:
        out.append("the 0.1.0 changelog section is gone")
    elif hashlib.sha256(m[0].encode("utf-8")).hexdigest() != CHANGELOG_0_1_0_SHA256:
        out.append("the 0.1.0 changelog section changed")
    for label, text in (("surface document", prose), ("manifest", manifest_text)):
        for what, rx in PRIVATE:
            if re.search(rx, text):
                out.append("%s holds %s" % (label, what))
    return out
