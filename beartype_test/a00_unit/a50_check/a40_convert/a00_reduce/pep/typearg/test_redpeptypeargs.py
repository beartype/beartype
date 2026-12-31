#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Beartype :pep:`484`-, :pep:`612`-, and :pep:`646`-compliant **parametrized type
hint reduction** unit tests.

This submodule unit tests the public API of the private
:mod:`beartype._check.convert._reduce._pep.typearg.redpeptypeargs` submodule.
'''

# ....................{ IMPORTS                            }....................
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
# WARNING: To raise human-readable test errors, avoid importing from
# package-specific submodules at module scope.
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

# ....................{ TESTS ~ factory                    }....................
def test_make_hint_typearg_to_hint() -> None:
    '''
    Test the private
    :func:`beartype._check.convert._reduce._pep.typearg.redpeptypeargs._make_hint_typearg_to_hint`
    factory function.
    '''

    # ....................{ IMPORTS                        }....................
    # Defer test-specific imports.
    from beartype.roar import (
        BeartypeDecorHintPep484612646Exception,
        BeartypeDecorHintPep484TypeVarViolation,
    )
    from beartype._check.convert._reduce._pep.typearg.redpeptypeargs import (
        _make_hint_typearg_to_hint)
    from beartype._data.kind.datakindmap import FROZENDICT_EMPTY
    from beartype._util.hint.pep.proposal.pep646.pep646692unpack import (
        make_hint_pep646_tuple_unpacked_prefix)
    from beartype_test.a00_unit.data.pep.data_pep646 import (
        tuple_fixed_empty_unpacked_prefix,
        Ts_unpacked,
        Us_unpacked,
    )
    from beartype_test.a00_unit.data.pep.pep484.data_pep484 import (
        S,
        T,
        U,
        V,
        T_bound_any,
        T_bound_sequence,
        T_constraint_str_or_bytes,
    )
    from pytest import raises

    # ....................{ LOCALS                         }....................
    # List of all valid type parameter mapping cases to be tested, each defined
    # as a 3-tuple "(hint_typeargs, hint_childs, typearg_to_hint_sub)"
    # where:
    # * "hint_typeargs" is the input tuple of one or more type parameters to be
    #   mapped to child hints.
    # * "hint_childs" is the input tuple of zero or more child hints to map
    #   these type parameters to.
    # * "typearg_to_hint_sub" is the output dictionary expected to be
    #   returned from the _make_hint_typearg_to_hint() factory when passed these
    #   input tuples.
    typearg_mappings_valid = [
        # ....................{ PEP 484                    }....................
        # A single PEP 484-compliant type variable maps to a single child hint.
        ((S,), (int,), {S: int}),

        # A single PEP 484-compliant type variable bound to an ignorable hint
        # maps to a single child hint.
        ((T_bound_any,), (bool,), {T_bound_any: bool}),

        # A single PEP 484-compliant type variable bound to an arbitrary type
        # maps to a single child hint satisfying that type.
        ((T_bound_sequence,), (list,), {T_bound_sequence: list}),

        # A single PEP 484-compliant type variable constrained to two or more
        # types maps to a single child hint satisfying at least one of those
        # types.
        (
            (T_constraint_str_or_bytes,),
            (bytes,),
            {T_constraint_str_or_bytes: bytes},
        ),

        # Multiple PEP 484-compliant type variables map to multiple child hints.
        ((T, S,), (float, complex,), {S: complex, T: float}),

        # ....................{ PEP 646                    }....................
        # A single PEP 646-compliant unpacked type variable tuple maps to a
        # single PEP 646-compliant unpacked child tuple hint subscripted by the
        # empty tuple (signifying zero child hints).
        (
            (Ts_unpacked,),
            (),
            {Ts_unpacked: tuple_fixed_empty_unpacked_prefix,},
        ),

        # A PEP 484-compliant type variable followed by a PEP 646-compliant
        # unpacked type variable tuple maps to a single child hint followed by a
        # PEP 646-compliant unpacked child tuple hint subscripted by the empty
        # tuple (signifying zero child hints).
        (
            (T, Ts_unpacked,),
            (int,),
            {T: int, Ts_unpacked: tuple_fixed_empty_unpacked_prefix,},
        ),

        # A PEP 646-compliant unpacked type variable tuple followed by a PEP
        # 484-compliant type variable maps to a PEP 646-compliant unpacked child
        # tuple hint subscripted by the empty tuple (signifying zero child
        # hints) followed by a single child hint.
        #
        # Note that this is simply the reverse order of the type parameters in
        # the prior case, which fascinatingly changes nothing. I'm tired.
        (
            (Ts_unpacked, T,),
            (int,),
            {T: int, Ts_unpacked: tuple_fixed_empty_unpacked_prefix,},
        ),

        # A PEP 484-compliant type variable followed by a PEP 646-compliant
        # unpacked type variable tuple maps to exactly two child hints.
        (
            (T, Ts_unpacked,),
            (str, bytes,),
            {T: str, Ts_unpacked: bytes,},
        ),

        # A PEP 646-compliant unpacked type variable tuple followed by a PEP
        # 484-compliant type variable maps to exactly two child hints.
        #
        # Note that this is simply the reverse order of the type parameters in
        # the prior case, which actually changes something for once. \o/
        (
            (Ts_unpacked, T,),
            (str, bytes,),
            {Ts_unpacked: str, T: bytes,},
        ),

        # Two PEP 484-compliant type variables followed by a PEP 646-compliant
        # unpacked type variable tuple followed by two PEP 484-compliant type
        # variables maps to four or more child hints.
        (
            (S, T, Ts_unpacked, U, V,),
            (bool, int, float, complex, str, bytes,),
            {
                S: bool,
                T: int,
                Ts_unpacked: make_hint_pep646_tuple_unpacked_prefix((
                    float, complex,)),
                U: str,
                V: bytes,
            },
        ),
    ]

    # List of all invalid type parameter mapping cases to be tested, each
    # defined as a 3-tuple "(hint_typeargs, hint_childs, exception_type)" where:
    # * "hint_typeargs" is the input tuple of one or more type parameters to be
    #   mapped to child hints.
    # * "hint_childs" is the input tuple of zero or more child hints to map
    #   these type parameters to.
    # * "exception_type" is the type of output exception expected to be raised
    #   by the _make_hint_typearg_to_hint() factory when passed these input
    #   tuples.
    typearg_mappings_invalid = [
        # ....................{ CORE                       }....................
        # Assert that this factory raises the expected exception when passed
        # *NO* type parameters.
        ((), (bool,), BeartypeDecorHintPep484612646Exception),

        # Assert that this factory raises the expected exception when passed a
        # tuple of type parameters containing a valid type parameter and another
        # arbitrary object that is *NOT* a type variables.
        (
            (S, 'His brother Death. A rare and regal prey',),
            (int, str,),
            BeartypeDecorHintPep484612646Exception,
        ),

        # ....................{ PEP 484                    }....................
        # Assert that this factory raises the expected exception when passed one
        # PEP 484-compliant type variable but *NO* corresponding child hint.
        ((S,), (), BeartypeDecorHintPep484612646Exception),

        # Assert that this factory raises the expected exception when passed
        # more child hints than PEP 484-compliant type variables.
        (
            (S, T,),
            (int, bool, complex,),
            BeartypeDecorHintPep484612646Exception,
        ),

        # Assert that this factory raises the expected violation when passed a
        # child hint violating the bounds of a passed PEP 484-compliant type
        # variable.
        (
            (S, T, T_bound_sequence,),
            (float, complex, int,),
            BeartypeDecorHintPep484TypeVarViolation,
        ),

        #FIXME: Uncomment *AFTER* we generalize this mapper to type-check
        #violations against arbitrarily complex constraints.
        # # Assert that this mapper raises the expected violation when passed a type
        # # hint violating the constraints of a passed type variable.
        # (
        #     (S, T, T_constraint_str_or_bytes,),
        #     (float, complex, ,),
        #     BeartypeDecorHintPep484TypeVarViolation,
        # )

        # ....................{ PEP 646                    }....................
        # Assert that this factory raises the expected exception when passed two
        # PEP 646-compliant unpacked type parameters interspersed with an
        # arbitrary number of PEP 484-compliant type variables.
        (
            (S, Ts_unpacked, Us_unpacked, T,),
            (float, bool,),
            BeartypeDecorHintPep484612646Exception,
        ),
    ]

    # ....................{ PASS                           }....................
    # For each valid type parameter mapping case...
    for typeargs, hint_sub_childs, typearg_to_hint_expected in (
        typearg_mappings_valid):
        # Dictionary mapping these type parameters to child hints.
        typearg_to_hint_sub = _make_hint_typearg_to_hint(
            # Pretend these type parameters parametrized a valid type hint.
            # Since this factory only uses this hint to construct readable
            # exception messages, the value of this hint is irrelevant for
            # testing purposes.
            typearg_to_hint_sub_merged={},
            hintable=None,
            hint=None,
            typeargs=typeargs,
            hint_sub_childs=hint_sub_childs,
            exception_prefix='',
        )

        # Assert that this factory produced the expected output dictionary.
        assert typearg_to_hint_sub == typearg_to_hint_expected

    # ....................{ FAIL                           }....................
    # For each invalid type parameter mapping case...
    for typeargs, hint_sub_childs, exception_type in typearg_mappings_invalid:
        # Assert that this factory raises the expected type of exception when
        # passed these input tuples.
        with raises(exception_type):
            _make_hint_typearg_to_hint(
                typearg_to_hint_sub_merged={},
                hintable=None,
                hint=None,
                typeargs=typeargs,
                hint_sub_childs=hint_sub_childs,
                exception_prefix='',
            )

# ....................{ TESTS ~ reduce                     }....................
def test_reduce_hint_subbed() -> None:
    '''
    Test the private
    :func:`beartype._check.convert._reduce._pep.typearg.redpeptypeargs.reduce_hint_subbed`
    reducer.

    Note that this higher-level reducer is intentionally tested *after* the
    lower-level
    :func:`beartype._check.convert._reduce._pep.typearg.redpeptypeargs._make_hint_typearg_to_hint`
    factory function it internally depends upon.
    '''

    # ....................{ IMPORTS                        }....................
    # Defer test-specific imports.
    from beartype.roar import BeartypeDecorHintPep484612646Exception
    from beartype._check.cls.call.calldataexternal import (
        BEARTYPE_CALL_EXTERNAL_META)
    from beartype._check.convert._reduce._pep.typearg.redpeptypeargs import (
        reduce_hint_subbed)
    from beartype._util.py.utilpyversion import IS_PYTHON_AT_LEAST_3_12
    from beartype_test.a00_unit.data.pep.generic.data_pep484generic import (
        Pep484GenericT)
    from beartype_test.a00_unit.data.pep.pep484.data_pep484 import (
        S,
        T,
    )
    from beartype._util.kind.maplike.utilmapfrozen import FrozenDict
    from pytest import raises
    from typing import Generic

    # ....................{ PEP 484                        }....................
    # Assert that this reducer reduces the PEP 484-compliant "typing.Generic"
    # superclass subscripted by *ONLY* PEP 484-compliant type variables to
    # simply that superclass.
    assert reduce_hint_subbed(
        call_curr=BEARTYPE_CALL_EXTERNAL_META, hint=Generic[S, T]) is Generic

    #FIXME: Refactor both this and the similar following block into simple tuple
    #test cases of the test_make_hint_typearg_to_hint() test defined above. This
    #manual approach here is clumsy, complicated, and fragile. *shrug*
    # Assert that this reducer reduces a PEP 484-compliant generic originally
    # parametrized by one PEP 484-compliant type variable and then subsequently
    # subscripted by one PEP-compliant type hint that is *NOT* a type parameter
    # (and thus *NOT* a PEP 484-compliant type variable) to sanified hint
    # metadata encapsulating the reduction of both:
    # * That generic "Pep484GenericT[int]" to its underlying type
    #   "Pep484GenericT".
    # * That type variable "T" to that non-type variable "int".
    hint_sane = reduce_hint_subbed(
        call_curr=BEARTYPE_CALL_EXTERNAL_META, hint=Pep484GenericT[int])
    assert hint_sane.hint is Pep484GenericT
    assert hint_sane.typearg_to_hint_sub == FrozenDict({T: int})

    # Assert that this reducer reduces a PEP 484-compliant generic originally
    # parametrized by one PEP 484-compliant type variable and then subsequently
    # subscripted by a *DIFFERENT* PEP 484-compliant type variable such that the
    # parent hint of that generic is the same underlying type subscripted by a
    # PEP-compliant type hint that is *NOT* a type parameter (and thus *NOT* a
    # PEP 484-compliant type variable) to sanified hint metadata encapsulating
    # the reduction of both:
    # * That generic "Pep484GenericT[S]" to its underlying type
    #   "Pep484GenericT".
    # * That type variable "T" to that non-type variable "int".
    #
    # Note that this reduction does *NOT* reduce "T" to "S", as would be
    # suggested by a casual reading of this hint. After all, the passed hint
    # "Pep484GenericT[S]" *DOES* superficially map "T" to "S". However, the
    # passed parent hint "Pep484GenericT[int]" already maps "T" to "int", a
    # significantly more concrete fine-grained mapping than the abstract
    # coarse-grained mapping from "T" to "S". Ergo, this edge case is an
    # essential test of this reducer's preference for preserving concrete type
    # parameter mappings (e.g., "T" to "int") over and above any abstract type
    # parameter mappings (e.g., "T" to "S").
    hint_sane = reduce_hint_subbed(
        call_curr=BEARTYPE_CALL_EXTERNAL_META,
        hint=Pep484GenericT[S],
        hint_parent_sane=hint_sane,
    )
    assert hint_sane.hint is Pep484GenericT
    assert hint_sane.typearg_to_hint_sub == FrozenDict({T: int})

    # ....................{ PEP 695                        }....................
    # If the active Python interpreter targets Python >= 3.12 and thus supports
    # PEP 695...
    #
    # Note that PEP 695-compliant type aliases are used here as a reference
    # "subscripted hint", due to being the easiest subscripted hints to define,
    # use, and debug (under Python >= 3.12, anyway). Valid alternatives include:
    # * PEP 484- or 585-compliant subscripted generics, which are considerably
    #   more cumbersome to define.
    if IS_PYTHON_AT_LEAST_3_12:
        # Defer version-specific imports.
        from beartype_test.a00_unit.data.pep.pep695.data_pep695util import (
            unit_test_reduce_hint_subbed_for_pep695)

        # Perform this test.
        unit_test_reduce_hint_subbed_for_pep695()
    # Else, this interpreter targets Python < 3.12 and thus fails to support PEP
    # 695.

    # ....................{ FAIL                           }....................
    # Assert this reducer raises the expected exception when the passed object
    # is *NOT* a PEP 484- or 646-compliant type parameter.
    with raises(BeartypeDecorHintPep484612646Exception):
        reduce_hint_subbed(
            call_curr=BEARTYPE_CALL_EXTERNAL_META,
            hint='In thy devastating omnipotence,',
        )
