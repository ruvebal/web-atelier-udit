/**
 * Shared after-response feedback helpers for exam-forge exporters.
 * Prefer q.generalfeedback; else compose from correct-answer feedback + lesson_ref.
 */

function escapeHtml(str = '') {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function correctAnswerFeedback(q) {
  if (!Array.isArray(q.answers)) return '';
  const hit = q.answers.find((a) => Number(a.fraction) > 0);
  return (hit && hit.feedback) || '';
}

function lessonLinkHtml(q) {
  const href = (q.lesson_ref || '').trim();
  if (!href) return '';
  const label = (q.lesson_label || 'Abrir lección').trim();
  return `<p>Lección: <a href="${escapeHtml(href)}" target="_blank" rel="noopener noreferrer">${escapeHtml(label)}</a></p>`;
}

/**
 * HTML shown after the student responds (Blackboard / Moodle general feedback).
 */
function resolveGeneralFeedback(q) {
  const authored = (q.generalfeedback || '').trim();
  if (authored) return authored;

  const parts = [];
  const explanation = correctAnswerFeedback(q).trim();
  if (explanation) parts.push(`<p>${explanation}</p>`);
  const link = lessonLinkHtml(q);
  if (link) parts.push(link);
  if (q.grader_info && !explanation) {
    // Essays: keep feedback short; grader_info stays for markers.
    const bare = String(q.grader_info)
      .replace(/<!--[\s\S]*?-->/g, '')
      .trim();
    if (bare) parts.push(bare);
  }
  return parts.join('\n').trim();
}

module.exports = {
  resolveGeneralFeedback,
  lessonLinkHtml,
  correctAnswerFeedback,
};
