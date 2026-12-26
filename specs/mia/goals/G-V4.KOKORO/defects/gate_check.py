"""TR-KOKORO-013: run the core's quality gate and name each tool with findings as a failed check, for tools/plant_defects.py.
Copy to tools/gate_check.py of a throw-away clone of MIA-Kokoro (see README.md)."""
import re
import subprocess
import sys

done = subprocess.run(["bash", "tools/quality_gate.sh"], capture_output=True, text=True)
for name in re.findall(r"^(\S+) +FINDINGS$", done.stdout, re.M):
    print("FAIL: " + name)
if done.returncode:
    print(done.stdout[-3000:] + done.stderr[-1000:])
sys.exit(done.returncode)
