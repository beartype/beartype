#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Project-wide **type parameter getter** unit tests.

This submodule unit tests the public API of the private
:mod:`beartype._util.hint.pep.proposal.typearg.peptypeargget` submodule.
'''

# ....................{ IMPORTS                            }....................
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
# WARNING: To raise human-readable test errors, avoid importing from
# package-specific submodules at module scope.
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

# ....................{ TESTS ~ getter                     }....................
def test_get_hint_typearg_packed_name() -> None:
    '''
    Test the private
    :func:`beartype._util.hint.pep.proposal.typearg.peptypeargget.get_hint_typearg_packed_name`
    getter.
    '''

    # ....................{ IMPORTS                        }....................
    # Defer test-specific imports.
    from beartype.roar import BeartypeDecorHintPep484612646Exception
    from beartype._data.typing.datatyping import T
    from beartype._util.hint.pep.proposal.typearg.peptypeargget import (
        get_hint_typearg_packed_name)
    from beartype_test.a00_unit.data.pep.data_pep612 import P
    from beartype_test.a00_unit.data.pep.data_pep646 import Ts
    from pytest import raises

    # ....................{ PASS                           }....................
    # Assert this getter passed a PEP 484-compliant type variable returns the
    # name of this type variable.
    assert get_hint_typearg_packed_name(T) == 'T'

    # Assert this getter passed a PEP 612-compliant parameter specification
    # returns the name of this parameter specification.
    assert get_hint_typearg_packed_name(P) == 'P'

    # Assert this getter passed a PEP 646-compliant type variable tuple returns
    # the name of this type variable tuple.
    assert get_hint_typearg_packed_name(Ts) == 'Ts'

    # ....................{ FAIL                           }....................
    # Assert this getter raises the expected exception when passed an object
    # that is *NOT* a type parameter.
    with raises(BeartypeDecorHintPep484612646Exception):
        get_hint_typearg_packed_name(
            'As with a palsied tongue, and while his beard')
