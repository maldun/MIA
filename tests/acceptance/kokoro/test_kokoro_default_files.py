"""TC-KOK-020: a second agent works with the core's own files and none of MIA's (G-V4.KOKORO, A-379; REQ-KOK-052, 053, D-1060).
Red until T-24 has moved the files of `specs/mia/goals/G-V4.KOKORO/core-default-files.md` into the core; green and unchanged after it. Scripted model only.
Run with: python tests/acceptance/kokoro/test_kokoro_default_files.py"""
import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
HELPERS = os.path.join(os.path.dirname(os.path.dirname(HERE)), "helpers")
sys.path.insert(0, HELPERS)

import kokoro_core as kc                              # noqa: E402
from markers import mark                              # noqa: E402

SKILLS = ("context_build", "context_build_full", "extract_claims", "extract_claims_rules", "verify_claim", "verify_computable")
PIPELINES = ("context.build", "extract.llm", "extract.rules", "verify.computable", "verify.consistency", "verify.cops", "verify.jury", "verify.number_gate",
             "verify.single", "verify.trial")
NODES = (["check." + n for n in ("arithmetic", "citation", "date_claim", "injection_signals", "number", "quote_in_source", "schedule_overlap", "schema_valid",
                                 "script", "script_web", "unit_conversion", "web_confirm")]
         + ["code." + n for n in ("anchor_claims", "check_chunk", "chunk_document", "collect_record", "describe_data", "experts", "extract_claims_rules",
                                  "flag_document", "gate_abstain", "gate_check_line", "gate_chunk", "gate_evidence", "gate_prepare", "gate_record",
                                  "merge_chunks", "read_document", "sequence", "tally", "tidy_claims")]
         + ["view." + n for n in ("argue", "builder_definitions", "builder_items", "extract_claims", "fix_check_script", "judge", "rebut", "verdict",
                                  "write_check_script")])

OWN_SKILL = """---
name: greet
version: 1
description: "the second agent's own skill"
pipeline: own.rules@1
tools: []
---
"""
OWN_PIPELINE = {"id": "own.rules", "version": 1, "title": "The agent's own pipeline", "description": "Runs a node the core brings.", "goal": "claims",
                "tags": ["own"], "applies_to": {"tasks": ["greet"]}, "cost_class": "cheap", "result": "answer",
                "nodes": [{"id": "rules", "use": "code.extract_claims_rules@1", "wire": {"text": "$input.text"}, "output": "answer"}],
                "status": "tested", "origin": {"by": "manual"}}

# the second agent, in a fresh interpreter whose working folder is empty: it names only its own directories
AGENT = """
import json, os, sys
sys.path.insert(0, sys.argv[1])
import kokoro_core as kc

class T:
    def fail(self, message):
        raise AssertionError(message)

work = os.getcwd()
registry = kc.module("agent_registry")
services = kc.build(T(), work, tables=kc.hello_tables(), parts=[registry.AgentParts("hello", {})],
                    skills_dir=os.path.join(work, "skills"), library_dir=os.path.join(work, "library"))
offered = {"skills": services.core.skills.names(),
           "pipelines": [e["id"] for e in services.core.library.entries("pipeline")],
           "nodes": [e["id"] for e in services.core.library.entries("node")]}
steps = kc.hello_steps(T(), services)
text = {"text": "We know that 12 + 3 = 15."}
runs = {task: services.core.run(task, text, started_by="command").answer for task in ("extract_claims_rules", "greet")}
print(json.dumps({"offered": offered, "steps": steps, "runs": runs}, default=str))
"""


class TheCoresOwnFiles(unittest.TestCase):
    def agent(self):
        """the second agent's results in a folder that holds only its own skill and pipeline"""
        work = tempfile.mkdtemp(prefix="kok-020-")
        os.makedirs(os.path.join(work, "skills"))
        os.makedirs(os.path.join(work, "library", "pipelines", "own.rules"))
        with open(os.path.join(work, "skills", "greet.md"), "w", encoding="utf-8") as fp:
            fp.write(OWN_SKILL)
        with open(os.path.join(work, "library", "pipelines", "own.rules", "1.json"), "w", encoding="utf-8") as fp:
            json.dump(OWN_PIPELINE, fp)
        done = subprocess.run([sys.executable, "-I", "-c", AGENT, HELPERS], capture_output=True, text=True, cwd=work, timeout=300)
        self.assertEqual(done.returncode, 0, done.stderr[-1500:])
        return json.loads(done.stdout.strip().splitlines()[-1])

    @mark.req("REQ-KOK-052")
    def test_an_agent_builds_extracts_and_verifies_without_a_file_of_mia(self):
        """TC-KOK-020 (REQ-KOK-052): with only its own directories an agent builds, confirms and reads a context graph, extracts and verifies.
        Example: the verdict is "supported", at least one item is proposed, 0 items are read before the confirmation and 1 after it."""
        # Given: an agent in an empty folder with a scripted model
        # When: it runs its steps and the rule-based extraction
        seen = self.agent()
        # Then: each step gives its result
        steps = seen["steps"]
        self.assertEqual((steps["verdict"], steps["read_before"], steps["read_after"], steps["evaluated"]), ("supported", 0, 1, 3))
        self.assertGreaterEqual(steps["proposed"], 1)
        self.assertIn("15", json.dumps(seen["runs"]["extract_claims_rules"]))

    @mark.req("REQ-KOK-053")
    def test_the_agents_own_entries_are_offered_beside_the_cores(self):
        """TC-KOK-020 (REQ-KOK-053): the agent gets its own skill and pipeline and every default entry.
        Example: the skills hold "greet" and "verify_claim"; the pipelines hold "own.rules" and "verify.single"."""
        # Given: an agent with one skill and one pipeline of its own
        # When: the core offers its entries and runs the agent's skill
        seen = self.agent()
        # Then: its own and every default entry are there, and its own skill runs
        for kind, expected in (("skills", SKILLS + ("greet",)), ("pipelines", PIPELINES + ("own.rules",)), ("nodes", tuple(NODES))):
            self.assertEqual(sorted(set(expected) - set(seen["offered"][kind])), [], "missing %s" % kind)
        self.assertIn("15", json.dumps(seen["runs"]["greet"]))

    @mark.req("REQ-KOK-052")
    def test_mia_holds_none_of_the_moved_files(self):
        """TC-KOK-020 (REQ-KOK-052, D-1060): each moved file has one home, the core.
        Example: MIA has no skills/verify_claim.md and no library/pipelines/verify.single."""
        # Given: the list of the moved files
        moved = ["skills/%s.md" % s for s in SKILLS] + ["library/pipelines/" + p for p in PIPELINES] + ["library/nodes/" + n for n in NODES]
        moved.append("library/source_trust.json")
        # When: MIA's folders are looked at / Then: none of them is there
        self.assertEqual([path for path in moved if os.path.exists(os.path.join(kc.REPO, path))], [])


if __name__ == "__main__":
    unittest.main()
