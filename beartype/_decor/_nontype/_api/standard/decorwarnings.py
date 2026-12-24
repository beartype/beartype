#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Beartype :mod:`warnings` **decorators** (i.e., low-level private decorators
internally called by the high-level public :mod:`beartype` decorator to decorate
low-level objects created and returned by decorators defined by the standard
:mod:`warnings` module).

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ IMPORTS                            }....................
from beartype.roar import BeartypeDecorWrappeeException
from beartype._data.typing.datatyping import BeartypeableT
from beartype._util.func.pep.utilfuncpep702 import (
    die_unless_func_pep702_deprecated,
    make_func_pep702_deprecated,
)
from beartype._util.func.utilfuncwrap import unwrap_func_once

# ....................{ DECORATORS ~ warnings              }....................
def beartype_func_warnings_deprecated(
    func: BeartypeableT, **kwargs) -> BeartypeableT:
    '''
    Decorate the passed :func:`warnings.deprecated`-based **isomorphic decorator
    closure** (i.e., closure created and returned by the standard
    :func:`warnings.deprecated` decorator such that that closure isomorphically
    preserves both the number and types of all passed parameters and returns by
    accepting only a variadic positional argument and variadic keyword argument)
    with dynamically generated type-checking.

    Parameters
    ----------
    func : BeartypeableT
        Decorator closure to be decorated by :func:`beartype.beartype`.

    All remaining keyword parameters are passed as is to the lower-level
    :func:`beartype._decor._nontype.decornontype.beartype_nontype` decorator
    internally called by this higher-level decorator on the pure-Python function
    encapsulated in this descriptor.

    Returns
    -------
    BeartypeableT
        New pure-Python callable wrapping this context manager with
        type-checking.
    '''
    # print(f"Redecorating @{deprecated_source}.deprecated-decorated callable {repr(func)}...")

    # Avoid circular and third-party import dependencies.
    from beartype._decor._nontype.decornontype import beartype_nontype

    # If that callable is *NOT* a closure created and returned by the
    # @warnings.deprecated decorator, raise an exception.
    die_unless_func_pep702_deprecated(func)  # type: ignore[arg-type]
    # Else, that callable is a closure created and returned by the
    # @warnings.deprecated decorator.

    # Original pure-Python callable decorated by @warnings.deprecated.
    func_wrapped = unwrap_func_once(func)  # type: ignore[arg-type]

    # Decorate that callable with type-checking.
    func_wrapped_checked = beartype_nontype(obj=func_wrapped, **kwargs)

    # @warnings.deprecated decorator initialized with all parameters originally
    # passed to the passed @warnings.deprecated-based closure.
    deprecated_configured = make_func_pep702_deprecated(
        func=func, exception_cls=BeartypeDecorWrappeeException)  # type: ignore[arg-type]

    # Re-decorate that callable by @warnings.deprecated with the same parameters
    # originally passed by the caller to that decorator.
    deprecated_checked = deprecated_configured(func_wrapped_checked)

    # Return that new callable.
    return deprecated_checked  # type: ignore[return-value]
