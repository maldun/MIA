"""
The model steps of the review workflow (A-18, REQ-WFM-028) as the functions ReviewRun wants. run_skill(name, inputs) runs a skill and gives its answer (a mapping), as in
memory_records.memory_hooks; nothing here talks to a model itself. The skills are review_keywords, review_abstract, review_section and review_full.

  M1  a section is cut to max_chars (about half of the context, RV2) and at most max_sections sections are read; the rest of the text is not sent to a model
  M2  the answers are returned as they are, except that the age ('outdated') is decided from the dates (_check_age): values and quotes are checked by review_stages (check_judgement, check_full), not here
"""

import datetime
import re

from . import review_stages

CODES = ("off_topic", "outdated", "wrong_type", "language")


def criteria_text(criteria):
    return "\n".join("- %s: %s" % (c["code"], c["text"]) for c in criteria)


def _age_window(criteria, review_date):
    """-> (year, month) of the oldest date still inside the 'outdated' window, or None when the criterion names no number of years or no review date is known"""
    text = next((c.get("text", "") for c in criteria if c.get("code") == "outdated"), "")
    found = re.search(r"(\d+)\s*years?", text)
    try:
        day = datetime.date.fromisoformat(str(review_date)[:10])
    except ValueError:
        return None
    return (day.year - int(found.group(1)), day.month) if found else None


def _check_age(answer, work_date, window):
    """The 12B used 'outdated' as a loose reason (screening spike 2026-12-21), so the age is decided from the dates: a work inside the window is never
    'outdated', a work outside it always is. A year without a month counts as inside through its whole year (benefit of the doubt)."""
    match = re.match(r"(\d{4})(?:-(\d{2}))?", str(work_date or ""))
    if not window or not match:
        return answer
    inside = (int(match.group(1)), int(match.group(2) or 12)) >= window
    if inside and answer.get("decision") == "exclude" and answer.get("reason") == "outdated":
        grade_ok = (answer.get("grade") or 0) >= 2
        return {**answer, "decision": "include" if grade_ok else "exclude", "reason": "" if grade_ok else "off_topic", "age_checked": True}
    if not inside and answer.get("decision") != "exclude":
        return {**answer, "decision": "exclude", "reason": "outdated", "age_checked": True}
    return answer


def plan_keywords(run_skill, question):
    """-> ({concept: [keyword]}, [{"code", "text"}]) from the skill review_keywords; criteria with a code outside CODES are dropped"""
    answer = run_skill("review_keywords", {"question": question})
    concepts = {c["name"]: list(c["keywords"]) for c in answer.get("concepts", [])}
    return concepts, [c for c in answer.get("criteria", []) if c.get("code") in CODES]


def make_screeners(run_skill, question, criteria, max_chars=6000, max_sections=12, review_date=None):
    """-> (screen_abstract(work), screen_full(work, text)) for ReviewRun.
    review_date: the date 'outdated' counts back from (the request's cut-off); without it the model guesses today"""
    listed = criteria_text(criteria)
    if review_date:
        listed += "\nReview date: %s (criteria about age count back from this date)" % review_date

    window = _age_window(criteria, review_date)

    def screen_abstract(work):
        date = work.get("date") or str(work.get("year") or "")
        answer = run_skill("review_abstract", {"question": question, "criteria": listed, "title": work.get("title") or "", "date": date, "abstract": work.get("abstract") or ""})
        return _check_age(answer, date, window)

    def screen_full(work, text):
        sections, notes = [], []
        for part in text.get("sections", [])[:max_sections]:
            answer = run_skill("review_section", {"question": question, "section": part.get("name", ""), "text": part.get("text", "")[:max_chars]})
            sections.append(answer)
            notes.append("%s: grade %s, %s" % (part.get("name", ""), answer.get("grade"), answer.get("statement", "")))
        final = run_skill("review_full", {"question": question, "criteria": listed, "abstract_statement": work.get("abstract_statement", ""),
                                          "section_notes": "\n".join(notes) or "(no sections)", "conclusion": text.get("conclusion", "")[:max_chars]})
        return {**final, "sections": sections}

    return screen_abstract, screen_full


def make_summarizer(run_skill, question, max_works=30):
    """-> summarize(report) for ReviewRun: the skill review_summary gets the figures made by code, the works that were not excluded (id | grade | eligibility | notes) and the keywords
    without an included work; review_stages.check_summary then removes whatever cites a work that is not in the report"""
    def summarize(report):
        figures = review_stages.coverage_figures(report)
        kept = sorted((w for w in report["works"] if w["decision"] != "exclude"), key=lambda w: -w["grade"])
        lines = ["%s | %s | %s | %s" % (w["doi"] or w["title"], w["grade"], w["decision"], " ".join(w["notes"])[:300]) for w in kept[:max_works]]
        if len(kept) > max_works:                              # the prompt must fit the context (about 10 000 characters of works): the best graded come first
            lines.append("(%d more works with lower grades are not listed)" % (len(kept) - max_works))
        return run_skill("review_summary", {"question": question, "figures": "; ".join("%s: %s" % item for item in figures.items()), "works": "\n".join(lines) or "(none)",
                                            "gap_keywords": ", ".join(report["gaps"]) or "(none)"})
    return summarize


MAX_CORE_WORDS = 2


def checked_core_term(second, question, first):
    """the second look is taken only when it is a short phrase of the question; else the first word of the first answer (a small model keeps adding the aspect: "DevOps capabilities")"""
    second = (second or "").strip()
    if second and len(second.split()) <= MAX_CORE_WORDS and second.lower() in question.lower():
        return second
    words = (first or "").split()
    return words[0] if words else second


def plan_keyword_plan(run_skill, question):
    """-> {"core_term", "concepts", "criteria"} from the skill review_keywords (G-V4.CTXQUALITY S1a, REQ-CTQ-054); the plan_keywords result is reused as it is.
    The core term gets a second look by review_core_term and a code check"""
    answer = run_skill("review_keywords", {"question": question})
    concepts, criteria = plan_keywords(lambda name, inputs: answer, question)
    first = (answer.get("core_term") or "").strip()
    second = run_skill("review_core_term", {"question": question, "first": first}).get("core_term", "") if first else ""
    return {"core_term": checked_core_term(second, question, first), "concepts": concepts, "criteria": criteria}
