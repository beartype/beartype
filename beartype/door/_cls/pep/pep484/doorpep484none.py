#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Beartype **Decidedly Object-Oriented Runtime-checking (DOOR) none type hint
classes** (i.e., :class:`beartype.door.TypeHint` subclasses implementing support
for the :pep:`484`-compliant :data:`None` singleton).

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ IMPORTS                            }....................
from beartype.door._cls.doorabc import TypeHint
from beartype.door._cls.doorunsubbed import UnsubscriptedTypeHint
from beartype._cave._cavefast import NoneType

# ....................{ SUBCLASSES                         }....................
class NoneTypeHint(UnsubscriptedTypeHint):
    '''
    **None type hint wrapper** (i.e., high-level object encapsulating the
    low-level :pep:`484`-compliant :data:`None` singleton).

    This wrapper intentionally wraps both the :data:`None` singleton *and* the
    type of that singleton (i.e., ``type(None)``). Why? Because :pep:`484`
    explicitly mandates that type-checkers equate the two as semantically
    equivalent:

        When used in a type hint, the expression None is considered
        equivalent to type(None).

    This wrapper intentionally does *not* wrap the :pep:`586`-compliant
    ``typing.Literal[None]`` type hint despite :pep:`586` similarly requiring
    that type-checkers equate :data:`None` and ``typing.Literal[None]`` as
    semantically equivalent. Why? Because the
    :class:`beartype.door._cls.pep.doorpep586.LiteralTypeHint` subclass is the
    *only* appropriate subclass for a :pep:`586`-compliant literal type hint.
    Nonetheless, courtesy :pep:`586`:

        Note: Since the type None is inhabited by just a single value, the types
        None and Literal[None] are exactly equivalent. Type checkers may
        simplify Literal[None] into just None.
    '''

    # ..................{ PRIVATE ~ factories                }..................
    def _make_hash(self) -> int:

        # Return the same hash for both the PEP 484-compliant "None" singleton
        # *AND* the type of that singleton.
        return hash(None)


    def _make_origin_type(self) -> type:

        # Return the same origin type for both the PEP 484-compliant "None"
        # singleton *AND* the type of that singleton.
        return NoneType

    # ..................{ PRIVATE ~ testers                  }..................
    def _is_subhint_branch(self, branch: TypeHint) -> bool:

        # Avoid circular import dependencies.
        from beartype.door._cls.pep.doorpep586 import LiteralTypeHint

        # Return true only if either...
        return (
            # That branch also wraps the PEP 484-compliant "None" singleton
            # *OR*...
            isinstance(branch, NoneTypeHint) or
            (
                # That branch wraps a PEP PEP 586-compliant literal hint
                # *AND*...
                #
                # Note that almost all objects subscripting literal hints are
                # *NOT* valid type hints and thus *CANNOT* be wrapped by the
                # "TypeHint" API and thus are *NOT* passed to this submethod.
                # The one exception, of course, is the "None" singleton
                # subscripting literal hints -- which is, of course, a valid PEP
                # 484-compliant type hint. Ergo, this "NoneTypeHint" wrapper has
                # *NO* choice but to manually handle this edge case here.
                isinstance(branch, LiteralTypeHint) and
                # That hint is subscripted by at least "None" (e.g.,
                # "typing.Literal[None]") and possibly one or more other
                # arbitrary literals (e.g., "typing.Literal[None, 1]").
                _NONE_NONETYPE in branch._args_types_frozenset
            )
        )

# ....................{ PRIVATE ~ globals                  }....................
_NONE_NONETYPE = (None, NoneType)
'''
2-tuple of :data:`None` singleton *and* its type, intended for efficient lookup
into the :attr:`.LiteralTypeHint._args_types_frozenset` frozen set containing
2-tuples sharing a similar structure.
'''
