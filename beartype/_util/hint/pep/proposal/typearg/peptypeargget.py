#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Project-wide **type parameter getters** (i.e., low-level callables generically
introspecting various metadata of :pep:`484`-compliant type variables,
pep:`612`-compliant parameter specifications, and :pep:`646`-compliant type
variable tuples).

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ IMPORTS                            }....................
from beartype.roar import BeartypeDecorHintPep484612646Exception
from beartype._data.typing.datatyping import (
    TypeArgPacked,
    TypeException,
)

# ....................{ GETTERS                            }....................
def get_hint_typearg_packed_name(
    # Mandatory parameters.
    hint: TypeArgPacked,

    # Optional parameters.
    exception_cls: TypeException = BeartypeDecorHintPep484612646Exception,
    exception_prefix: str = '',
) -> str:
    '''
    Unqualified basename of the passed **packed type parameter** (i.e.,
    :pep:`484`-compliant type variable, pep:`612`-compliant parameter
    specification, or :pep:`646`-compliant type variable tuples).

    Parameters
    ----------
    hint : TypeArgPacked
        Packed type parameter to be inspected.
    exception_cls : Type[Exception], default: BeartypeDecorHintPep484612646Exception
        Type of exception to be raised in the event of a fatal error. Defaults
        to :exc:`.BeartypeDecorHintForwardRefException`.
    exception_prefix : str, default: ''
        Human-readable substring prefixing raised exception messages. Defaults
        to the empty string.

    Returns
    -------
    str
        Unqualified basename of this packed type parameter.

    Raises
    ------
    exception_cls
        If this object is *not* a packed type parameter.
    '''

    # Avoid circular import dependencies.
    from beartype._util.hint.pep.proposal.typearg.peptypeargtest import (
        die_unless_hint_typearg_packed)

    # If this hint is *NOT* a packed type parameter, raise an exception.
    die_unless_hint_typearg_packed(
        hint=hint,  # pyright: ignore
        exception_cls=exception_cls,
        exception_prefix=exception_prefix,
    )
    # Else, this hint is a packed type parameter.

    # Return the name of this type parameter. Thankfully, *ALL* type parameters
    # generically conform to this simplistic API. We give minor praise.
    return hint.__name__  # type: ignore[union-attr]
