# -*- coding: utf-8 -*-

# Copyright 2026 Amazon.com, Inc. or its affiliates. All Rights Reserved.
#
# Licensed under the Apache License, Version 2.0 (the "License"). You
# may not use this file except in compliance with the License. A copy of
# the License is located at
#
# http://aws.amazon.com/apache2.0/
#
# or in the "license" file accompanying this file. This file is
# distributed on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF
# ANY KIND, either express or implied. See the License for the specific
# language governing permissions and limitations under the License.
import os
import unittest
import warnings

import ebcli


EBCLI_ROOT = os.path.dirname(os.path.abspath(ebcli.__file__))


def _python_sources():
    for directory, _subdirectories, files in os.walk(EBCLI_ROOT):
        for name in sorted(files):
            if name.endswith('.py'):
                yield os.path.join(directory, name)


class TestSourceCompilesCleanly(unittest.TestCase):
    def test_no_module_emits_a_syntax_warning(self):
        """Every ebcli module compiles without a SyntaxWarning.

        Python 3.12+ warns on an invalid escape sequence such as '\\d' in a
        normal string literal, and prints it the first time a user runs `eb`
        (issue #554). A future Python turns it into a SyntaxError.
        """
        offenders = []
        for path in _python_sources():
            with open(path, encoding='utf-8') as source:
                text = source.read()
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter('always')
                compile(text, path, 'exec')
            for warning in caught:
                if issubclass(warning.category, SyntaxWarning):
                    offenders.append(
                        '{}:{}: {}'.format(
                            os.path.relpath(path, EBCLI_ROOT), warning.lineno, warning.message
                        )
                    )
        self.assertEqual([], offenders)
