"""The owner's OpenAlex key (G-V4.CTXQUALITY S1a, REQ-CTQ-050 to 052): read from the keyring, else from a private secret file, and sent as a header.
The key never goes into a URL (the response cache and the web log record URLs) and never into a message."""
import os
import subprocess


def read_key(secret_tool="secret-tool", secret_file="/run/secrets/openalex_key"):
    """-> (key or None, message or None); the message says why a present secret file was not used"""
    try:
        done = subprocess.run([secret_tool, "lookup", "service", "openalex", "user", "mia"], capture_output=True, text=True, timeout=5)
        if done.returncode == 0 and done.stdout.strip():
            return done.stdout.strip(), None
    except (OSError, subprocess.SubprocessError):
        pass                                    # no keyring here: try the file
    try:
        mode = os.stat(secret_file).st_mode & 0o777
    except OSError:
        return None, None
    if mode & 0o077:
        return None, "%s is readable by others (mode %s): it must be 0600, so the OpenAlex key in it is not used" % (secret_file, format(mode, "o"))
    try:
        with open(secret_file, encoding="utf-8") as fp:
            key = fp.read().strip()
    except OSError as exc:
        return None, "%s cannot be read (%s)" % (secret_file, exc.strerror)
    return (key or None), None


def headers(key):
    return {"Authorization": "Bearer %s" % key} if key else {}
