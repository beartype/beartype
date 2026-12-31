#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Project-wide **type parameter packers** (i.e., low-level callables generically
coercing :pep:`484`-compliant type variables, pep:`612`-compliant parameter
specifications, and :pep:`646`-compliant type variable tuples between their
packed and unpacked forms).

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ IMPORTS                            }....................
from beartype.roar import BeartypeDecorHintPep484612646Exception
from beartype._cave._cavefast import HintPep484612TypeArgUnpackedTypes
from beartype._data.typing.datatyping import (
    TypeArgPacked,
    TypeArgUnpacked,
    TypeException,
)
from beartype._util.hint.pep.utilpepget import get_hint_pep_childs

# ....................{ PACKERS                            }....................
def pack_hint_typearg_unpacked(
    # Mandatory parameters.
    hint: TypeArgUnpacked,

    # Optional parameters.
    exception_cls: TypeException = BeartypeDecorHintPep484612646Exception,
    exception_prefix: str = '',
) -> TypeArgPacked:
    '''
    **Packed type parameter** (i.e., :pep:`484`-compliant type variable,
    pep:`612`-compliant parameter specification, or :pep:`646`-compliant type
    variable tuples) underlying the passed **unpacked type parameter** (i.e.,
    :pep:`484`-compliant type variable, pep:`612`-compliant unpacked parameter
    specification, or :pep:`646`-compliant unpacked type variable tuples).

    Specifically, if the passed unpacked type parameter is:

    * A :pep:`484`-compliant type variable, this function returns the same type
      variable unmodified.
    * A pep:`612`-compliant parameter specification, this function returns the
      same parameter unmodified.
    * A pep:`646`-compliant unpacked type variable tuple, this function returns
      the lower-level packed type variable tuple underlying this unpacked type
      variable tuple (e.g., from ``*Ts`` to merely ``Ts``).

    Parameters
    ----------
    hint : TypeArgPacked
        Unpacked type parameter to be inspected.
    exception_cls : Type[Exception], default: BeartypeDecorHintPep484612646Exception
        Type of exception to be raised in the event of a fatal error. Defaults
        to :exc:`.BeartypeDecorHintForwardRefException`.
    exception_prefix : str, default: ''
        Human-readable substring prefixing raised exception messages. Defaults
        to the empty string.

    Returns
    -------
    TypeArgPacked
        Packed type parameter underlying this unpacked type parameter.

    Raises
    ------
    exception_cls
        If this object is *not* a type parameter.
    '''

    # ....................{ IMPORTS                        }....................
    # Avoid circular import dependencies.
    from beartype._util.hint.pep.proposal.typearg.peptypeargtest import (
        die_unless_hint_typearg_packed,
        die_unless_hint_typearg_unpacked,
    )

    # ....................{ VALIDATE                       }....................
    # If this hint is *NOT* an unpacked type parameter, raise an exception.
    die_unless_hint_typearg_unpacked(
        hint=hint,  # pyright: ignore
        exception_cls=exception_cls,
        exception_prefix=exception_prefix,
    )
    # Else, this hint is an unpacked type parameter.

    # ....................{ NOOP                           }....................
    # If this hint is a PEP 484-compliant type variable *OR* PEP 612-compliant
    # parameter specification, this type parameter's packed and unpacked forms
    # are equivalent. In this case, return this type parameter as is.
    if isinstance(hint, HintPep484612TypeArgUnpackedTypes):
        return hint
    # Else, this hint is neither a PEP 484-compliant type variable *NOR* PEP
    # 612-compliant parameter specification. By elimination, this hint *MUST*
    # now be a PEP 646-compliant unpacked type variable tuple.

    # ....................{ UNPACK                         }....................
    # Tuple of the zero or more child hints subscripting this unpacked type
    # parameter.
    hint_args = get_hint_pep_childs(hint)

    # If this unpacked type parameter is *NOT* subscripted by exactly one child
    # hint, raise an exception.
    if len(hint_args) != 1:
        raise exception_cls(
            f'{exception_prefix}unpacked type parameter {repr(hint)} invalid '
            f'(i.e., unpacks {len(hint_args)} type parameters rather than '
            f'1 type parameter).'
        )
    # Else, this unpacked type parameter is subscripted by one child hint.

    # This child hint.
    hint_packed = hint_args[0]

    # If this hint is *NOT* a packed type parameter, raise an exception.
    die_unless_hint_typearg_packed(
        hint=hint_packed,  # pyright: ignore
        exception_cls=exception_cls,
        exception_prefix=exception_prefix,
    )
    # Else, this hint is an packed type parameter.

    # ....................{ RETURN                         }....................
    # Return this packed type parameter.
    return hint_packed
