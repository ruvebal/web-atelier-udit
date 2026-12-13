#!/usr/bin/env python3
"""Validate a Canvas QTI 1.2 zip produced by yaml-to-canvas-qti.js (or any Canvas-flavoured QTI 1.2 zip).

Standard library only. Three layers, each optional beyond the first:

1. Structural + Canvas checks (always): zip layout, manifest references, well-formed XML,
   QTI 1.2 namespace, unique idents, Canvas question_type / points_possible metadata,
   response/label cross-references, scoring conditions, feedback links, point totals.
2. DTD validation (--dtd=PATH): the assessment XML against the IMS QTI ASI 1.2.1 DTD
   (ims_qtiasiv1p2p1.dtd, shipped in instructure/QTIMigrationTool/schemas/). Needs xmllint.
3. Canvas converter dry run (--canvas-tool=DIR): runs Instructure's QTIMigrationTool
   (the converter Canvas runs on every QTI 1.2 import) and checks it emits one
   QTI 2.1 item per source item. Run it on your own machine; it executes that repo's code.

Usage:
    python3 validate-canvas-qti.py exam-canvas-qti.zip [--dtd=.../ims_qtiasiv1p2p1.dtd] [--canvas-tool=.../QTIMigrationTool]
Exit code: 0 = valid, 1 = errors.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree as ET

CP_NS = {"http://www.imsglobal.org/xsd/imsccv1p1/imscp_v1p1", "http://www.imsglobal.org/xsd/imscp_v1p1"}
QTI_NS = "http://www.imsglobal.org/xsd/ims_qtiasiv1p2"
CANVAS_NS = "http://canvas.instructure.com/xsd/cccv1p0"
Q = f"{{{QTI_NS}}}"

# Types Canvas's QTI 1.2 importer maps natively (canvas-lms lib/cc/qti/qti_items.rb).
CANVAS_TYPES = {
    "multiple_choice_question", "true_false_question", "multiple_answers_question",
    "short_answer_question", "essay_question", "matching_question",
    "multiple_dropdowns_question", "fill_in_multiple_blanks_question",
    "numerical_question", "calculated_question", "file_upload_question", "text_only_question",
}
CHOICE_TYPES = {"multiple_choice_question", "true_false_question", "multiple_answers_question"}
LID_GROUP_TYPES = {"matching_question", "multiple_dropdowns_question"}


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.info: list[str] = []

    def err(self, msg: str) -> None:
        self.errors.append(msg)

    def warn(self, msg: str) -> None:
        self.warnings.append(msg)


class _TagBalance(HTMLParser):
    VOID = {"br", "hr", "img", "input", "meta", "link", "source", "wbr", "col", "area", "base", "embed", "track"}

    def __init__(self) -> None:
        super().__init__()
        self.stack: list[str] = []
        self.problems: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.problems.append(f"unexpected </{tag}>")
            if tag in self.stack:
                while self.stack and self.stack.pop() != tag:
                    pass
        else:
            self.stack.pop()


def html_problems(html: str) -> list[str]:
    parser = _TagBalance()
    parser.feed(html)
    parser.close()
    return parser.problems + [f"unclosed <{t}>" for t in parser.stack]


def meta_fields(item: ET.Element) -> dict[str, str]:
    out = {}
    for field in item.iter(f"{Q}qtimetadatafield"):
        label = (field.findtext(f"{Q}fieldlabel") or "").strip()
        out[label] = (field.findtext(f"{Q}fieldentry") or "").strip()
    return out


def check_item(item: ET.Element, rep: Report) -> float:
    iid = item.get("ident") or "?"
    where = f"item {iid} ({item.get('title', '')})"
    meta = meta_fields(item)
    qtype = meta.get("question_type", "")
    if qtype not in CANVAS_TYPES:
        rep.err(f"{where}: question_type '{qtype}' is not a Canvas type")
    try:
        points = float(meta.get("points_possible", ""))
        if points < 0:
            rep.err(f"{where}: negative points_possible")
    except ValueError:
        rep.err(f"{where}: points_possible missing or not numeric")
        points = 0.0

    pres = item.find(f"{Q}presentation")
    if pres is None:
        rep.err(f"{where}: no <presentation>")
        return points
    stem = pres.find(f"{Q}material/{Q}mattext")
    if stem is None or not (stem.text or "").strip():
        rep.err(f"{where}: empty question text")
    elif stem.get("texttype") == "text/html":
        for p in html_problems(stem.text or ""):
            rep.warn(f"{where}: stem HTML {p}")

    # Responses and their labels.
    responses: dict[str, set[str]] = {}
    for lid in pres.iter(f"{Q}response_lid"):
        labels = {lab.get("ident") for lab in lid.iter(f"{Q}response_label")}
        if not labels:
            rep.err(f"{where}: response_lid {lid.get('ident')} has no choices")
        responses[lid.get("ident")] = labels
    for rstr in pres.iter(f"{Q}response_str"):
        responses[rstr.get("ident")] = set()

    if qtype in CHOICE_TYPES and set(responses) != {"response1"}:
        rep.err(f"{where}: choice questions need exactly one response_lid 'response1'")
    if qtype in LID_GROUP_TYPES and not responses:
        rep.err(f"{where}: {qtype} has no response_lid groups")
    if qtype == "multiple_dropdowns_question":
        for rid in responses:
            blank = rid.removeprefix("response_")
            if f"[{blank}]" not in (stem.text or ""):
                rep.err(f"{where}: dropdown '{blank}' not referenced as [{blank}] in the stem")
    if qtype == "true_false_question" and len(responses.get("response1", ())) != 2:
        rep.err(f"{where}: true/false must have exactly two choices")

    # original_answer_ids must list the choice labels (Canvas keys answers by them).
    original = {a for a in meta.get("original_answer_ids", "").split(",") if a}
    if qtype in CHOICE_TYPES | {"multiple_dropdowns_question"}:
        all_labels = set().union(*responses.values()) if responses else set()
        if original != all_labels:
            rep.warn(f"{where}: original_answer_ids does not match choice idents")

    # Scoring.
    feedback_ids = {fb.get("ident") for fb in item.findall(f"{Q}itemfeedback")}
    sets_score = 0
    correct_keys: set[str] = set()
    for cond in item.iter(f"{Q}respcondition"):
        for ve in cond.iter(f"{Q}varequal"):
            rid = ve.get("respident")
            if rid not in responses:
                rep.err(f"{where}: varequal refers to unknown response '{rid}'")
            elif responses[rid] and (ve.text or "").strip() not in responses[rid]:
                rep.err(f"{where}: varequal value '{ve.text}' is not a choice of '{rid}'")
        for sv in cond.findall(f"{Q}setvar"):
            if sv.get("varname") == "SCORE" and float(sv.text or 0) > 0:
                sets_score += 1
                negated = {n for nt in cond.iter(f"{Q}not") for n in (x.text for x in nt.iter(f"{Q}varequal"))}
                correct_keys |= {(ve.text or "").strip() for ve in cond.iter(f"{Q}varequal")} - negated
        for df in cond.findall(f"{Q}displayfeedback"):
            if df.get("linkrefid") not in feedback_ids:
                rep.err(f"{where}: displayfeedback '{df.get('linkrefid')}' has no itemfeedback")

    if qtype in CHOICE_TYPES:
        if sets_score != 1:
            rep.err(f"{where}: expected one scoring condition, found {sets_score}")
        if qtype != "multiple_answers_question" and len(correct_keys) != 1:
            rep.err(f"{where}: single-answer question must have exactly one key")
        if qtype == "multiple_answers_question" and not correct_keys:
            rep.err(f"{where}: multiple-answers question has no correct choice")
    elif qtype in LID_GROUP_TYPES:
        if sets_score != len(responses):
            rep.err(f"{where}: {len(responses)} groups but {sets_score} scoring conditions")
    elif qtype == "essay_question" and sets_score:
        rep.warn(f"{where}: essay sets SCORE automatically")

    for fb in item.findall(f"{Q}itemfeedback"):
        mt = fb.find(f".//{Q}mattext")
        if mt is not None and mt.get("texttype") == "text/html":
            for p in html_problems(mt.text or ""):
                rep.warn(f"{where}: feedback {fb.get('ident')} HTML {p}")
    return points


def validate_dir(root: Path, rep: Report) -> tuple[Path | None, int]:
    manifest_path = root / "imsmanifest.xml"
    if not manifest_path.is_file():
        rep.err("imsmanifest.xml is not at the zip root (Canvas will not find the package)")
        return None, 0
    try:
        manifest = ET.parse(manifest_path).getroot()
    except ET.ParseError as e:
        rep.err(f"imsmanifest.xml is not well-formed: {e}")
        return None, 0
    ns = manifest.tag[1:].split("}")[0] if manifest.tag.startswith("{") else ""
    if ns not in CP_NS:
        rep.err(f"manifest namespace '{ns}' is not IMS CP 1.1")
    m = f"{{{ns}}}"

    resources = {r.get("identifier"): r for r in manifest.iter(f"{m}resource")}
    assessment_file = None
    for rid, res in resources.items():
        for f in res.findall(f"{m}file"):
            href = f.get("href", "")
            if PurePosixPath(href).is_absolute() or ".." in PurePosixPath(href).parts:
                rep.err(f"resource {rid}: unsafe href {href}")
            elif not (root / href).is_file():
                rep.err(f"resource {rid}: file {href} is missing from the zip")
        for dep in res.findall(f"{m}dependency"):
            if dep.get("identifierref") not in resources:
                rep.err(f"resource {rid}: dependency {dep.get('identifierref')} not declared")
        if res.get("type") == "imsqti_xmlv1p2":
            files = res.findall(f"{m}file")
            if files:
                assessment_file = root / files[0].get("href", "")
    if assessment_file is None:
        rep.err("no resource of type imsqti_xmlv1p2 (the QTI 1.2 assessment)")
        return None, 0

    try:
        qti = ET.parse(assessment_file).getroot()
    except ET.ParseError as e:
        rep.err(f"{assessment_file.name} is not well-formed: {e}")
        return None, 0
    if qti.tag != f"{Q}questestinterop":
        rep.err(f"assessment root is {qti.tag}, expected questestinterop in {QTI_NS}")
        return assessment_file, 0

    assessments = qti.findall(f"{Q}assessment")
    if len(assessments) != 1:
        rep.err(f"expected one <assessment>, found {len(assessments)}")
    items = list(qti.iter(f"{Q}item"))
    if not items:
        rep.err("assessment has no items")
    idents = [i.get("ident") for i in items]
    dupes = {x for x in idents if idents.count(x) > 1}
    if dupes:
        rep.err(f"duplicate item idents: {', '.join(sorted(dupes))}")

    total = 0.0
    types: dict[str, int] = {}
    for item in items:
        total += check_item(item, rep)
        t = meta_fields(item).get("question_type", "?")
        types[t] = types.get(t, 0) + 1

    meta_path = assessment_file.parent / "assessment_meta.xml"
    if meta_path.is_file():
        try:
            quiz = ET.parse(meta_path).getroot()
            declared = quiz.findtext(f"{{{CANVAS_NS}}}points_possible")
            if declared is not None and abs(float(declared) - total) > 1e-6:
                rep.err(f"assessment_meta points_possible {declared} ≠ sum of items {total:g}")
        except ET.ParseError as e:
            rep.err(f"assessment_meta.xml is not well-formed: {e}")
    else:
        rep.warn("no assessment_meta.xml: Canvas will import with default quiz settings")

    rep.info.append(f"{len(items)} items · {total:g} points · " + ", ".join(f"{k} {v}" for k, v in sorted(types.items())))
    return assessment_file, len(items)


def dtd_check(assessment_file: Path, dtd: Path, rep: Report) -> None:
    if not shutil.which("xmllint"):
        rep.warn("xmllint not found: DTD validation skipped")
        return
    # The 1.2 DTD predates namespaces: validate a copy without xmlns / xsi attributes.
    text = assessment_file.read_text(encoding="utf-8")
    text = re.sub(r'\s(xmlns(:\w+)?|xsi:schemaLocation)="[^"]*"', "", text, count=0)
    with tempfile.NamedTemporaryFile("w", suffix=".xml", delete=False, encoding="utf-8") as tmp:
        tmp.write(text)
    proc = subprocess.run(["xmllint", "--noout", "--dtdvalid", str(dtd), tmp.name], capture_output=True, text=True)
    Path(tmp.name).unlink(missing_ok=True)
    if proc.returncode != 0:
        for line in proc.stderr.strip().splitlines()[:20]:
            rep.err(f"DTD: {line}")
    else:
        rep.info.append(f"DTD valid against {dtd.name}")


def canvas_tool_check(root: Path, tool: Path, expected: int, rep: Report) -> None:
    migrate = tool / "migrate.py"
    if not migrate.is_file():
        rep.err(f"--canvas-tool: {migrate} not found")
        return
    with tempfile.TemporaryDirectory() as out:
        cmd = [sys.executable, str(migrate), "--ucvars", "--nogui", "--overwrite", f"--cpout={out}", str(root / "imsmanifest.xml")]
        proc = subprocess.run(cmd, capture_output=True, text=True, cwd=tool)
        if proc.returncode != 0:
            rep.err("QTIMigrationTool failed:\n" + (proc.stdout + proc.stderr)[-2000:])
            return
        produced = [p for p in Path(out).rglob("*.xml") if p.name != "imsmanifest.xml" and "assessmentItem" in p.read_text(encoding="utf-8", errors="ignore")]
        if len(produced) != expected:
            rep.err(f"QTIMigrationTool produced {len(produced)} QTI 2.1 items, expected {expected}")
        else:
            rep.info.append(f"QTIMigrationTool (Canvas's QTI 1.2 converter) produced {len(produced)} items")


def main(argv: list[str]) -> int:
    args = [a for a in argv if not a.startswith("--")]
    opts = dict(a[2:].split("=", 1) for a in argv if a.startswith("--") and "=" in a)
    if len(args) != 1:
        print(__doc__)
        return 1
    target = Path(args[0])
    rep = Report()
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        if target.is_dir():
            root = target
        else:
            try:
                with zipfile.ZipFile(target) as zf:
                    for name in zf.namelist():
                        p = PurePosixPath(name)
                        if p.is_absolute() or ".." in p.parts:
                            rep.err(f"zip entry escapes the package: {name}")
                    if not rep.errors:
                        zf.extractall(root)
            except zipfile.BadZipFile:
                rep.err(f"{target} is not a zip file")
        assessment, count = (None, 0) if rep.errors else validate_dir(root, rep)
        if assessment is not None and "dtd" in opts:
            dtd_check(assessment, Path(opts["dtd"]), rep)
        if assessment is not None and "canvas-tool" in opts and not rep.errors:
            canvas_tool_check(root, Path(opts["canvas-tool"]).resolve(), count, rep)

    print(f"Canvas QTI check: {target}")
    for line in rep.info:
        print(f"  ✓ {line}")
    for w in rep.warnings:
        print(f"  ⚠️  {w}")
    for e in rep.errors:
        print(f"  ❌ {e}")
    print("  RESULT: " + ("FAIL" if rep.errors else "PASS"))
    return 1 if rep.errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
