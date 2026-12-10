#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Beartype **extraprocess import hook unit tests** (i.e., unit tests exercising
:mod:`beartype.claw` import hooks within a Python subprocess forked from the
active Python process).
'''

# ....................{ IMPORTS                            }....................
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
# WARNING: To raise human-readable test errors, avoid importing from
# package-specific submodules at module scope.
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

# ....................{ TESTS                              }....................
def test_claw_extraprocess_executable_package() -> None:
    '''
    Test an arbitrary :mod:`beartype.claw` import hook against a data package in
    this test suite run as a module within a Python subprocess forked from the
    active Python process via the standard command-line option ``-m``.

    Note that, if this test fails with either infinite recursion *or* an
    :exc:`ImportCycleError` exception, see the
    :func:`._run_claw_extraprocess_executable_python_options` docstring for
    further details on the trivial solution.

    See Also
    --------
    https://github.com/beartype/beartype/issues/776
        Issue exercised by this test. So boring. So :mod:`beartype`.
    '''

    # Standard output emitted by running that data package's main script,
    # raising an exception on subprocess failure while forwarding all standard
    # error emitted by this subprocess to the standard error file handle of this
    # parent Python process.
    python_stdout = _run_claw_extraprocess_executable_python_options((
        # Fully-qualified name of this data package with respect to the root
        # directory containing the package.
        '-m', 'executable_package',))

    # Assert this output to be the expected output printed by that module.
    assert python_stdout == str(
        len('And sound from the vast earth and ambient air,'))


def test_claw_extraprocess_executable_submodule_as_module() -> None:
    '''
    Test an arbitrary :mod:`beartype.claw` import hook against a data submodule
    in this test suite run as a module within a Python subprocess forked from
    the active Python process via the standard command-line option ``-m``.

    Note that:

    * If this unit test fails with either infinite recursion *or* an
      :exc:`ImportCycleError` exception, see the
      :func:`._run_claw_extraprocess_executable_python_options` docstring for
      further details on the trivial solution.
    * This unit test superficially resembles our sibling
      :func:`.test_claw_extraprocess_executable_submodule_as_script` unit test
      defined below, but actually tests a distinct edge case. For unknown
      reasons, the semantic behaviour of the problematic :pep:`810`-compliant
      ``PYTHON_LAZY_IMPORT=all`` environment variable value internally tested by
      the lower-level :func:`._run_claw_extraprocess_executable_python_options`
      runner varies depending on whether this unit test passes that runner the
      ``-m`` or ``-c`` command-line option. Both tests are thus required to
      exercise all possible edge cases and guard against horrid regressions.

    See Also
    --------
    https://github.com/beartype/beartype/issues/776
        Issue exhibiting both edge cases detailed above.
    '''

    # Standard output emitted by running this this module as a script, raising
    # an exception on subprocess failure while forwarding all standard error
    # emitted by this subprocess to the standard error file handle of this
    # parent Python process.
    python_stdout = _run_claw_extraprocess_executable_python_options((
        # Fully-qualified name of this data submodule with respect to the root
        # directory containing the package containing this submodule.
        '-m', 'executable_submodule.main_submodule',))

    # Assert this output to be the expected output printed by this module.
    assert python_stdout == str(float(len(
        'His infancy was nurtured. Every sight')))


def test_claw_extraprocess_executable_submodule_as_script() -> None:
    '''
    Test an arbitrary :mod:`beartype.claw` import hook against a data submodule
    in this test suite run as a script within a Python subprocess forked from
    the active Python process via the standard command-line option ``-c``.

    Note that, if this test fails with either infinite recursion *or* an
    :exc:`ImportCycleError` exception, see the
    :func:`._run_claw_extraprocess_executable_python_options` docstring for
    further details on the trivial solution.

    See Also
    --------
    :func:`.test_claw_extraprocess_executable_submodule_as_module`
        Further details.
    https://github.com/beartype/beartype/issues/776
        Issue exercised by this test. So boring. So :mod:`beartype`.
    '''

    # Standard output emitted by running this this module as a script, raising
    # an exception on subprocess failure while forwarding all standard error
    # emitted by this subprocess to the standard error file handle of this
    # parent Python process.
    python_stdout = _run_claw_extraprocess_executable_python_options((
        # Fully-qualified name of this data submodule with respect to the root
        # directory containing the package containing this submodule.
        '-c', '''
# Import the arbitrary callable annotated by trivial PEP-compliant type hints
# defined by this data submodule.
from executable_submodule.main_submodule import and_silence
from beartype.roar import BeartypeCallHintParamViolation
from pytest import raises

# Call this callable with a valid parameter, which then prints that parameter to
# standard output.
and_silence(float(len('See it half finished : but let Autumn bold,')))

# Assert that calling this callable with an invalid parameter raises the
# expected violation.
with raises(BeartypeCallHintParamViolation):
    and_silence('With universal tinge of sober gold,')
''',))

    # Assert this output to be the expected output printed by this module.
    assert python_stdout == str(float(len(
        'See it half finished : but let Autumn bold,')))

# ....................{ PRIVATE ~ commands                 }....................
def _run_claw_extraprocess_executable_python_options(
    python_options: tuple[str]) -> str:
    '''
    Run the passed command testing an arbitrary :mod:`beartype.claw` import hook
    against a data package in this test suite run as a script within a Python
    subprocess forked from the active Python process, raising an exception on
    subprocess failure while both forwarding all standard error of this
    subprocess to the standard error file handle of the active Python process
    *and* capturing and returning all standard output of this subprocess.

    This runner temporarily changes the current working directory (CWD) to the
    test-specific root directory containing the data package to be tested. Ergo,
    the caller need *not* do so.

    This runner also repeatedly runs the passed command under all possible
    values for the :pep:`810`-compliant ``${PYTHON_LAZY_IMPORT}`` environment
    variable -- except ``PYTHON_LAZY_IMPORT=none``, which CPython 3.15.0 appears
    to *not* support despite :pep:`810` explicitly standardizing that value.
    Some values of this environment variable are known to conflict with *all*
    third-party import hooks, including those published by the
    :mod:`beartype.claw` subpackage. Notably:

    * The non-default ``PYTHON_LAZY_IMPORT=all`` value, which implicitly coerces
      *all* non-lazy imports into lazy imports by prefixing *all* import
      statements by the :pep:`810`-compliant ``lazy`` prefix. If the parent unit
      test calling this runner spontaneously either fails to halt (e.g., by
      infinitely recursing) *or* raises the builtin :exc:`ImportCycleError`
      exception, this is almost certainly the culprit. Thankfully, the solution
      is trivial:

      * Identify which existing non-lazy imports in the :mod:`beartype` codebase
        are intolerant of being coerced into lazy imports.
      * Wrap those non-lazy imports in a trivial ``try: .. finally: pass``
        block, which :pep:`810` explicitly detects and then silently refuses to
        coerce into lazy imports. Yup. Python went full bollocks on this one:

            When the global flag is set to "all", all imports at the global
            level of all modules are potentially lazy except for those inside a
            "try" block or any wild card ("from ... import *") import.

    Parameters
    ----------
    python_options : tuple[str]
        Tuple of one or more shell words comprising the arguments to be passed
        to the external command responsible for forking a new Python subprocess
        (e.g., ``/usr/bin/python3.15``).

    Returns
    -------
    str
        All standard output captured from this subprocess, stripped of all
        trailing newlines (as under most POSIX shells) *and* decoded with the
        current locale's preferred encoding (e.g., UTF-8).

    Raises
    ------
    CalledProcessError
        If the subprocess running this command report non-zero exit status.
    '''
    assert isinstance(python_options, tuple), (
        f'{repr(python_options)} not tuple.')
    assert python_options, 'Command options empty.'

    # ....................{ IMPORTS                        }....................
    # Defer test-specific imports.
    from beartype._util.py.utilpyinterpreter import (
        get_interpreter_command_words)
    from beartype._util.os.utilosshell import permute_shell_vars
    from beartype_test._util.command.pytcmdrun import (
        run_command_forward_output,
        run_command_forward_stderr_return_stdout,
    )
    from beartype_test._util.path.pytpathtest import (
        get_test_unit_data_claw_extraprocess_dir)
    from pytest import MonkeyPatch

    # ....................{ LOCALS                         }....................
    # Tuple of all shell words with which to run a data submodule in this test
    # suite as a script within a Python subprocess forked from the active Python
    # process via the standard command-line option "-m".
    PYTHON_ARGS = get_interpreter_command_words() + python_options

    # Tuple of all possible values for the PEP 810-compliant
    # "${PYTHON_LAZY_IMPORT}" environment variable. See also:
    #     https://peps.python.org/pep-0810/#global-lazy-imports-control
    #
    # Note that CPython 3.15 appears to *NOT* support the
    # "PYTHON_LAZY_IMPORT=none" value despite PEP 810 explicitly standardizing
    # that value. *WHATEVAHS*!
    PYTHON_LAZY_IMPORT_VALUES = ('all', 'normal')
    # PYTHON_LAZY_IMPORT_VALUES = ('all', 'none', 'normal')
    # PYTHON_LAZY_IMPORT_VALUES = ('all',)

    # ....................{ ASSERTS                        }....................
    # Inside the equivalent of the "monkeypatch" fixture...
    with MonkeyPatch.context() as monkeypatch:
        # Temporarily change the current working directory (CWD) to the
        # test-specific root directory containing the data package tested below.
        monkeypatch.chdir(get_test_unit_data_claw_extraprocess_dir())

        # For each possible value for the PEP 810-compliant
        # "${PYTHON_LAZY_IMPORT}" environment variable...
        for python_lazy_import_value in PYTHON_LAZY_IMPORT_VALUES:
            # Dictionary of all keyword arguments to be passed to the
            # subprocess.Popen.__init__() method below.
            popen_kwargs = dict(
                # Dictionary of all POSIX-compliant environment variables to run
                # the command below under.
                env=permute_shell_vars(
                    PYTHON_LAZY_IMPORTS=python_lazy_import_value),
            )

            # Attempt to...
            try:
                # Standard output emitted by running that data package's main
                # script, raising an exception on subprocess failure while
                # forwarding all standard error emitted by this subprocess to
                # the standard error file handle of this parent Python process.
                python_stdout = run_command_forward_stderr_return_stdout(
                    command_words=PYTHON_ARGS,
                    popen_kwargs=popen_kwargs,
                )
            # If doing so raised *ANY* exception whatsoever...
            except Exception:
                # Re-run the same module as a script except forward both all
                # standard output *AND* error emitted by this subprocess to the
                # standard output and error file handles of this parent Python
                # process. Doing so significantly improves debuggability in the
                # event of a fatal error.
                run_command_forward_output(command_words=PYTHON_ARGS)

                # Re-raise this exception.
                raise

            # Return this standard output.
            return python_stdout
