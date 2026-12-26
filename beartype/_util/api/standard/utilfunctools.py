#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Project-wide :mod:`functools` utilities (i.e., low-level callables handling
functionality defined by the standard :mod:`functools` module).

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ IMPORTS                            }....................
from beartype.roar._roarexc import _BeartypeUtilApiFunctoolsException
from beartype._cave._cavefast import (
    CallableFunctoolsLruCacheType,
    CallableFunctoolsPartialType,
)
from beartype._data.typing.datatypingport import TypeIs
from beartype._data.typing.datatyping import (
    DictStrToAny,
    TypeException,
)
from collections.abc import Callable
from functools import lru_cache
from typing import Any

# ....................{ RAISERS                            }....................
#FIXME: Unit test us up, yo! *sigh*
def die_unless_func_functools_lru_cache(
    # Mandatory parameters.
    func: CallableFunctoolsLruCacheType,

    # Optional parameters.
    exception_cls: TypeException = _BeartypeUtilApiFunctoolsException,
    exception_prefix: str = '',
) -> None:
    '''
    Raise an exception unless the passed object is a
    :func:`functools.lru_cache`-memoized **least-recently used (LRU) cache**
    (i.e., low-level C-based callable object both created and returned by the
    standard :func:`functools.lru_cache` decorator).

    Parameters
    ----------
    func : CallableFunctoolsLruCacheType
        LRU cache to be validated.
    exception_cls : type[Exception], default: _BeartypeUtilApiFunctoolsException
        Type of exception to be raised in the event of a fatal error. Defaults
        to :class:`._BeartypeUtilApiFunctoolsException`.
    exception_prefix : str, default: ''
        Human-readable substring prefixing raised exception messages. Defaults
        to the empty string.

    Raises
    -------
    exception_cls
        If this object is *not* a LRU cache.
    '''

    # If this object is *NOT* an LRU cache...
    if not is_func_functools_lru_cache(func):
        assert isinstance(exception_cls, type), (
            f'{repr(exception_cls)} not exception type.')
        assert isinstance(exception_prefix, str), (
            f'{repr(exception_prefix)} not string.')

        # Raise an exception.
        raise exception_cls(
            f'{exception_prefix}'
            f'{repr(func)} not @functools.lru_cache-decorated pseudo-callable.'
        )
    # Else, this object is an LRU cache.


#FIXME: Unit test us up, yo! *sigh*
def die_unless_func_functools_partial(
    # Mandatory parameters.
    func: CallableFunctoolsPartialType,

    # Optional parameters.
    exception_cls: TypeException = _BeartypeUtilApiFunctoolsException,
    exception_prefix: str = '',
) -> None:
    '''
    Raise an exception unless the passed object is a
    :func:`functools.partial`-wrapped **callable partial** (i.e., pure-Python
    callable object both created and returned by the standard
    :func:`functools.partial` wrapper).

    Parameters
    ----------
    func : CallableFunctoolsPartialType
        Callable partial to be validated.
    exception_cls : type[Exception], default: _BeartypeUtilApiFunctoolsException
        Type of exception to be raised in the event of a fatal error. Defaults
        to :class:`._BeartypeUtilApiFunctoolsException`.
    exception_prefix : str, default: ''
        Human-readable substring prefixing raised exception messages. Defaults
        to the empty string.

    Raises
    -------
    exception_cls
        If this object is *not* a callable partial.
    '''

    # If this object is *NOT* a callable partial...
    if not is_func_functools_partial(func):
        assert isinstance(exception_cls, type), (
            f'{repr(exception_cls)} not exception type.')
        assert isinstance(exception_prefix, str), (
            f'{repr(exception_prefix)} not string.')

        # Raise an exception.
        raise exception_cls(
            f'{exception_prefix}'
            f'{repr(func)} not "function.partial"-wrapped pseudo-callable.'
        )
    # Else, this object is a callable partial.

# ....................{ TESTERS                            }....................
def is_func_functools_lru_cache(func: Any) -> TypeIs[
    CallableFunctoolsLruCacheType]:
    '''
    :data:`True` only if the passed object is a
    :func:`functools.lru_cache`-memoized **least-recently used (LRU) cache**
    (i.e., low-level C-based callable object both created and returned by the
    standard :func:`functools.lru_cache` decorator).

    This tester enables callers to detect when a user-defined callable has been
    decorated by the :func:`functools.lru_cache` decorator, which creates
    low-level C-based callable objects requiring special handling elsewhere.

    Parameters
    ----------
    func : object
        Object to be inspected.

    Returns
    -------
    bool
        :data:`True` only if this object is a
        :func:`functools.lru_cache`-memoized pseudo-callable.
    '''

    # Return true only if the type of that callable is the low-level C-based
    # private type of all objects created and returned by the standard
    # @functools.lru_cache decorator.
    return isinstance(func, CallableFunctoolsLruCacheType)


def is_func_functools_partial(func: Any) -> TypeIs[
    CallableFunctoolsPartialType]:
    '''
    :data:`True` only if the passed object is a
    :func:`functools.partial`-wrapped **callable partial** (i.e., pure-Python
    callable object both created and returned by the standard
    :func:`functools.partial` wrapper).

    Parameters
    ----------
    func : object
        Object to be inspected.

    Returns
    -------
    bool
        :data:`True` only if this object is a
        :func:`functools.partial`-wrapped pseudo-callable.
    '''

    # Return true only if the type of that callable is the high-level
    # pure-Python public type of all objects created and returned by the
    # standard functools.partial() factory.
    return isinstance(func, CallableFunctoolsPartialType)

# ....................{ GETTERS ~ lru_cache                }....................
#FIXME: Unit test us up, yo! *sigh*
def get_func_functools_lru_cache_kwargs(
    # Mandatory parameters.
    func: CallableFunctoolsLruCacheType,

    # Optional parameters.
    exception_cls: TypeException = _BeartypeUtilApiFunctoolsException,
    exception_prefix: str = '',
) -> DictStrToAny:
    '''
    Dictionary mapping the names to values of all keyword parameters originally
    passed by the caller to the :func:`functools.lru_cache` decorator decorating
    the callable underlying the passed **least-recently used (LRU) cache**
    (i.e., C-based type created and returned by the :func:`functools.lru_cache`
    decorator), enabling the re-decoration of that callable.

    Thankfully, that decorator preserves these parameters via the
    decorator-specific ``cache_parameters`` instance variable whose value is a
    bizarre argumentless lambda function (...for unknown reasons that are
    probably indefensible) creating and returning this dictionary.

    Parameters
    ----------
    func : CallableFunctoolsPartialType
        Partial to be inspected.
    exception_cls : type[Exception], default: _BeartypeUtilApiFunctoolsException
        Type of exception to be raised in the event of a fatal error. Defaults
        to :class:`._BeartypeUtilApiFunctoolsException`.
    exception_prefix : str, default: ''
        Human-readable substring prefixing raised exception messages. Defaults
        to the empty string.

    Returns
    -------
    DictStrToAny
        Dictionary of all keyword parameters with which this LRU cache was
        initialized.

    Examples
    --------
    .. code-block:: pycon

       >>> from functools import lru_cache
       >>> @lru_cache(maxsize=3)
       ... def plus_one(n: int) -> int: return n + 1

       >>> from beartype._util.api.standard.utilfunctools import (
       ...     get_func_functools_lru_cache_kwargs)
       >>> get_func_functools_lru_cache_kwargs(plus_one)
       {'maxsize': 3, 'typed': False}
    '''

    # If this object is *NOT* an LRU cache, raise an exception.
    die_unless_func_functools_lru_cache(
        func=func,
        exception_cls=exception_cls,
        exception_prefix=exception_prefix,
    )
    # Else, this object is an LRU cache.

    # Return the keyword parameters with which this LRU cache was instantiated.
    return func.cache_parameters()  # type: ignore[attr-defined]

# ....................{ GETTERS ~ partial                  }....................
def get_func_functools_partial_args_kwargs(
    # Mandatory parameters.
    func: CallableFunctoolsPartialType,

    # Optional parameters.
    exception_cls: TypeException = _BeartypeUtilApiFunctoolsException,
    exception_prefix: str = '',
) -> tuple[tuple, DictStrToAny]:
    '''
    2-tuple ``(partial_args, partial_kwargs)`` of the positional and keyword
    parameter values with which the passed :func:`functools.partial`-wrapped
    **callable partial** (i.e., pure-Python callable object both created and
    returned by the standard :func:`functools.partial` wrapper) was initialized.

    Parameters
    ----------
    func : CallableFunctoolsPartialType
        Partial to be inspected.

    Returns
    -------
    Tuple[tuple, DictStrToAny]
        2-tuple ``(partial_args, partial_kwargs)`` such that:

        * ``partial_args`` is the tuple of the zero or more positional parameter
          values passed to the callable partialized by this partial.
        * ``partial_kwargs`` is the dictionary mapping from the name to value of
          the zero or more keyword parameters passed to the callable partialized
          by this partial.
    '''

    # If this object is *NOT* a callable partial, raise an exception.
    die_unless_func_functools_partial(
        func=func,
        exception_cls=exception_cls,
        exception_prefix=exception_prefix,
    )
    # Else, this object is a callable partial.

    # Return a 2-tuple providing the positional and keyword parameter values
    # with which this partial was originally partialized.
    return (func.args, func.keywords)


def get_func_functools_partial_args_flexible_len(
    # Mandatory parameters.
    func: CallableFunctoolsPartialType,

    # Optional parameters.
    is_unwrap: bool = True,
    exception_cls: TypeException = _BeartypeUtilApiFunctoolsException,
    exception_prefix: str = '',
) -> int:
    '''
    Number of **flexible parameters** (i.e., parameters passable as either
    positional or keyword arguments but *not* positional-only, keyword-only,
    variadic, or other more constrained kinds of parameters) accepted by the
    passed **partial** (i.e., pure-Python callable :class:`functools.partial`
    object directly wrapping this possibly C-based callable).

    Specifically, this getter transparently returns the total number of flexible
    parameters accepted by the lower-level callable wrapped by this partial
    minus the number of flexible parameters partialized away by this partial.

    Parameters
    ----------
    func : CallableFunctoolsPartialType
        Partial to be inspected.
    is_unwrap: bool, default: True
        :data:`True` only if this getter implicitly calls the
        :func:`beartype._util.func.utilfuncwrap.unwrap_func_all` function.
        Defaults to :data:`True` for safety. See :func:`.get_func_codeobject`
        for further commentary.
    exception_cls : type[Exception], default: _BeartypeUtilApiFunctoolsException
        Type of exception to be raised in the event of a fatal error. Defaults
        to :class:`._BeartypeUtilApiFunctoolsException`.
    exception_prefix : str, default: ''
        Human-readable substring prefixing raised exception messages. Defaults
        to the empty string.

    Returns
    -------
    int
        Number of flexible parameters accepted by this callable.

    Raises
    ------
    exception_cls
         If that callable is *not* pure-Python.
    '''

    # ....................{ IMPORTS                        }....................
    # Avoid circular import dependencies.
    from beartype._util.func.arg.utilfuncarglen import (
        get_func_args_flexible_len)

    # ....................{ LOCALS                         }....................
    # Pure-Python wrappee callable wrapped by that partial.
    wrappee = unwrap_func_functools_partial_once(func)

    # Positional and keyword parameters implicitly passed by this partial to
    # this wrappee.
    partial_args, partial_kwargs = get_func_functools_partial_args_kwargs(func)

    # Number of flexible parameters accepted by this wrappee.
    #
    # Note that this recursive function call is guaranteed to immediately bottom
    # out and thus be safe. Why? Because a partial *CANNOT* wrap itself, because
    # a partial has yet to be defined when the functools.partial.__init__()
    # method defining that partial is called. Technically, the caller *COULD*
    # violate sanity by directly interfering with the "func" instance variable
    # of this partial after instantiation. Pragmatically, a malicious edge case
    # like that is unlikely in the extreme. You are now reading this comment
    # because this edge case just blew up in your face, aren't you!?!? *UGH*!
    wrappee_args_flexible_len = get_func_args_flexible_len(
        func=wrappee,
        is_unwrap=is_unwrap,
        exception_cls=exception_cls,
        exception_prefix=exception_prefix,
    )

    # Number of flexible parameters passed by this partial to this wrappee.
    partial_args_flexible_len = len(partial_args) + len(partial_kwargs)

    # Number of flexible parameters accepted by this wrappee minus the number of
    # flexible parameters passed by this partial to this wrappee.
    func_args_flexible_len = (
        wrappee_args_flexible_len - partial_args_flexible_len)

    # ....................{ VALIDATE                       }....................
    # If this number is negative, the caller maliciously defined an invalid
    # partial passing more flexible parameters than this wrappee accepts. In
    # this case, raise an exception.
    #
    # Note that the "functools.partial" factory erroneously allows callers to
    # define invalid partials passing more flexible parameters than their
    # wrappees accept. Ergo, validation is required to guarantee sanity.
    if func_args_flexible_len < 0:
        raise exception_cls(
            f'{exception_prefix}{repr(func)} passes '
            f'{partial_args_flexible_len} parameter(s) to '
            f'{repr(wrappee)} accepting only '
            f'{wrappee_args_flexible_len} parameter(s) '
            f'(i.e., {partial_args_flexible_len} > '
            f'{wrappee_args_flexible_len}).'
        )
    # Else, this number is non-negative. The caller correctly defined a valid
    # partial passing no more flexible parameters than this wrappee accepts.

    # ....................{ RETURN                         }....................
    # Return this number.
    return func_args_flexible_len

# ....................{ UNWRAPPERS                         }....................
def unwrap_func_functools_partial_once(
    func: CallableFunctoolsPartialType) -> Callable:
    '''
    Possibly C-based callable directly wrapped by the passed **partial** (i.e.,
    pure-Python callable :class:`functools.partial` object directly wrapping
    this possibly C-based callable).

    Parameters
    ----------
    func : CallableFunctoolsPartialType
        Partial to be unwrapped.

    Returns
    -------
    Callable
        Possibly C-based callable directly wrapped by this partial.
    '''

    # If this object is *NOT* a callable partial, raise an exception.
    die_unless_func_functools_partial(func)
    # Else, this object is a callable partial.

    # Return the public "func" instance variable of this partial wrapper as is.
    return func.func

# ....................{ FACTORIES                          }....................
#FIXME: Unit test us up, please. *sigh*
def make_functools_lru_cache_decorator_from_closure(
    # Mandatory parameters.
    func: CallableFunctoolsLruCacheType,

    # Optional parameters.
    exception_cls: TypeException = _BeartypeUtilApiFunctoolsException,
    exception_prefix: str = '',
) -> CallableFunctoolsLruCacheType:  # type: ignore[name-defined]
    '''
    :func:`functools.lru_cache` decorator initialized with all parameters
    originally passed to the passed :func:`functools.lru_cache`-based
    **isomorphic decorator closure** (i.e., closure created and returned by the
    standard :func:`functools.lru_cache` decorator such that that closure
    isomorphically preserves both the number and types of all passed parameters
    and returns by accepting only a variadic positional argument and variadic
    keyword argument).

    This factory function recreates the :func:`functools.lru_cache` decorator
    originally decorating the lower-level user-defined callable wrapped by this
    isomorphic decorator closure.

    Parameters
    ----------
    func : CallableFunctoolsLruCacheType
        :func:`functools.lru_cache`-based isomorphic decorator to be inspected.
    exception_cls : type[Exception], default: _BeartypeUtilApiFunctoolsException
        Type of exception to be raised in the event of a fatal error. Defaults
        to :exc:`._BeartypeUtilApiFunctoolsException`.
    exception_prefix : str, default: ''
        Human-readable substring prefixing raised exception messages. Defaults
        to the empty string.

    Returns
    -------
    CallableFunctoolsLruCacheType
        :func:`functools.lru_cache` decorator initialized with all parameters
        originally passed to the passed :func:`functools.lru_cache`-based
        isomorphic decorator closure.
    '''

    # Dictionary mapping the names to values of all keyword parameters
    # originally passed by the caller to the @functools.lru_cache decorator on
    # decorating the callable wrapped by the passed closure created and returned
    # by that decorator. Look. It's complicated, yo.
    lru_cache_kwargs = get_func_functools_lru_cache_kwargs(
        func=func,
        exception_cls=exception_cls,
        exception_prefix=exception_prefix,
    )

    # New @functools.lru_cache decorator initialized by these parameters.
    lru_cache_configured = lru_cache(**lru_cache_kwargs)

    # Return this redecoration.
    return lru_cache_configured  # type: ignore[return-value]
