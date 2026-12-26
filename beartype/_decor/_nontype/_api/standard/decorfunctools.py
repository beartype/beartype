#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Beartype :mod:`functools` **decorators** (i.e., low-level private decorators
internally called by the high-level public :mod:`beartype` decorator to decorate
low-level objects created and returned by decorators defined by the standard
:mod:`functools` module).

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ IMPORTS                            }....................
from beartype.roar import BeartypeDecorWrappeeException
from beartype._data.typing.datatyping import BeartypeableT
from beartype._util.api.standard.utilfunctools import (
    get_func_functools_partial_args_kwargs,
    make_functools_lru_cache_decorator_from_closure,
    unwrap_func_functools_partial_once,
)
from beartype._util.func.utilfuncwrap import unwrap_func_once
from functools import partial

# ....................{ DECORATORS ~ functools             }....................
def beartype_func_functools_lru_cache(
    func: BeartypeableT, **kwargs) -> BeartypeableT:
    '''
    Monkey-patch the passed :func:`functools.lru_cache`-memoized
    **least-recently used (LRU) cache** (i.e., low-level C-based callable object
    both created and returned by the standard :func:`functools.lru_cache`
    decorator) with dynamically generated type-checking.

    Parameters
    ----------
    func : BeartypeableT
        LRU cache to be monkey-patched by :func:`beartype.beartype`.

    All remaining keyword parameters are passed as is to the lower-level
    :func:`beartype._decor._nontype.decornontype.beartype_nontype` decorator
    internally called by this higher-level decorator on the pure-Python function
    encapsulated in this descriptor.

    Returns
    -------
    BeartypeableT
        New LRU cache monkey-patched by :func:`beartype.beartype`.
    '''

    # Avoid circular and third-party import dependencies.
    from beartype._decor._nontype.decornontype import beartype_nontype

    # New @functools.lru_cache decorator initialized with all parameters
    # originally passed to the passed @functools.lru_cache-based closure.
    lru_cache_configured = make_functools_lru_cache_decorator_from_closure(
        func=func, exception_cls=BeartypeDecorWrappeeException)  # type: ignore[arg-type]

    # Original pure-Python callable decorated by @functools.lru_cache.
    func_wrapped = unwrap_func_once(func)  # type: ignore[arg-type]

    # Decorate that callable with type-checking.
    func_wrapped_checked = beartype_nontype(obj=func_wrapped, **kwargs)

    # Re-decorate that callable by @functools.lru_cache with the same parameters
    # originally passed by the caller to that decorator.
    lru_cache_checked = lru_cache_configured(func_wrapped_checked)  # type: ignore[operator]

    # Return that new callable.
    return lru_cache_checked  # pyright: ignore


def beartype_func_functools_partial(
    func: BeartypeableT, **kwargs) -> BeartypeableT:
    '''
    Monkey-patch the passed :func:`functools.partial`-wrapped **callable
    partial** (i.e., pure-Python callable object both created and returned by
    the standard :func:`functools.partial` wrapper) with dynamically generated
    type-checking.

    Parameters
    ----------
    func : BeartypeableT
        Callable partial to be monkey-patched by :func:`beartype.beartype`.

    All remaining keyword parameters are passed as is to the lower-level
    :func:`beartype._decor._nontype.decornontype.beartype_nontype` decorator
    internally called by this higher-level decorator on the pure-Python function
    encapsulated in this descriptor.

    Returns
    -------
    BeartypeableT
        New callable partial monkey-patched by :func:`beartype.beartype`.
    '''

    # Avoid circular and third-party import dependencies.
    from beartype._decor._nontype.decornontype import beartype_nontype

    # Positional and keyword parameters originally passed by the caller to the
    # @functools.partial decorator on decorating the callable wrapped by the
    # passed closure created and returned by that decorator. *sigh*
    partial_args, partial_kwargs = get_func_functools_partial_args_kwargs(
        func=func, exception_cls=BeartypeDecorWrappeeException)  # type: ignore[arg-type]

    # Original pure-Python callable decorated by @functools.partial.
    func_wrapped = unwrap_func_functools_partial_once(func)  # type: ignore[arg-type]

    # Decorate that callable with type-checking.
    func_wrapped_checked = beartype_nontype(obj=func_wrapped, **kwargs)

    # New @functools.partial decorator initialized with all parameters
    # originally passed to the passed @functools.partial-based closure.
    #
    # Note that their intentionally exists *NO*
    # make_functools_partial_decorator_from_closure() factory. Why? The
    # functools.partial() closure factory was *NOT* originally intended to be
    # used as a decorator and thus fails to support the standard decorator
    # calling convention. Nonetheless, a sufficient number of @beartype users do
    # actually call that factory as a decorator to warrant official support.
    partial_checked = partial(
        func_wrapped_checked, *partial_args, **partial_kwargs)

    # Return that new callable.
    return partial_checked  # type: ignore[return-value]
