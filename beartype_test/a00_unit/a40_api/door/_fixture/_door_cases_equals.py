#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Beartype **Decidedly Object-Oriented Runtime-checking (DOOR) equality fixtures**
(i.e., :mod:`pytest`-specific context managers passed as parameters to unit
tests validating the :mod:`beartype.door.TypeHint.__eq__` dunder method).
'''

# ....................{ IMPORTS                            }....................
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
# WARNING: To raise human-readable test errors, avoid importing from
# package-specific submodules at module scope.
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
from pytest import fixture

# ....................{ FIXTURES ~ equality                }....................
@fixture(scope='session')
def door_cases_equals() -> 'tuple[tuple[object, object, bool]]':
    '''
    Session-scoped fixture returning an iterable of **hint equality cases**
    (i.e., 3-tuples ``(hint_a, hint_b, is_equal)`` describing the equality
    relations between two PEP-compliant type hints), efficiently cached across
    all tests requiring this fixture.

    This iterable is intentionally defined by the return of this fixture rather
    than as a global constant of this submodule. Why? Because the former safely
    defers all heavyweight imports required to define this iterable to the call
    of the first unit test requiring this fixture, whereas the latter unsafely
    performs those imports at pytest test collection time.

    Returns
    -------
    Iterable[Pep484Tuple[object, object, bool]]
        Iterable of one or more 3-tuples ``(hint_a, hint_b, is_equal)``,
        where:

        * ``hint_a`` is the PEP-compliant type hint to be passed as the first
          parameter to the :meth:`beartype.door.TypeHint.__equals__` tester.
        * ``hint_b`` is the PEP-compliant type hint to be passed as the second
          parameter to the :meth:`beartype.door.TypeHint.__equals__` tester.
        * ``is_equal`` is ``True`` only if these hints are equal according to
          that tester.
    '''

    # ..................{ IMPORTS                            }..................
    # Defer fixture-specific imports.
    from beartype._cave._cavefast import NoneType
    from beartype_test.a00_unit.data.pep.generic.data_pep484generic import (
        Pep484GenericSInt,
        Pep484GenericT,
        Pep484GenericTSubclass,
    )
    from collections.abc import (
        Awaitable as Pep585Awaitable,
        Callable as Pep585Callable,
        Iterable as Pep585Iterable,
        Sequence as Pep585Sequence,
    )
    from numbers import Number

    # Intentionally import from "typing" rather than "beartype.typing" to
    # guarantee PEP 484-compliant type hints.
    from typing import (
        Annotated,
        Any,
        Literal,
        Optional,
        Union,
        List as Pep484List,
        Sequence as Pep484Sequence,
        Tuple as Pep484Tuple,
    )

    # ..................{ LISTS                              }..................
    HINT_EQUALITY_CASES = [
        # ..................{ NON-PEP                        }..................
        # PEP-noncompliant types are obviously equal to themselves. They better!
        (list, list, True),

        # ..................{ PEP 484                        }..................
        # PEP 484-compliant unsubscripted type hint factories are equal to the
        # PEP-noncompliant types underlying those factories.
        (Pep484List, list, True),
        (Pep484Tuple, tuple, True),

        # ..................{ PEP 484 ~ any                  }..................
        # PEP 484-compliant "Any" singleton is equal to itself. We swear.
        (Any, Any, True),

        # PEP 484-compliant "Any" singleton is technically unequal (despite
        # being semantically equal) to *ANY* other valid type hint. See the
        # AnyTypeHint._is_equal() implementation for further commentary.
        (Any, str, False),
        (Any, list[str], False),
        (Any, Optional, False),
        (Any, Union, False),

        # ..................{ PEP 484 ~ none                 }..................
        # PEP 484-compliant "None" singleton is equal to itself, of course.
        (None, None, True),

        # PEP 484-compliant "None" singleton is equal to its type, as the former
        # trivially reduces to the latter under PEP 484 semantics.
        (None, NoneType, True),

        # ..................{ PEP (484|585)                  }..................
        # PEP 585-compliant unsubscripted hint factories are equal to equivalent
        # PEP 484-compliant hint factories subscripted by the PEP 484-compliant
        # "Any" singleton.
        (list, Pep484List[Any], True),
        (tuple, Pep484Tuple[Any, ...], True),

        # PEP 585-compliant hints subscripted by the PEP 484-compliant "Any"
        # singleton are unequal to to other such hints *NOT* also subscripted by
        # "Any" (in the same exact child hint position).
        (tuple[int, Any], tuple[int, Any], True),
        (tuple[int, Any], tuple[int, str], False),

        # PEP 484- and 585-compliant hints produced by semantically equivalent
        # type hint factories (e.g., "typing.List" and "list") and subscripted
        # by the same child hints are equal.
        (Pep484List[str], list[str], True),
        (Pep484Tuple[str, ...], tuple[str, ...], True),
        (Pep484Tuple[int, str], tuple[int, str], True),
        (Pep484Sequence[int], Pep585Sequence[int], True),

        # PEP 585-compliant deeply nested hints are equal to themselves. *sigh*
        (
            Pep585Awaitable[Pep585Sequence[int]],
            Pep585Awaitable[Pep585Sequence[int]],
            True,
        ),

        # PEP 585-compliant unsubscripted callable hint is equal to a
        # PEP 585-compliant callable hint subscripted by ignorable child hints.
        (Pep585Callable, Pep585Callable[..., Any], True),

        # ..................{ PEP (484|585) ~ generic        }..................
        # PEP 484-compliant unsubscripted generics parametrized by one
        # PEP 484-compliant type variable are equal to those same generics
        # subscripted by the PEP 484-compliant "Any" singleton.
        (Pep484GenericT, Pep484GenericT[Any], True),

        # PEP 484-compliant generics first parametrized by one PEP 484-compliant
        # type variable and then subscripted by an arbitrary child hint are
        # equal to those same generics subscripted by that same child hint.
        (Pep484GenericT[int], Pep484GenericT[int], True),
        (Pep484GenericT[int], Pep484GenericT[str], False),

        # PEP 484-compliant generics first parametrized by one PEP 484-compliant
        # type variable and then subscripted by an arbitrary child hint are
        # unequal to other generics subscripted by that same child hint, even if
        # those each pair of those generics are related by a type hierarchy.
        (Pep484List[Pep484GenericT[int]], list[Pep484GenericT[int]], True),
        (Pep484GenericT[int], Pep484GenericSInt[int], False),
        (Pep484GenericT[int], Pep484GenericTSubclass[int], False),
        (Pep484GenericT[Any], Pep484GenericTSubclass[Any], False),
        (list[Pep484GenericT[int]], list[Pep484GenericTSubclass[int]], False),

        # ..................{ PEP (484|604) ~ optional|union }..................
        # PEP 484-compliant unsubscripted "typing.Optional" and "typing.Union"
        # type hint factories are equal both to themselves and to each other.
        #
        # Although surprising, "TypeHint(Optional) == TypeHint(Union)" is
        # semantically true. Under PEP 484 conventions, unsubscripted type hint
        # factories are implicitly subscripted by the PEP 484-compliant
        # "typing.Any" singleton. However, both "Optional[Any]" and "Union[Any]"
        # semantically reduce to "Any". Ergo, the unsubscripted "Optional" and
        # "Union" type hint factories implicitly expand to "Optional[Any]" and
        # "Union[Any]", both of which then implicitly reduce to "Any", which is
        # clearly equal to itself. Look. Just go with it. We did. *sigh*
        (Optional, Optional, True),
        (Union, Union, True),
        (Optional, Union, True),

        # PEP 484-compliant union type hints.
        (Union[int, str], Union[str, list], False),
        (Union[Number, int], Union[Number, float], True),

        # Unions (and thus equality between unions) ignores order.
        (Union[int, str], Union[str, int], True),

        # Unions (and thus equality between unions) ignore subhint-redundant
        # child hints (i.e., child hints that are subhints of other child hints
        # subscripting a union).
        #
        # Note that this pair of cases tests numerous edge cases, including:
        # * Equality comparison of non-unions against unions. Although
        #   "Union[int]" superficially appears to be a union, Python reduces
        #   "Union[int]" to simply "int" at runtime.
        (Union[bool, int], Union[int], True),
        (Union[bool, int], int, True),

        # PEP 484 and 585 spellings of the same child hint reduce to one
        # branch, even though Python keeps both in the low-level union.
        (list[int], Pep484List[int] | list[int], True),
        (tuple[int], Pep484Tuple[int] | tuple[int], True),
        (list[int], list[bool] | list[int], True),
        (list[int], Pep484List[int] | list[str], False),

        # Unrelated branches need no potentially undecidable subhint test.
        (list[int], dict[str, int] | Pep585Iterable[str], False),

        # A union with two distinct surviving branches cannot equal a single
        # container, whether its ignorable arguments are explicit or omitted.
        (list[Any], list[int] | list[str], False),
        (list[Any], list[Any] | list[int], False),
        (list, list[Any] | list[int], False),
        (Pep484List, list[Any] | list[int], False),
        (tuple, tuple[Any, ...] | tuple[int, ...], False),
        (dict, dict[Any, Any] | dict[int, str], False),
        (list[int], list[Any] | list[int], False),

        # PEP 604-compliant union type hints.
        #
        # Unions subscripted by PEP 484-compliant "Any" singleton semantically
        # reduce to simply "Any" and are thus technically unequal (despite being
        # semantically equal) to other unions *NOT* also subscripted by "Any".
        # See the AnyTypeHint._is_equal() implementation for further commentary.
        (Any | int, Any, False),
        (int | Any, Any, False),  # <-- intentionally exercises awful edge case
        (Any | int, int, False),
        (Any | int, Any | int, True),
        (Any | int, str | int, False),

        # ..................{ PEP 586                        }..................
        # PEP 586-compliant "typing.Literal" hints.

        # PEP 586-compliant hints are equal to themselves regardless of the
        # ordering of child literals. *sigh*
        (Literal[None], Literal[None], True,),
        (Literal[None], Literal[True], False,),
        (Literal[1, 2], Literal[1, 2], True,),
        (Literal[1, 2], Literal[2, 1], True,),
        (Literal[1, 2], Literal[1, None], False,),
        (Literal[1, None], Literal[None, 1], True,),

        # PEP 586-compliant hints subscripted by *ONLY* the literal "1" are
        # unequal to similar hints subscripted by *ONLY* the literal "True"
        # despite "1 == True" in Python, due to frankly indefensible decisions
        # baked into the design of Python. In short, this case exercises an
        # obscure edge case that a user justifiably complained about. It sucks.
        (Literal[True], Literal[1], False,),

        # PEP 586-compliant hints subscripted by *ONLY* the PEP 484-compliant
        # "None" singleton (i.e., "Literal[None]") are semantically equivalent
        # to both that singleton and its type under PEP 586 semantics. *lol*
        (Literal[None], None, True,),
        (Literal[None], NoneType, True,),
        (Literal[None, 1], None | Literal[1], True,),
        (Literal[None] | int, None | int, True,),

        # PEP 586-compliant hints subscripted by two or more literal objects are
        # equal to PEP 604-compliant unions subscripted by PEP 586-compliant
        # hints subscripted by each of those child hints individually. Brutal!
        (Literal[1, 2], Literal[1] | Literal[2], True,),
        (Literal[1, None], Literal[None] | Literal[1], True,),

        # PEP (484|604)-compliant unions over all possible permutations of
        # asymmetric or overlapping partitions of two or more PEP 586-compliant
        # hints (e.g., subdivisions of one or more literal objects unevenly
        # distribution across two or more literal hints in unions) are all
        # semantically equal to one another. SUPA BRUTAL!!
        (Union[Literal[1, 2], Literal[3]], Literal[1, 2, 3], True,),
        (Literal[1, 2] | Literal[3], Literal[1, 2, 3], True,),
        (Literal[1, 2] | Literal[3], Literal[1, 2, 4], False,),
        (Literal[1, 2] | Literal[3], Literal[1, 3] | Literal[2], True,),
        (Literal[1, 2] | Literal[3] | str, Literal[1, 2, 3] | str, True,),
        (Literal[1, 2] | Literal[2, 3], Literal[1, 2, 3], True,),
        (Literal[1, 2] | Literal[3, 4], Literal[1, 2, 3, 4], True,),
        (Literal[1, 2] | None, Literal[1, 2, None], True,),
        (Literal[1, 2] | bool, Literal[1] | Literal[2] | bool, True,),
        (Literal[1, 2] | Literal[True], Literal[1, 2, True], True,),
        (Literal[1, None] | Literal[2], Literal[1, 2, None], True,),
        (Literal[1, None] | Literal[2], Literal[1] | Literal[2] | None, True,),
        (Literal[1, None] | None, Literal[1] | None, True,),
        (Literal[1, True], Literal[1] | Literal[True], True,),
        (Literal[1, True], Literal[1], False,),
        (Literal[0, False], Literal[0] | Literal[False], True,),
        (Literal[0, False], Literal[0], False,),

        # PEP (484|604)-compliant unions over a PEP 586-compliant hint whose
        # literal objects are all of the same type *AND* that type are equal to
        # that type alone. Why? Because such a PEP 586-compliant hint is a
        # subhint of that type and thus functionally redundant in unions also
        # containing that type. PEP 586: "A new kind of QA Hell."
        (Literal[1, 2] | int, int, True,),

        # ..................{ PEP 593                        }..................
        # PEP 593-compliant "typing.Annotated" hints.

        # PEP 593-compliant hints are equal to themselves. *sigh*
        (
            Annotated[int, 'For simple sheep'],
            Annotated[int, 'For simple sheep'],
            True,
        ),

        # PEP 593-compliant hints subscripted by the same metahint but differing
        # metadata are unequal.
        (
            Annotated[int, 'and such'],
            Annotated[int, 'are daffodils'],
            False,
        ),

        # PEP 593-compliant unhashable hints subscripted by unhashable metadata
        # are PEP-compliant and thus still comparable in the expected manner.
        (Annotated[list[str], []], Annotated[Pep484List[str], []], True,),
    ]

    # ..................{ RETURN                             }..................
    # Return this mutable list coerced into an immutable tuple for safety.
    return tuple(HINT_EQUALITY_CASES)
