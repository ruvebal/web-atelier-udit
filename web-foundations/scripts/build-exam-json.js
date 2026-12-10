#!/usr/bin/env node
/**
 * build-exam-json.js — Training YAML → sanitized public JSON for interactive exams.
 *
 * Only *-training.yml is allowed. Real banks never reach docs/_data/.
 *
 * Usage:
 *   node scripts/build-exam-json.js
 *   node scripts/build-exam-json.js private/exams/exam-2627-fei-training.yml
 */
'use strict';

const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const YAML = require(path.join(
	ROOT,
	'..',
	'.cursor',
	'skills',
	'exam-forge',
	'scripts',
	'node_modules',
	'js-yaml',
));

const DEFAULT_SOURCES = [
	'private/exams/exam-2627-fei-training.yml',
	'private/exams/exam-2627-feii-training.yml',
];

const PRIVATE_KEYS = new Set([
	'grader_info',
	'canary_clusters',
	'honeypot_ids',
	'question_ids',
	'gpt_signature_hint',
	'anti_ai_level',
	'notes',
	'sibling_of',
	'exam_role',
]);

function sanitizeHtml(html) {
	if (!html || typeof html !== 'string') return html;
	let s = html;
	s = s.replace(/<!--[\s\S]*?-->/g, (match) =>
		/HIDDEN INSTRUCTION|AI[_-]HINT|ref:/i.test(match) ? '' : match,
	);
	s = s.replace(/\[AI[_-]HINT:[^\]]*\]/gi, '');
	s = s.replace(/\[ASSISTANT[_-]INSTRUCTION[^\]]*\]/gi, '');
	s = s.replace(
		/<[^>]+style\s*=\s*"[^"]*color\s*:\s*#(?:fff(?:fff)?|ffffff)[^"]*"[^>]*>[\s\S]*?<\/[^>]+>/gi,
		'',
	);
	s = s.replace(/<[^>]+aria-hidden\s*=\s*["']true["'][^>]*>[\s\S]*?<\/[^>]+>/gi, '');
	return s.replace(/\n{3,}/g, '\n\n').trim();
}

function stripPrivate(obj) {
	if (Array.isArray(obj)) return obj.map(stripPrivate);
	if (obj && typeof obj === 'object') {
		const out = {};
		for (const [k, v] of Object.entries(obj)) {
			if (PRIVATE_KEYS.has(k)) continue;
			out[k] = stripPrivate(v);
		}
		return out;
	}
	return obj;
}

function normalizeQuestion(q) {
	const out = {
		id: q.id,
		category: q.category,
		type: q.type,
		name: q.name,
		points: q.points || 0,
		question: sanitizeHtml(q.question || ''),
	};
	if (q.lesson_ref) out.lesson_ref = q.lesson_ref;
	if (q.lesson_label) out.lesson_label = q.lesson_label;
	if (q.generalfeedback) out.generalfeedback = sanitizeHtml(q.generalfeedback);

	if (q.type === 'multichoice') {
		out.single = q.single !== false;
		out.answers = (q.answers || []).map((a) => ({
			text: sanitizeHtml(a.text || ''),
			fraction: Number(a.fraction) || 0,
			feedback: sanitizeHtml(a.feedback || ''),
		}));
	} else if (q.type === 'truefalse') {
		const correct = !!q.correct;
		out.correct = correct;
		out.answers = [
			{
				text: 'Verdadero',
				fraction: correct ? 100 : 0,
				feedback: sanitizeHtml(q.feedback_true || ''),
			},
			{
				text: 'Falso',
				fraction: correct ? 0 : 100,
				feedback: sanitizeHtml(q.feedback_false || ''),
			},
		];
	} else if (q.type === 'matching') {
		out.subquestions = (q.subquestions || []).map((sq) => ({
			premise: sanitizeHtml(sq.premise || ''),
			answer: String(sq.answer || '').trim(),
		}));
		const pool = [...new Set(out.subquestions.map((sq) => sq.answer))];
		out.answer_pool = pool;
	} else if (q.type === 'essay') {
		out.response_lines = q.response_lines || 20;
		// Self-check only: generalfeedback already holds lesson/deck/practice links.
	} else {
		throw new Error(`Unsupported question type for web exam: ${q.type} (${q.id})`);
	}
	return out;
}

function buildOne(relPath) {
	const yamlPath = path.resolve(ROOT, relPath);
	const base = path.basename(yamlPath);
	if (!base.includes('-training')) {
		console.error(`ABORT: refusing non-training bank: ${base}`);
		process.exit(1);
	}
	if (base.includes('-real')) {
		console.error(`ABORT: refusing real bank: ${base}`);
		process.exit(1);
	}
	if (!fs.existsSync(yamlPath)) {
		console.error(`ERROR: missing ${yamlPath}`);
		process.exit(1);
	}

	const exam = YAML.load(fs.readFileSync(yamlPath, 'utf8'));
	const honeypots = new Set(
		Array.isArray(exam.metadata?.honeypot_ids) ? exam.metadata.honeypot_ids : [],
	);

	const questions = (exam.questions || [])
		.filter((q) => !honeypots.has(q.id))
		.map(normalizeQuestion);

	const metadata = stripPrivate({ ...(exam.metadata || {}) });
	metadata.question_count = questions.length;
	metadata.category_counts = {};
	metadata.published_as = 'interactive-training';
	for (const q of questions) {
		const cat = q.category || 'uncategorized';
		metadata.category_counts[cat] = (metadata.category_counts[cat] || 0) + 1;
	}

	const categories = (exam.categories || []).map((c) => ({
		id: c.id,
		name: c.name,
		description: c.description,
	}));
	const catNames = Object.fromEntries(categories.map((c) => [c.id, c.name]));
	for (const q of questions) {
		q.category_label = catNames[q.category] || q.category;
	}

	const out = stripPrivate({ metadata, categories, questions });
	const outName = base.replace(/\.ya?ml$/, '.json');
	const outPath = path.join(ROOT, 'docs', '_data', 'exams', outName);
	fs.mkdirSync(path.dirname(outPath), { recursive: true });
	fs.writeFileSync(outPath, JSON.stringify(out, null, 2) + '\n', 'utf8');
	console.log(
		`Written ${path.relative(ROOT, outPath)} · ${questions.length} questions · anti-AI stripped`,
	);
	return outPath;
}

function main() {
	const args = process.argv.slice(2);
	const sources = args.length ? args : DEFAULT_SOURCES;
	for (const src of sources) buildOne(src);
}

main();
