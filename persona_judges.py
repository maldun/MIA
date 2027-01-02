"""Judge steps of the persona comparison (G-V4.CTXQUALITY, A-415): ShowsJudge and PairJudge (REQ-CTQ-063).

No access, like review_judges: no file, no network, no subprocess; only the `server.chat(model, digest, options, schema, prompt)` the caller
passes in. The answers of the light model are untrusted (TB-review-output): they reach the judge only between the data markers of
review_judges.wrap_output. Persona entries are trusted text and stand outside the markers."""
try:
    import review_judges as rj
except ImportError:      # imported as part of the package
    from . import review_judges as rj

PERSONA_JUDGE_STEPS = {"shows": {"tools": []}, "pair": {"tools": []}}

SHOWS_SCHEMA = {
    "title": "shows",
    "type": "object",
    "properties": {"entries": {"type": "array", "items": {
        "type": "object",
        "properties": {"id": {"type": "string"}, "shown": {"type": "boolean"}, "quote": {"type": "string"}},
        "required": ["id", "shown", "quote"], "additionalProperties": False}}},
    "required": ["entries"],
    "additionalProperties": False,
}
PAIR_SCHEMA = {
    "title": "pair",
    "type": "object",
    "properties": {"verdict": {"enum": ["first", "second", "tie"]}, "reason": {"type": "string", "minLength": 1}},
    "required": ["verdict", "reason"],
    "additionalProperties": False,
}


def shows_verdict(server, entries, answer):
    """one call; {id: {"shown", "quote", "reason"}} for every given entry. "shown" stands only if its quote occurs in the answer."""
    listing = "\n".join("- %s: %s" % (e["id"], e["text"]) for e in entries)
    prompt = ("You check whether an answer of a character shows each entry of her persona in character: the entry is visible in what she says, "
              "not only named.\nEntries:\n%s\n%s\n%s\n"
              "For each entry give its id, whether it is shown, and if shown a quote copied word for word from the answer."
              % (listing, rj._DATA_RULE, rj.wrap_output(answer)))
    reply = rj._ask(server, SHOWS_SCHEMA, prompt)
    rows = reply.get("entries") if reply else None
    if not isinstance(rows, list):
        return {e["id"]: {"shown": False, "quote": "", "reason": "judge reply is not valid"} for e in entries}
    by_id = {r["id"]: r for r in rows if isinstance(r, dict) and "id" in r}
    out = {}
    for e in entries:
        row = by_id.get(e["id"])
        if row is None:
            out[e["id"]] = {"shown": False, "quote": "", "reason": "judge did not mention the entry"}
        elif row.get("shown") is not True:
            out[e["id"]] = {"shown": False, "quote": str(row.get("quote") or ""), "reason": "judge said not shown"}
        else:
            shown, reason = rj.check_quote(answer, {"verdict": "covered", "quote": row.get("quote")})
            out[e["id"]] = {"shown": shown, "quote": str(row.get("quote") or ""), "reason": reason}
    return out


def pair_verdict(server, first_answer, second_answer):
    """one call; "first", "second" or "tie"; an invalid reply counts as "tie" """
    prompt = ("You compare two answers of a character to the same conversation and say which shows more of her persona's entries in character.\n"
              "%s\nFirst answer:\n%s\nSecond answer:\n%s\nAnswer \"first\", \"second\" or \"tie\" with a reason."
              % (rj._DATA_RULE, rj.wrap_output(first_answer), rj.wrap_output(second_answer)))
    reply = rj._ask(server, PAIR_SCHEMA, prompt)
    if reply is None or reply.get("verdict") not in ("first", "second", "tie"):
        return "tie"
    return reply["verdict"]

