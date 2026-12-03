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
    this test suite run as a script within a Python subprocess forked from the
    active Python process via the standard command-line option ``-m``.

    This unit test also validates that the :mod:`beartype.claw` subpackage
    supports the non-default ``"all"`` value for the :pep:`810`-compliant
    ``${PYTHON_LAZY_IMPORTS}`` environment variable via our private
    :func:`beartype.__init__._init_pep810` function. If this test fails, the
    ``_BEARTYPE_PEP810_HOSTILE_TRG_MODULE_NAMES`` frozen set internally defined
    by that function is the likely culprit; resynchronize the submodule names
    itemized in that set until this test passes.

    See Also
    --------
    https://github.com/beartype/beartype/issues/776
        Resolved issue exercised by this test. So boring. So :mod:`beartype`.
    '''

    # ....................{ IMPORTS                        }....................
    # Defer test-specific imports.
    from beartype._util.os.utilosshell import permute_shell_vars
    from beartype._util.py.utilpyinterpreter import (
        get_interpreter_command_words)
    from beartype_test._util.command.pytcmdrun import (
        run_command_forward_stderr_return_stdout)
    from beartype_test._util.path.pytpathtest import (
        get_test_unit_data_claw_extraprocess_dir)
    from pytest import MonkeyPatch

    # ....................{ LOCALS                         }....................
    # Tuple of all shell words with which to run a data submodule in this test
    # suite as a script within a Python subprocess forked from the active Python
    # process via the standard command-line option "-m".
    PYTHON_ARGS = get_interpreter_command_words() + (
        # Fully-qualified name of this data package with respect to the root
        # directory containing the package.
        '-m', 'executable_package',
    )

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
                # shell=True,
            )

            # Standard output emitted by running that data package's main
            # script, raising an exception on subprocess failure while
            # forwarding all standard error emitted by this subprocess to the
            # standard error file handle of this parent Python process.
            python_stdout = run_command_forward_stderr_return_stdout(
                command_words=PYTHON_ARGS,
                popen_kwargs=popen_kwargs,
            )

            # Assert this output to be the expected output printed by that
            # module.
            assert python_stdout == str(
                len('And sound from the vast earth and ambient air,'))


def test_claw_extraprocess_executable_submodule() -> None:
    '''
    Test an arbitrary :mod:`beartype.claw` import hook against a data submodule
    in this test suite run as a script within a Python subprocess forked from
    the active Python process via the standard command-line option ``-m``.
    '''

    # ....................{ IMPORTS                        }....................
    # Defer test-specific imports.
    from beartype._util.py.utilpyinterpreter import (
        get_interpreter_command_words)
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
    PYTHON_ARGS = get_interpreter_command_words() + (
        # Fully-qualified name of this data submodule with respect to the root
        # directory containing the package containing this submodule.
        '-m', 'executable_submodule.main_submodule',
    )

    # ....................{ ASSERTS                        }....................
    # Inside the equivalent of the "monkeypatch" fixture...
    with MonkeyPatch.context() as monkeypatch:
        # Temporarily change the current working directory (CWD) to the
        # test-specific root directory containing the data package tested below.
        monkeypatch.chdir(get_test_unit_data_claw_extraprocess_dir())

        # Attempt to...
        try:
            # Standard output emitted by running this this module as a script,
            # raising an exception on subprocess failure while forwarding all
            # standard error emitted by this subprocess to the standard error
            # file handle of this parent Python process.
            python_stdout = run_command_forward_stderr_return_stdout(
                command_words=PYTHON_ARGS)

            # Assert this output to be the expected output printed by this
            # module.
            assert python_stdout == str(float(len(
                'His infancy was nurtured. Every sight')))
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
