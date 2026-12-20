"""Characterization of the code texts the toolbox writes for shipped entries (mia_kokoro/toolbox.py shipped_code, CONTROL_CODE).
The library keeps these texts, so they must not change by a byte. No network, no model. Run with the MIA virtualenv: python tests/test_toolbox_code_text.py
"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from mia_kokoro import toolbox  # noqa: E402

NODES = {'code_known': {'body': {'function': 'describe_data'},
                'id': 'n1',
                'kind': 'code',
                'params': {'hint': {'default': 'h'},
                           'other': {'default': 5},
                           'y': {'type': 'int'}}},
 'code_open_params': {'body': {'function': 'mine'}, 'id': 'n2b', 'kind': 'code'},
 'code_unknown': {'body': {'function': 'mine'},
                  'id': 'n2',
                  'kind': 'code',
                  'params': {'x': {'default': 5}}},
 'model': {'body': {'schema': 'sch', 'system': 'sys', 'template': 'tpl'},
           'id': 'n3',
           'kind': 'model',
           'params': {'k': {'default': 'v'}}},
 'model_retries': {'body': {'retries': 3, 'schema': 'c', 'system': 's', 'template': 't'},
                   'id': 'n3b',
                   'kind': 'model'},
 'script': {'body': {}, 'id': 'n5', 'kind': 'script'},
 'tool': {'body': {}, 'id': 'n4', 'kind': 'tool'}}
GOLDEN = {'code_known': 'ops = common_operations\n'
               '\n'
               "DEFAULTS = {'hint': 'h'}\n"
               '\n'
               '\n'
               'def run(args, settings=None):\n'
               "    return ops.call('describe_data', {**DEFAULTS, **(settings or {}), **args})\n",
 'code_open_params': 'ops = common_operations\n'
                     '\n'
                     'DEFAULTS = {}\n'
                     '\n'
                     '\n'
                     'def run(args, settings=None):\n'
                     "    return ops.call('mine', {**DEFAULTS, **(settings or {}), **args})\n",
 'code_unknown': 'ops = common_operations\n'
                 '\n'
                 "DEFAULTS = {'x': 5}\n"
                 '\n'
                 '\n'
                 'def run(args, settings=None):\n'
                 "    return ops.call('mine', {**DEFAULTS, **(settings or {}), **args})\n",
 'model': 'ops = common_operations\n'
          '\n'
          "DEFAULTS = {'k': 'v'}\n"
          '\n'
          '\n'
          'def stage(inputs, outputs, node):\n'
          "    return ops.model_step('sys', 'tpl', 'sch', {**DEFAULTS, **inputs}, retries=1)\n",
 'model_retries': 'ops = common_operations\n'
                  '\n'
                  'DEFAULTS = {}\n'
                  '\n'
                  '\n'
                  'def stage(inputs, outputs, node):\n'
                  "    return ops.model_step('s', 't', 'c', {**DEFAULTS, **inputs}, retries=3)\n",
 'script': '\n'
           '\n'
           'def run(args):\n'
           "    raise RuntimeError('n5 runs only in the old runner: it has no common function.')\n"
           '\n'
           '\n'
           'def stage(inputs, outputs, node):\n'
           "    raise RuntimeError('n5 runs only in the old runner: it has no common function.')\n",
 'tool': 'ops = common_operations\n'
         '\n'
         '\n'
         'def stage(inputs, outputs, node):\n'
         '    return ops.tool_step(inputs)\n'}
CONTROL_CODE = 'ops = common_operations\n\n\ndef stage(inputs, outputs, node):\n    return ops.control_step(inputs, outputs, node)\n'


class CodeTexts(unittest.TestCase):
    def test_each_kind_of_node_gives_its_code_text(self):
        for name, node in NODES.items():
            with self.subTest(name):
                self.assertEqual(toolbox.shipped_code(node), GOLDEN[name])

    def test_the_controllers_have_one_code_text(self):
        self.assertEqual(toolbox.CONTROL_CODE, CONTROL_CODE)
        self.assertEqual(toolbox.CONTROLS, ("control.branch", "control.map", "control.loop"))

    def test_a_node_without_a_common_function_gives_a_text_that_refuses_with_a_reason(self):
        namespace = {}
        exec(toolbox.shipped_code(NODES["script"]), namespace)
        with self.assertRaisesRegex(RuntimeError, "n5 runs only in the old runner"):
            namespace["run"]({})
        with self.assertRaisesRegex(RuntimeError, "n5 runs only in the old runner"):
            namespace["stage"]({}, {}, {})


if __name__ == "__main__":
    unittest.main()
