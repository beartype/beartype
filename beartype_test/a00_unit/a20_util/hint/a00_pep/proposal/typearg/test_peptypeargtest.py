#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Project-wide **type parameter tester** unit tests.

This submodule unit tests the public API of the private
:mod:`beartype._util.hint.pep.proposal.typearg.peptypeargtest` submodule.
'''

# ....................{ IMPORTS                            }....................
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
# WARNING: To raise human-readable test errors, avoid importing from
# package-specific submodules at module scope.
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

# ....................{ TESTS ~ tester                     }....................
def test_is_hint_typearg_unpacked() -> None:
    '''
    Test the private
    :func:`beartype._util.hint.pep.proposal.typearg.peptypeargtest.is_hint_typearg_unpacked`
    tester.
    '''

    # ....................{ IMPORTS                        }....................
    # Defer test-specific imports.
    from beartype._data.typing.datatyping import T
    from beartype._util.hint.pep.proposal.typearg.peptypeargtest import (
        is_hint_typearg_unpacked)
    from beartype_test.a00_unit.data.pep.data_pep612 import P
    from beartype_test.a00_unit.data.pep.data_pep646 import (
        Ts,
        Ts_unpacked,
    )

    # ....................{ PASS                           }....................
    # Assert this tester accepts a PEP 484-compliant type variable.
    assert is_hint_typearg_unpacked(T) is True

    # Assert this tester accepts a PEP 612-compliant parameter specification.
    assert is_hint_typearg_unpacked(P) is True

    # Assert this tester rejects a PEP 646-compliant packed type variable tuple.
    assert is_hint_typearg_unpacked(Ts) is False

    # Assert this tester accepts a PEP 646-compliant unpacked type variable
    # tuple.
    assert is_hint_typearg_unpacked(Ts_unpacked) is True

    # ....................{ FAIL                           }....................
    # Assert this tester rejects an object that is *NOT* a type parameter.
    is_hint_typearg_unpacked(
        'And such too is the grandeur of the dooms')


def test_is_hint_typearg_packed() -> None:
    '''
    Test the private
    :func:`beartype._util.hint.pep.proposal.typearg.peptypeargtest.is_hint_typearg_packed`
    tester.
    '''

    # ....................{ IMPORTS                        }....................
    # Defer test-specific imports.
    from beartype._data.typing.datatyping import T
    from beartype._util.hint.pep.proposal.typearg.peptypeargtest import (
        is_hint_typearg_packed)
    from beartype_test.a00_unit.data.pep.data_pep612 import P
    from beartype_test.a00_unit.data.pep.data_pep646 import (
        Ts,
        Ts_unpacked,
    )

    # ....................{ PASS                           }....................
    # Assert this tester accepts a PEP 484-compliant type variable.
    assert is_hint_typearg_packed(T) is True

    # Assert this tester accepts a PEP 612-compliant parameter specification.
    assert is_hint_typearg_packed(P) is True

    # Assert this tester accepts a PEP 646-compliant packed type variable tuple.
    assert is_hint_typearg_packed(Ts) is True

    # Assert this tester rejects a PEP 646-compliant unpacked type variable
    # tuple.
    assert is_hint_typearg_packed(Ts_unpacked) is False

    # ....................{ FAIL                           }....................
    # Assert this tester rejects an object that is *NOT* a type parameter.
    is_hint_typearg_packed('We have imagined for the mighty dead;')
