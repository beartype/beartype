#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Test-wide **extraprocess import hook lazy importation integration tests**
(i.e., validating :mod:`beartype.claw` import hooks with respect to
:pep:`810`-compliant **lazy imports** (i.e., imports implicitly deferred until
first use) of the active Python interpreter by the
``${PYTHON_LAZY_IMPORTS}`` environment variable).
'''

# ....................{ IMPORTS                            }....................
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
# WARNING: To raise human-readable test errors, avoid importing from
# package-specific submodules at module scope.
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
import pytest

# ....................{ TESTS                              }....................
def test_claw_lazy_imports(
    monkeypatch: 'pytest.MonkeyPatch', tmp_path: 'pathlib.Path') -> None:
    '''
    Integration test validating :mod:`beartype.claw` import hooks against
    :pep:`810`-compliant **lazy imports** (i.e., imports implicitly deferred
    until first use), enabled process-wide by setting the
    ``${PYTHON_LAZY_IMPORTS}`` environment variable to ``all``.

    Since this environment variable is only read at Python interpreter
    startup, this test spawns a subprocess with that variable set rather than
    merely calling the ``monkeypatch.setenv()`` method in the active process.

    This test exercises the reproducer detailed by issue `#776
    <https://github.com/beartype/beartype/issues/776>`__: under lazy imports,
    *every* import performed by the :mod:`beartype.claw` import machinery is
    itself deferred, including imports forced while the :mod:`beartype`
    codebase is only partially initialized (raising the builtin
    ``ImportCycleError`` exception) *and* imports capturing functions
    subsequently monkey-patched by that machinery (inducing unbounded
    recursion and thus memory exhaustion).
    '''

    # ....................{ IMPORTS                        }....................
    # Defer test-specific imports.
    from beartype._util.py.utilpyinterpreter import (
        get_interpreter_command_words)
    from beartype._util.py.utilpyversion import IS_PYTHON_AT_LEAST_3_15
    from beartype_test._util.command.pytcmdrun import (
        run_command_forward_stderr_return_stdout)

    # ....................{ SKIP                           }....................
    # If the active Python interpreter targets Python <= 3.14, this interpreter
    # supports neither PEP 810 lazy imports *NOR* the "${PYTHON_LAZY_IMPORTS}"
    # environment variable enabling those imports. In this case, skip this
    # test.
    if not IS_PYTHON_AT_LEAST_3_15:
        pytest.skip('PEP 810 lazy imports require Python >= 3.15.')

    # ....................{ LOCALS                         }....................
    # Absolute path of the root directory of a test-specific package to be
    # subjected to a beartype import hook below.
    package_dirname = str(tmp_path)

    # ....................{ FIXTURES                       }....................
    # Write the Python files comprising this package, replicating the minimal
    # reproducer documented by the issue cited above.
    package_dir = tmp_path / 'lazy_pkg'
    package_dir.mkdir()
    package_init_file = package_dir / '__init__.py'
    package_init_file.write_text(
        'from beartype.claw import beartype_this_package\n'
        '\n'
        'beartype_this_package()\n'
    )
    package_submodule_file = package_dir / 'lazy_submod.py'
    package_submodule_file.write_text(
        'def add(x: int, y: int) -> int:\n'
        '    return x + y\n'
    )

    # Python code snippet importing a submodule of that package and asserting
    # both that this importation raises *NO* exception *AND* that the
    # @beartype decorator was successfully applied to a callable of that
    # submodule by that import hook (despite lazy imports being enabled).
    CODE_IMPORT_LAZY_PACKAGE = '''
# Import a submodule of a package registered with a "beartype.claw" import
# hook, implicitly applying the @beartype decorator to that submodule.
from lazy_pkg.lazy_submod import add

# Assert that submodule to have been successfully imported.
assert add(1, 2) == 3

# Assert that submodule to still be type-checked by @beartype (rather than
# silently preserved as is by that import hook).
try:
    add(1, '2')
except Exception:
    pass
else:
    raise AssertionError('beartype.claw import hook inactive under lazy imports.')

# Notify the parent process that this subprocess succeeded.
print('OK')
'''

    # Tuple of all arguments to be passed to the active Python interpreter
    # rerun as an external command.
    PYTHON_ARGS = get_interpreter_command_words() + (
        '-c', CODE_IMPORT_LAZY_PACKAGE)

    # ....................{ ENVIRONMENT                    }....................
    # Temporarily set environment variables such that the subprocess spawned
    # below (in order):
    # * Enables PEP 810 lazy imports for *ALL* imports.
    # * Finds the test-specific package written above.
    monkeypatch.setenv('PYTHON_LAZY_IMPORTS', 'all')
    monkeypatch.setenv('PYTHONPATH', package_dirname)

    # ....................{ PASS                           }....................
    # Run this code isolated to a Python subprocess, raising an exception on
    # subprocess failure while both forwarding all standard error output by
    # this subprocess to the standard error file handle of the active Python
    # process *AND* capturing and returning all subprocess stdout.
    subprocess_stdout = run_command_forward_stderr_return_stdout(
        command_words=PYTHON_ARGS)

    # Assert this subprocess to have succeeded.
    assert subprocess_stdout == 'OK'
