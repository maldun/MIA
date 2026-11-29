"""
The managed Ollama start pulls the configured models (G-V4.TINY T-04, D-813 (3), REQ-RUN-056 on the `ollama_managed: true` path): version, version_light and
version_tiny, each once, None skipped. `subprocess.Popen` is recorded; nothing is started.
Run with: /home/maldun/prog/Python/venvs/mia312/bin/python tests/test_install_lama.py
"""
import importlib.util
import os
import sys
import unittest
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)


def load_install_lama():
    """the script parses its command line on import: give it a config file name"""
    spec = importlib.util.spec_from_file_location("install_lama", os.path.join(REPO, "install_lama.py"))
    module = importlib.util.module_from_spec(spec)
    with mock.patch.object(sys, "argv", ["install_lama.py", "setup_cfg.json"]):
        spec.loader.exec_module(module)
    return module


class ManagedPull(unittest.TestCase):
    def pulled(self, **cfg):
        install_lama = load_install_lama()
        with mock.patch.object(install_lama.subprocess, "Popen") as popen:
            install_lama.start_ollama(docker="podman", **cfg)
        return [call.args[0][-1] for call in popen.call_args_list]

    def test_the_tiny_model_is_pulled_after_the_others(self):
        """REQ-RUN-056: with version_tiny set, the managed start pulls it after version and version_light.

        Example: start_ollama(version="big:26b", version_light="small:12b", version_tiny="tiny:3b") -> pulls big:26b, small:12b, tiny:3b
        """
        # Given / When: all three models configured
        names = self.pulled(version="big:26b", version_light="small:12b", version_tiny="tiny:3b")
        # Then
        self.assertEqual(names, ["big:26b", "small:12b", "tiny:3b"])

    def test_without_version_tiny_nothing_more_is_pulled(self):
        """REQ-RUN-056: version_tiny missing or None pulls only the configured ones.

        Example: start_ollama(version="big:26b", version_light="small:12b", version_tiny=None) -> pulls big:26b, small:12b
        """
        self.assertEqual(self.pulled(version="big:26b", version_light="small:12b"), ["big:26b", "small:12b"])
        self.assertEqual(self.pulled(version="big:26b", version_light="small:12b", version_tiny=None), ["big:26b", "small:12b"])


if __name__ == "__main__":
    unittest.main()
