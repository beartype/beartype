#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
**Import hook lazy importation integration tests** (i.e., validating
:mod:`beartype.claw` import hooks under :pep:`810`-compliant global lazy
imports via the ``${PYTHON_LAZY_IMPORTS}`` environment variable).
'''

# ....................{ IMPORTS                            }....................
import pytest

# ....................{ TESTS                              }....................
def test_claw_lazyimport_all(tmp_path) -> None:
    '''
    Test that a package hooked by :func:`beartype.claw.beartype_this_package`
    is importable *and* still type-checked in a subprocess running under
    ``PYTHON_LAZY_IMPORTS=all``, which previously recursed infinitely in
    :func:`beartype.claw._importlib.clawimpcache.cache_from_source_beartype`
    (see issue #776).

    Parameters
    ----------
    tmp_path : pathlib.Path
        Temporary directory unique to this test.
    '''

    # Defer test-specific imports.
    from beartype._util.py.utilpyversion import IS_PYTHON_AT_LEAST_3_15
    from os import environ
    from subprocess import run
    from sys import executable

    # If the active Python interpreter does *NOT* support PEP 810, skip.
    if not IS_PYTHON_AT_LEAST_3_15:
        pytest.skip('PEP 810 requires Python >= 3.15.')

    # Minimal package hooked by beartype.claw.
    package_dir = tmp_path / 'lazyclawpkg'
    package_dir.mkdir()
    (package_dir / '__init__.py').write_text(
        'from beartype.claw import beartype_this_package\n'
        'beartype_this_package()\n'
    )
    (package_dir / 'mod.py').write_text(
        'def add(x: int, y: int) -> int:\n'
        '    return x + y\n'
    )

    # Subprocess code that both imports the package and verifies that
    # type-checking is active.
    code = (
        'import lazyclawpkg.mod as m\n'
        'assert m.add(1, 2) == 3\n'
        'from beartype.roar import BeartypeCallHintParamViolation\n'
        'try:\n'
        '    m.add(1, "x")\n'
        'except BeartypeCallHintParamViolation:\n'
        '    pass\n'
        'else:\n'
        '    raise SystemExit("type violation not raised")\n'
    )

    # Run that code under global lazy imports.
    completed = run(
        [executable, '-c', code],
        cwd=str(tmp_path),
        env={**environ, 'PYTHON_LAZY_IMPORTS': 'all', 'PYTHONPATH': str(tmp_path)},
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert completed.returncode == 0, completed.stderr
