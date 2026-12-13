#!/usr/bin/env node
/**
 * YAML → Canvas QTI 1.2 exporter (exam-forge)
 *
 * Emits the same package shape Canvas itself produces under
 * Settings → Export Course Content → Quiz (QTI 1.2, "non-CC" flavour), which is
 * what Canvas's "QTI .zip file" importer round-trips most faithfully:
 *
 *   imsmanifest.xml                     (IMS CP 1.1, resources at root)
 *   <quiz-ident>/<quiz-ident>.xml       (questestinterop → assessment → section → items)
 *   <quiz-ident>/assessment_meta.xml    (Canvas quiz settings: points, time limit, shuffle…)
 *   non_cc_assessments/                 (empty, as in Canvas exports)
 *
 * Each <item> carries Canvas metadata (question_type, points_possible,
 * original_answer_ids) so points and types survive the import. Imports into
 * Classic Quizzes; Canvas can also import the same zip as a New Quiz when the
 * institution has that option enabled.
 *
 * Accepted sources (auto-detected):
 *   - exam-forge YAML  (metadata / categories / questions)      → FE-I, FE-II, any course
 *   - dc-question-bank/v1 YAML (schema: dc-question-bank/v1)     → Digital Creativity (UEM)
 *   - ct-question-bank/v1 YAML (schema: ct-question-bank/v1)     → Creativity Techniques (UEM), same shape
 *
 * Type mapping (exam-forge → Canvas):
 *   multichoice single:true  → multiple_choice_question
 *   multichoice single:false → multiple_answers_question
 *   truefalse                → true_false_question
 *   matching                 → matching_question
 *   gapselect                → multiple_dropdowns_question   (native, not degraded)
 *   essay                    → essay_question
 * dc-question-bank/v1: mcq → multiple_choice_question; short / case → essay_question.
 *
 * Essay rubrics (grader_info, DC model answers) never go into the student-visible
 * package: Canvas has no grader-only field. They are written to a sibling
 * <base>-grader-notes.md instead.
 *
 * Usage:
 *   node yaml-to-canvas-qti.js --input=exam.yml --outdir=out/exam-canvas-qti [--zip=out/exam-canvas-qti.zip]
 *   node yaml-to-canvas-qti.js --input=bank.yml --outdir=… --units=I1,I2 --points=mcq:1,short:1,case:2
 *   Options: --title="…"  --time-limit=60  --attempts=1  --no-shuffle  --ids=q001,q002
 *            --lesson-base=https://ruvebal.github.io/digital-creativity-uem   (DC: link each item to its lesson)
 */

const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { execFileSync } = require('child_process');
const yaml = require('js-yaml');
const { resolveInputPath } = require('./resolve-path');
const { normalizePoints } = require('./grade-utils');
const { resolveGeneralFeedback, lessonLinkHtml } = require('./feedback-utils');

const QTI_NS = 'http://www.imsglobal.org/xsd/ims_qtiasiv1p2';
const QTI_XSD = 'http://www.imsglobal.org/xsd/ims_qtiasiv1p2p1.xsd';
const CANVAS_NS = 'http://canvas.instructure.com/xsd/cccv1p0';
const CANVAS_XSD = 'https://canvas.instructure.com/xsd/cccv1p0.xsd';
const CP_NS = 'http://www.imsglobal.org/xsd/imsccv1p1/imscp_v1p1';
const QTI_ASSESSMENT_TYPE = 'imsqti_xmlv1p2';
const LOR_TYPE = 'associatedcontent/imscc_xmlv1p1/learning-application-resource';

const TF_LABELS = {
  es: ['Verdadero', 'Falso'],
  en: ['True', 'False'],
};

// ─── args ────────────────────────────────────────────────────────────────────

function parseArgs(argv = []) {
  const args = { shuffle: true };
  for (const arg of argv) {
    const [key, ...rest] = arg.replace(/^--/, '').split('=');
    const value = rest.join('=');
    switch (key) {
      case 'input': args.input = value; break;
      case 'outdir': args.outdir = value; break;
      case 'zip': args.zip = value; break;
      case 'title': args.title = value; break;
      case 'time-limit': args.timeLimit = Number(value); break;
      case 'attempts': args.attempts = Number(value); break;
      case 'units': args.units = value.split(',').map((s) => s.trim()).filter(Boolean); break;
      case 'ids': args.ids = value.split(',').map((s) => s.trim()).filter(Boolean); break;
      case 'points': args.points = parsePointsSpec(value); break;
      case 'lesson-base': args.lessonBase = value; break;
      case 'no-shuffle': args.shuffle = false; break;
      default: break;
    }
  }
  return args;
}

function parsePointsSpec(spec = '') {
  return spec.split(',').reduce((acc, pair) => {
    const [type, pts] = pair.split(':');
    if (type && pts !== undefined) acc[type.trim()] = Number(pts);
    return acc;
  }, {});
}

// ─── helpers ─────────────────────────────────────────────────────────────────

function escapeXml(str = '') {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function escapeHtmlText(str = '') {
  return String(str).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
}

/** Stable Canvas-style identifier ("g" + 32 hex), derived from content keys. */
function ident(...parts) {
  return 'g' + crypto.createHash('md5').update(parts.join('::')).digest('hex');
}

/** Deterministic integer from a string (used to place DC correct answers). */
function seedOf(str) {
  return parseInt(crypto.createHash('md5').update(String(str)).digest('hex').slice(0, 8), 16);
}

function stripComments(html = '') {
  return String(html).replace(/<!--[\s\S]*?-->/g, '').trim();
}

function asHtmlBlock(html = '') {
  const text = stripComments(html);
  if (!text) return '';
  return /^<(p|ul|ol|div|h[1-6]|blockquote|pre|table|figure)[\s>]/i.test(text) ? text : `<p>${text}</p>`;
}

function mattext(content, html = true) {
  return html
    ? `<mattext texttype="text/html">${escapeXml(content)}</mattext>`
    : `<mattext texttype="text/plain">${escapeXml(content)}</mattext>`;
}

function metaField(label, entry) {
  return `<qtimetadatafield><fieldlabel>${escapeXml(label)}</fieldlabel><fieldentry>${escapeXml(entry)}</fieldentry></qtimetadatafield>`;
}

function formatPoints(points) {
  const value = normalizePoints(points);
  return Number.isInteger(value) ? `${value}.0` : String(value);
}

function itemFeedback(id, html) {
  if (!html) return '';
  return `<itemfeedback ident="${id}"><flow_mat><material>${mattext(html)}</material></flow_mat></itemfeedback>`;
}

const SCORE_DECVAR =
  '<outcomes><decvar maxvalue="100" minvalue="0" varname="SCORE" vartype="Decimal"/></outcomes>';

function generalFbCondition(hasGeneral) {
  return hasGeneral
    ? '<respcondition continue="Yes"><conditionvar><other/></conditionvar><displayfeedback feedbacktype="Response" linkrefid="general_fb"/></respcondition>'
    : '';
}

// ─── source adapters → normalized exam ───────────────────────────────────────
// Normalized question: { id, type (exam-forge type), name, points, question (HTML),
//   answers?, single?, subquestions?, groups?, generalFeedback, graderNotes }

// UEM course banks share one shape: dc-question-bank/v1 (Digital Creativity) and
// ct-question-bank/v1 (Creativity Techniques): units{} + questions[] of mcq/short/case.
const UEM_BANK_COURSES = {
  'dc-question-bank/': 'Digital Creativity',
  'ct-question-bank/': 'Creativity Techniques',
};

function uemBankCourse(doc) {
  if (typeof doc?.schema !== 'string') return null;
  const prefix = Object.keys(UEM_BANK_COURSES).find((p) => doc.schema.startsWith(p));
  return prefix ? UEM_BANK_COURSES[prefix] : null;
}

function isDcBank(doc) {
  return uemBankCourse(doc) !== null;
}

const DC_DEFAULT_POINTS = { mcq: 1, short: 1, case: 2 };

function adaptDcBank(doc, opts) {
  const pointsByType = { ...DC_DEFAULT_POINTS, ...(opts.points || {}) };
  const units = doc.units || {};
  let source = Array.isArray(doc.questions) ? doc.questions : [];
  if (opts.units?.length) source = source.filter((q) => opts.units.includes(q.unit));
  if (opts.ids?.length) source = source.filter((q) => opts.ids.includes(q.id));

  const questions = source.map((q) => {
    const unit = units[q.unit] || {};
    const sourceLine = [q.where, q.ref ? `(${q.ref})` : ''].filter(Boolean).join(' ');
    const base = {
      id: q.id,
      category: q.unit,
      name: `${q.id} · ${unit.slug || q.unit || ''}`.trim(),
      points: pointsByType[q.type] ?? 1,
      question: asHtmlBlock(escapeHtmlText(q.stem || '')),
      lesson_ref: opts.lessonBase && unit.lesson ? `${opts.lessonBase.replace(/\/$/, '')}${unit.lesson}` : '',
    };
    if (q.type === 'mcq') {
      const options = [
        { text: q.answer, fraction: 100 },
        ...(q.distractors || []).map((d) => ({ text: d, fraction: 0 })),
      ];
      // Place the key deterministically (not always first) — shuffle is also on in Canvas.
      const pos = seedOf(q.id) % options.length;
      const [key] = options.splice(0, 1);
      options.splice(pos, 0, key);
      const explanation = sourceLine ? `<p>Source: ${escapeHtmlText(sourceLine)}</p>` : '';
      return {
        ...base,
        type: 'multichoice',
        single: true,
        answers: options.map((o) => ({ ...o, text: String(o.text ?? '') })),
        generalFeedback: [explanation, lessonLinkHtml(base)].filter(Boolean).join('\n'),
        graderNotes: '',
      };
    }
    // short / case → essay, model answer kept for markers only
    return {
      ...base,
      type: 'essay',
      response_lines: q.type === 'case' ? 8 : 3,
      generalFeedback: lessonLinkHtml(base),
      graderNotes: [
        q.answer ? `Model answer: ${String(q.answer).trim()}` : '',
        sourceLine ? `Source: ${sourceLine}` : '',
        q.bloom ? `Bloom: ${q.bloom}` : '',
        q.ra ? `Learning outcome: ${q.ra}` : '',
      ].filter(Boolean).join('\n'),
    };
  });

  const status = doc.status || 'unknown';
  return {
    language: 'en',
    title: opts.title || `${uemBankCourse(doc)} — knowledge test (${doc.phase || 'bank'})`,
    description: `Generated from ${doc.schema} (status: ${status}).`,
    status,
    questions,
  };
}

function adaptExamForge(doc, opts) {
  let source = Array.isArray(doc.questions) ? doc.questions : [];
  if (opts.ids?.length) source = source.filter((q) => opts.ids.includes(q.id));
  const meta = doc.metadata || {};
  const questions = source.map((q) => ({
    ...q,
    question: asHtmlBlock(q.question || ''),
    // Same after-response feedback the Moodle/Blackboard exporters emit — minus
    // essay rubrics, which Canvas would show to students.
    generalFeedback: q.type === 'essay' ? essayStudentFeedback(q) : resolveGeneralFeedback(q),
    graderNotes: q.grader_info ? stripComments(q.grader_info) : '',
  }));
  return {
    language: (meta.language || 'es').toLowerCase().startsWith('en') ? 'en' : 'es',
    title: opts.title || meta.title || 'Exam',
    description: [meta.course, meta.author].filter(Boolean).join(' · '),
    timeLimit: meta.duration_minutes,
    status: 'n/a',
    questions,
  };
}

function essayStudentFeedback(q) {
  const authored = (q.generalfeedback || '').trim();
  if (authored) return authored;
  return lessonLinkHtml(q);
}

// ─── item builders ───────────────────────────────────────────────────────────

function itemShell(q, itemId, canvasType, answerIds, presentationInner, resprocessingInner, feedbackXml, quizId) {
  return (
    `<item ident="${itemId}" title="${escapeXml(q.name || q.id)}">` +
    `<itemmetadata><qtimetadata>` +
    metaField('question_type', canvasType) +
    metaField('points_possible', formatPoints(q.points)) +
    metaField('original_answer_ids', answerIds.join(',')) +
    metaField('assessment_question_identifierref', ident(quizId, 'aq', q.id)) +
    `</qtimetadata></itemmetadata>` +
    `<presentation><material>${mattext(`<div>${q.question}</div>`)}</material>${presentationInner}</presentation>` +
    `<resprocessing>${SCORE_DECVAR}${resprocessingInner}</resprocessing>` +
    feedbackXml +
    `</item>`
  );
}

function buildChoice(q, itemId, quizId, idBase, lang) {
  let answers = q.answers || [];
  let canvasType;
  if (q.type === 'truefalse') {
    const [t, f] = TF_LABELS[lang] || TF_LABELS.es;
    answers = [
      { text: t, fraction: q.correct ? 100 : 0 },
      { text: f, fraction: q.correct ? 0 : 100 },
    ];
    canvasType = 'true_false_question';
  } else {
    canvasType = q.single === false ? 'multiple_answers_question' : 'multiple_choice_question';
  }
  const opts = answers.map((a, i) => ({
    id: String(idBase + i + 1),
    text: String(a.text ?? ''),
    correct: Number(a.fraction) > 0,
    feedback: (a.feedback || '').trim(),
  }));
  if (!opts.some((o) => o.correct)) throw new Error(`${q.id}: no correct answer (fraction > 0)`);

  const cardinality = canvasType === 'multiple_answers_question' ? 'Multiple' : 'Single';
  const labels = opts
    .map((o) => `<response_label ident="${o.id}"><material>${mattext(o.text, false)}</material></response_label>`)
    .join('');
  const presentation = `<response_lid ident="response1" rcardinality="${cardinality}"><render_choice>${labels}</render_choice></response_lid>`;

  const perAnswerFb = opts
    .filter((o) => o.feedback)
    .map(
      (o) =>
        `<respcondition continue="Yes"><conditionvar><varequal respident="response1">${o.id}</varequal></conditionvar><displayfeedback feedbacktype="Response" linkrefid="${o.id}_fb"/></respcondition>`
    )
    .join('');

  let scoring;
  if (cardinality === 'Single') {
    const key = opts.find((o) => o.correct);
    scoring = `<respcondition continue="No"><conditionvar><varequal respident="response1">${key.id}</varequal></conditionvar><setvar action="Set" varname="SCORE">100</setvar></respcondition>`;
  } else {
    const conds = opts
      .map((o) =>
        o.correct
          ? `<varequal respident="response1">${o.id}</varequal>`
          : `<not><varequal respident="response1">${o.id}</varequal></not>`
      )
      .join('');
    scoring = `<respcondition continue="No"><conditionvar><and>${conds}</and></conditionvar><setvar action="Set" varname="SCORE">100</setvar></respcondition>`;
  }

  const fb =
    itemFeedback('general_fb', q.generalFeedback) +
    opts.map((o) => (o.feedback ? itemFeedback(`${o.id}_fb`, asHtmlBlock(o.feedback)) : '')).join('');

  return itemShell(
    q, itemId, canvasType, opts.map((o) => o.id), presentation,
    generalFbCondition(Boolean(q.generalFeedback)) + perAnswerFb + scoring, fb, quizId
  );
}

function buildMatching(q, itemId, quizId, idBase) {
  const subs = q.subquestions || [];
  if (!subs.length) throw new Error(`${q.id}: matching needs subquestions[]`);
  const lefts = subs.map((s, i) => ({ id: String(idBase + i + 1), text: String(s.premise ?? '') }));
  // Unique right-hand options; identical answers share one match id.
  const matchIds = new Map();
  subs.forEach((s, i) => {
    const key = String(s.answer ?? '');
    if (!matchIds.has(key)) matchIds.set(key, String(idBase + 500 + i + 1));
  });
  const matchLabels = [...matchIds.entries()]
    .map(([text, id]) => `<response_label ident="${id}"><material>${mattext(text, false)}</material></response_label>`)
    .join('');
  const presentation = lefts
    .map(
      (l) =>
        `<response_lid ident="response_${l.id}"><material>${mattext(l.text, false)}</material><render_choice>${matchLabels}</render_choice></response_lid>`
    )
    .join('');
  const share = (100 / lefts.length).toFixed(2);
  const scoring = lefts
    .map(
      (l, i) =>
        `<respcondition><conditionvar><varequal respident="response_${l.id}">${matchIds.get(String(subs[i].answer ?? ''))}</varequal></conditionvar><setvar varname="SCORE" action="Add">${share}</setvar></respcondition>`
    )
    .join('');
  return itemShell(
    q, itemId, 'matching_question', lefts.map((l) => l.id), presentation,
    generalFbCondition(Boolean(q.generalFeedback)) + scoring,
    itemFeedback('general_fb', q.generalFeedback), quizId
  );
}

/**
 * gapselect uses Moodle semantics (the existing Moodle exporter is the reference):
 * options are numbered 1..n across all groups in order; [[k]] marks a gap whose
 * correct choice is option k and whose dropdown lists every option in k's group.
 */
function buildDropdowns(q, itemId, quizId, idBase) {
  const flat = [];
  (q.groups || []).forEach((g) => (g.options || []).forEach((opt) => flat.push({ text: String(opt), group: g.group })));
  if (!flat.length) throw new Error(`${q.id}: gapselect needs groups[]`);

  const gaps = [];
  let counter = 0;
  const stem = q.question.replace(/\[\[(\d+)\]\]/g, (_, n) => {
    const k = Number(n);
    const correct = flat[k - 1];
    if (!correct) throw new Error(`${q.id}: [[${k}]] has no matching option`);
    counter += 1;
    const blank = `gap${counter}`;
    const choices = flat
      .map((c, idx) => ({ ...c, idx }))
      .filter((c) => c.group === correct.group)
      .map((c, j) => ({ id: String(idBase + counter * 100 + j + 1), text: c.text, correct: c.idx === k - 1 }));
    gaps.push({ blank, choices });
    return `[${blank}]`;
  });
  if (!gaps.length) throw new Error(`${q.id}: gapselect stem has no [[n]] gaps`);

  const qq = { ...q, question: stem };
  const presentation = gaps
    .map(
      (g) =>
        `<response_lid ident="response_${g.blank}"><material>${mattext(g.blank, false)}</material><render_choice>${g.choices
          .map((c) => `<response_label ident="${c.id}"><material>${mattext(c.text, false)}</material></response_label>`)
          .join('')}</render_choice></response_lid>`
    )
    .join('');
  const share = (100 / gaps.length).toFixed(2);
  const scoring = gaps
    .map((g) => {
      const key = g.choices.find((c) => c.correct);
      return `<respcondition><conditionvar><varequal respident="response_${g.blank}">${key.id}</varequal></conditionvar><setvar varname="SCORE" action="Add">${share}</setvar></respcondition>`;
    })
    .join('');
  const answerIds = gaps.flatMap((g) => g.choices.map((c) => c.id));
  return itemShell(
    qq, itemId, 'multiple_dropdowns_question', answerIds, presentation,
    generalFbCondition(Boolean(q.generalFeedback)) + scoring,
    itemFeedback('general_fb', q.generalFeedback), quizId
  );
}

function buildEssay(q, itemId, quizId) {
  const presentation =
    '<response_str ident="response1" rcardinality="Single"><render_fib><response_label ident="answer1" rshuffle="No"/></render_fib></response_str>';
  const res =
    generalFbCondition(Boolean(q.generalFeedback)) +
    '<respcondition continue="No"><conditionvar><other/></conditionvar></respcondition>';
  return itemShell(q, itemId, 'essay_question', [], presentation, res, itemFeedback('general_fb', q.generalFeedback), quizId);
}

function buildItem(q, quizId, index, lang) {
  const itemId = ident(quizId, 'item', q.id);
  const idBase = (index + 1) * 1000;
  switch (q.type) {
    case 'multichoice':
    case 'truefalse':
      return buildChoice(q, itemId, quizId, idBase, lang);
    case 'matching':
      return buildMatching(q, itemId, quizId, idBase);
    case 'gapselect':
      return buildDropdowns(q, itemId, quizId, idBase);
    case 'essay':
      return buildEssay(q, itemId, quizId);
    default:
      throw new Error(`${q.id}: unsupported type "${q.type}"`);
  }
}

// ─── package writers ─────────────────────────────────────────────────────────

function buildAssessment(exam, quizId, opts) {
  const items = exam.questions.map((q, i) => buildItem(q, quizId, i, exam.language)).join('\n');
  const timeLimit = opts.timeLimit || exam.timeLimit;
  const attempts = opts.attempts || 1;
  return `<?xml version="1.0" encoding="UTF-8"?>
<questestinterop xmlns="${QTI_NS}" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="${QTI_NS} ${QTI_XSD}">
<assessment ident="${quizId}" title="${escapeXml(exam.title)}">
<qtimetadata>${timeLimit ? metaField('qmd_timelimit', String(timeLimit)) : ''}${metaField('cc_maxattempts', String(attempts))}</qtimetadata>
<section ident="root_section">
${items}
</section>
</assessment>
</questestinterop>
`;
}

function buildAssessmentMeta(exam, quizId, opts) {
  const total = exam.questions.reduce((sum, q) => sum + normalizePoints(q.points), 0);
  const timeLimit = opts.timeLimit || exam.timeLimit;
  const attempts = opts.attempts || 1;
  return `<?xml version="1.0" encoding="UTF-8"?>
<quiz identifier="${quizId}" xmlns="${CANVAS_NS}" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="${CANVAS_NS} ${CANVAS_XSD}">
  <title>${escapeXml(exam.title)}</title>
  <description>${escapeXml(exam.description ? `<p>${escapeHtmlText(exam.description)}</p>` : '')}</description>
  <shuffle_answers>${opts.shuffle !== false}</shuffle_answers>
  <scoring_policy>keep_highest</scoring_policy>
  <hide_results></hide_results>
  <quiz_type>assignment</quiz_type>
  <points_possible>${formatPoints(total)}</points_possible>
  <show_correct_answers>false</show_correct_answers>
  <anonymous_submissions>false</anonymous_submissions>
  <could_be_locked>false</could_be_locked>
${timeLimit ? `  <time_limit>${timeLimit}</time_limit>\n` : ''}  <disable_timer_autosubmission>false</disable_timer_autosubmission>
  <allowed_attempts>${attempts}</allowed_attempts>
  <one_question_at_a_time>false</one_question_at_a_time>
  <cant_go_back>false</cant_go_back>
  <available>false</available>
  <one_time_results>false</one_time_results>
  <show_correct_answers_last_attempt>false</show_correct_answers_last_attempt>
  <only_visible_to_overrides>false</only_visible_to_overrides>
  <module_locked>false</module_locked>
  <assignment_overrides>
  </assignment_overrides>
</quiz>
`;
}

function buildManifest(exam, quizId) {
  const metaId = ident(quizId, 'meta');
  const date = new Date().toISOString().slice(0, 10);
  return `<?xml version="1.0" encoding="UTF-8"?>
<manifest identifier="${ident(quizId, 'manifest')}" xmlns="${CP_NS}" xmlns:imsmd="http://www.imsglobal.org/xsd/imsmd_v1p2" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:schemaLocation="${CP_NS} http://www.imsglobal.org/xsd/imscp_v1p1.xsd http://www.imsglobal.org/xsd/imsmd_v1p2 http://www.imsglobal.org/xsd/imsmd_v1p2p2.xsd">
  <metadata>
    <schema>IMS Content</schema>
    <schemaversion>1.1.3</schemaversion>
    <imsmd:lom>
      <imsmd:general>
        <imsmd:title><imsmd:string>${escapeXml(`QTI Quiz Export: ${exam.title}`)}</imsmd:string></imsmd:title>
      </imsmd:general>
      <imsmd:lifeCycle>
        <imsmd:contribute><imsmd:date><imsmd:dateTime>${date}</imsmd:dateTime></imsmd:date></imsmd:contribute>
      </imsmd:lifeCycle>
    </imsmd:lom>
  </metadata>
  <organizations/>
  <resources>
    <resource identifier="${quizId}" type="${QTI_ASSESSMENT_TYPE}">
      <file href="${quizId}/${quizId}.xml"/>
      <dependency identifierref="${metaId}"/>
    </resource>
    <resource identifier="${metaId}" type="${LOR_TYPE}" href="${quizId}/assessment_meta.xml">
      <file href="${quizId}/assessment_meta.xml"/>
    </resource>
  </resources>
</manifest>
`;
}

function buildGraderNotes(exam) {
  const rows = exam.questions.filter((q) => q.graderNotes);
  if (!rows.length) return '';
  return (
    `# Grader notes — ${exam.title}\n\n` +
    'Not part of the Canvas package (Canvas shows item feedback to students). ' +
    'Keep this file private.\n\n' +
    rows.map((q) => `## ${q.id} — ${q.name} (${normalizePoints(q.points)} pt)\n\n${q.graderNotes}\n`).join('\n')
  );
}

function zipDir(dir, zipPath) {
  fs.rmSync(zipPath, { force: true });
  // Same packaging rule as Blackboard: imsmanifest.xml must sit at the zip root.
  execFileSync('zip', ['-r', '-X', '-q', zipPath, '.', '-x', '*.DS_Store'], { cwd: dir });
}

function exportCanvasQti(inputPath, outDir, opts = {}) {
  const doc = yaml.load(fs.readFileSync(inputPath, 'utf8'));
  if (!doc || !Array.isArray(doc.questions)) throw new Error('YAML has no questions[]');

  const exam = isDcBank(doc) ? adaptDcBank(doc, opts) : adaptExamForge(doc, opts);
  if (!exam.questions.length) throw new Error('No questions left after filtering');
  if (isDcBank(doc) && exam.status !== 'approved') {
    console.warn(`⚠️  Source bank status is "${exam.status}" — not for graded use until the professor approves it.`);
  }

  const quizId = ident(path.basename(inputPath), exam.title);
  fs.rmSync(outDir, { recursive: true, force: true });
  fs.mkdirSync(path.join(outDir, quizId), { recursive: true });
  fs.mkdirSync(path.join(outDir, 'non_cc_assessments'), { recursive: true });

  fs.writeFileSync(path.join(outDir, 'imsmanifest.xml'), buildManifest(exam, quizId), 'utf8');
  fs.writeFileSync(path.join(outDir, quizId, `${quizId}.xml`), buildAssessment(exam, quizId, opts), 'utf8');
  fs.writeFileSync(path.join(outDir, quizId, 'assessment_meta.xml'), buildAssessmentMeta(exam, quizId, opts), 'utf8');

  const notes = buildGraderNotes(exam);
  const notesPath = `${outDir.replace(/[\\/]$/, '').replace(/-canvas-qti$/, '')}-grader-notes.md`;
  if (notes) fs.writeFileSync(notesPath, notes, 'utf8');

  const counts = exam.questions.reduce((acc, q) => ((acc[q.type] = (acc[q.type] || 0) + 1), acc), {});
  const total = exam.questions.reduce((s, q) => s + normalizePoints(q.points), 0);
  console.log(`✅ Canvas QTI 1.2 package: ${outDir}`);
  console.log(`   Items: ${exam.questions.length} (${Object.entries(counts).map(([t, n]) => `${t} ${n}`).join(', ')}) · ${total} pts`);
  if (notes) console.log(`   Grader notes (private, not in zip): ${notesPath}`);

  if (opts.zip) {
    zipDir(outDir, path.resolve(opts.zip));
    console.log(`📦 Canvas ZIP: ${path.resolve(opts.zip)}`);
  }
  return { quizId, count: exam.questions.length, total };
}

if (require.main === module) {
  const args = parseArgs(process.argv.slice(2));
  if (!args.input) {
    console.error('Usage: node yaml-to-canvas-qti.js --input=exam.yml [--outdir=dir] [--zip=file.zip]');
    process.exit(1);
  }
  const inputPath = resolveInputPath(args.input, __dirname);
  const base = path.basename(inputPath).replace(/\.ya?ml$/, '');
  const outDir = path.resolve(process.cwd(), args.outdir || `${base}-canvas-qti`);
  try {
    exportCanvasQti(inputPath, outDir, args);
  } catch (error) {
    console.error('❌ Canvas QTI export failed:', error.message);
    process.exit(1);
  }
}

module.exports = { exportCanvasQti, adaptDcBank, adaptExamForge, buildItem };
