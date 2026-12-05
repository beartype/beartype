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
from typing import (
    Literal,
)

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
    def _make_origin_type(self) -> type:

        # Return the same origin type for both the PEP 484-compliant "None"
        # singleton *AND* the type of that singleton.
        return NoneType

    # ..................{ PRIVATE ~ testers                  }..................
    def _is_equal(self, other: TypeHint) -> bool:

        # Return true only if the passed hint is semantically equivalent to the
        # PEP 484-compliant "None" singleton under an existing PEP standard.
        return other._hint in _NONE_HINTS

    # ..................{ PRIVATE ~ getters                  }..................
    def _get_hash(self) -> int:

        # Return the same hash for both the PEP 484-compliant "None" singleton
        # *AND* the type of that singleton.
        return hash(None)

# ....................{ PRIVATE ~ globals                  }....................
_NONE_HINTS = frozenset((
    # ....................{ PEP ~ 484                      }....................
    # PEP 484 mandates that both the "None" singleton and its type be equated as
    # semantically equivalent.
    None,
    NoneType,

    # ....................{ PEP ~ 586                      }....................
    # PEP 586 mandates that both the "None" singleton and the PEP 586-compliant
    # "typing.Literal[None]" type be equated as semantically equivalent.
    Literal[None],
))
'''
Frozen set of all PEP-compliant type hints standardized to be semantically
equivalent to the :pep:`484`-compliant :data:`None` singleton.
'''
