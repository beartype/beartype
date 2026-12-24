#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Project-wide **non-class decoration globals** (i.e., global constants required
by the private :mod:`beartype._decor._nontype.decornontype` submodule to decorate
non-class objects with runtime type-checking).

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ IMPORTS                            }....................
from beartype._cave._cavefast import (
    CallableFunctoolsLruCacheType,
    # CallableFunctoolsPartialType,
)
from beartype._data.typing.datatyping import DictStrToStrToCallable
from beartype._decor._nontype._api.external.decorclick import (
    beartype_click_command)
from beartype._decor._nontype._api.standard.decorfunctools import (
    beartype_func_functools_lru_cache)
from beartype._decor._nontype._builtin.decorbuiltindescriptor import (
    beartype_descriptor_decorator_builtin_class_or_static_method,
    beartype_descriptor_decorator_builtin_property,
)
from beartype._util.cache.func.utilcachefunc import callable_cached

# ....................{ MAPPINGS                           }....................
MODULE_TO_TYPE_NAME_TO_BEARTYPE_DECORATOR: DictStrToStrToCallable = {
    # ....................{ BUILTINS                       }....................
    # Standard builtins globally accessible *WITHOUT* requiring importation.
    'builtins': {
        'classmethod': (
            beartype_descriptor_decorator_builtin_class_or_static_method),
        'staticmethod': (
            beartype_descriptor_decorator_builtin_class_or_static_method),
        'property': (
            beartype_descriptor_decorator_builtin_property),
    },

    # ....................{ STANDARD                       }....................
    # Non-builtins requiring importation from modules in the standard library.
    #
    # Note that the unqualified basenames of many of these types are private and
    # thus fragile (e.g., "_lru_cache_wrapper"). For robustness, we
    # intentionally dynamically introspect these basenames from their types
    # rather than hardcode these basenames here.
    'functools': {
        # If this is a C-based @functools.lru_cache-memoized callable (i.e.,
        # low-level C-based callable object both created and returned by the
        # standard @functools.lru_cache decorator), @beartype was listed above
        # rather than below the @functools.lru_cache decorator creating and
        # returning this callable in the chain of decorators decorating this
        # decorated callable. This mapping resolves this by effectively
        # reordering @beartype to be the first decorator decorating the
        # pure-Python callable underlying this C-based pseudo-callable: e.g.,
        #     from functools import lru_cache
        #
        #     # This mapping detects and reorders this edge case...
        #     @beartype
        #     @lru_cache
        #     def muh_lru_cache() -> None: pass
        #
        #     # ...to resemble this direct decoration instead.
        #     @lru_cache
        #     @beartype
        #     def muh_lru_cache() -> None: pass
        CallableFunctoolsLruCacheType.__name__: (
            beartype_func_functools_lru_cache),
        # CallableFunctoolsPartialType.__name__: (
        #     beartype_func_functools_lru_cache)
    }
}
'''
**Beartype callable decorator exact class dispatch table** (i.e., dictionary
mapping the fully-qualified name of each package or module to the unqualified
basename of each type of an object defined by that package or module that is
decoratable by the public :func:`beartype.beartype` decorator to a private
low-level :mod:`beartype` decorator decorating that object with dynamically
generated type-checking).

This dispatch table maps to decorator functions with signatures resembling:

.. code-block:: python

   def {func_name}(func: BeartypeableT, **kwargs) -> BeartypeableT:

The first parameter is passed positionally. All remaining parameters are passed
by keyword and intended to be transitively (i.e., eventually) passed on to the
lower-level :func:`.beartype_func` decorator. In other words, all keyword
parameters accepted by :func:`.beartype_func` are also unconditionally accepted
by *all* of these higher-level decorators.

See Also
--------
:data:`._MODULE_TO_SUPERTYPE_NAME_TO_BEARTYPE_DECORATOR`
    Generalization of this dictionary applicable to the entire method-resolution
    order (MRO) of arbitrary objects.
'''


MODULE_TO_SUPERTYPE_NAME_TO_BEARTYPE_DECORATOR: DictStrToStrToCallable = {
    # ....................{ THIRD-PARTY                    }....................
    # Non-standard types declared by external third-party packages.

    # Click, a popular pure-Python framework for CLI- and TUI-based apps.
    'click.core': {
        # Type created and returned by the @click.command() decorator.
        'Command': beartype_click_command,
    }
}
'''
**Beartype callable decorator superclass dispatch table** (i.e., dictionary
mapping the fully-qualified name of each package or module to the unqualified
basename of each superclass in the method-resolution order (MRO) of an object
defined by that package or module that is decoratable by the public
:func:`beartype.beartype` decorator to a private low-level :mod:`beartype`
decorator decorating that object with dynamically generated type-checking).

See Also
--------
:data:`._MODULE_TO_TYPE_NAME_TO_BEARTYPE_DECORATOR`
    Specialization of this dictionary applicable *only* to the exact class of
    arbitrary objects (rather than the full method-resolution order (MRO) of
    arbitrary objects).
'''

# ....................{ MAPPINGS ~ methods                 }....................
MODULE_TO_TYPE_NAME_TO_BEARTYPE_DECORATOR_get = (
    MODULE_TO_TYPE_NAME_TO_BEARTYPE_DECORATOR.get)
'''
:meth:`dict.get` method bound to the
:data:`._MODULE_TO_TYPE_NAME_TO_BEARTYPE_DECORATOR` global dictionary,
globalized as an attribute to reduce lookup costs elsewhere.
'''


MODULE_TO_SUPERTYPE_NAME_TO_BEARTYPE_DECORATOR_get = (
    MODULE_TO_SUPERTYPE_NAME_TO_BEARTYPE_DECORATOR.get)
'''
:meth:`dict.get` method bound to the
:data:`._MODULE_TO_SUPERTYPE_NAME_TO_BEARTYPE_DECORATOR` global dictionary,
globalized as an attribute to reduce lookup costs elsewhere.
'''

# ....................{ GETTERS                            }....................
@callable_cached
def get_closure_decorator_filename_to_basename_to_beartype_decorator() -> (
    DictStrToStrToCallable):
    '''
    **Beartype closure decorator dispatch table.**

    This getter creates and returns a dictionary mapping the absolute filename
    on the local filesystem of each module to the unqualified basename of the
    **physical lexical scope** (i.e., module, class, callable) of the code
    object of each **isomorphic decorator closure** (i.e., closure created and
    returned by a pure-Python decorator such that that closure isomorphically
    preserves both the number and types of all passed parameters and returns by
    accepting only a variadic positional argument and variadic keyword argument)
    decoratable by the public :func:`beartype.beartype` decorator to a private
    low-level :mod:`beartype` decorator decorating that object with dynamically
    generated type-checking.

    This getter is memoized for efficiency.

    See Also
    --------
    :data:`._MODULE_TO_TYPE_NAME_TO_BEARTYPE_DECORATOR`
        Specialization of this dictionary applicable *only* to the exact class of
        arbitrary objects (rather than the full method-resolution order (MRO) of
        arbitrary objects).
    '''

    # ....................{ IMPORTS                        }....................
    # Avoid circular import dependencies.
    from beartype._decor._nontype._api.standard.decorcontextlib import (
        beartype_func_contextlib_contextmanager,
        beartype_func_contextlib_asynccontextmanager,
    )
    from beartype._util.api.standard.utilcontextlib import (
        get_contextlib_contextmanager_filename_basename,
        get_contextlib_asynccontextmanager_filename_basename,
    )

    # ....................{ LOCALS                         }....................
    # Absolute filename of the "contextlib" module *AND* the unqualified
    # basename of the standard @contextlib.contextmanager decorator.
    contextlib_filename, contextmanager_basename = (
        get_contextlib_contextmanager_filename_basename())

    # Absolute filename of the "contextlib" module *AND* the unqualified
    # basename of the standard @contextlib.asynccontextmanager decorator.
    #
    # Note that this filename is guaranteed to be the same as that of the
    # filename retrieved above. Ergo, silently ignore this duplicate filename.
    _, asynccontextmanager_basename = (
        get_contextlib_asynccontextmanager_filename_basename())

    # ....................{ MAPPINGS                       }....................
    # Beartype closure decorator dispatch table to be returned.
    CLOSURE_DECORATOR_FILENAME_TO_BASENAME_TO_BEARTYPE_DECORATOR = {
        # ....................{ STANDARD                   }....................
        # Isomorphic decorator closures created and returned by decorators
        # defined by official modules in the Python standard library.

        # Standard "contextlib" module.
        contextlib_filename: {
            # If this function is a "contextlib"-based isomorphic decorator
            # closure, @beartype was listed above rather than below the
            # "contextlib" decorator creating and returning this closure in the
            # chain of decorators decorating this decorated callable.
            #
            # This is non-ideal, as the types of *ALL* objects created and
            # returned by "contextlib"-decorated context managers are private
            # classes of the "contextlib" module rather than the types implied
            # by the type hints originally annotating the returns of those
            # context managers. If @beartype failed to actively detect and
            # intervene in this edge case, then runtime type-checkers
            # dynamically generated by @beartype for those managers would
            # erroneously raise type-checking violations after calling those
            # managers and detecting the apparent type violation: e.g.,
            #     >>> from beartype.typing import Iterator
            #     >>> from contextlib import contextmanager
            #     >>> @contextmanager
            #     ... def muh_context_manager() -> Iterator[None]: yield
            #     >>> type(muh_context_manager())
            #     <class 'contextlib._GeneratorContextManager'>  # <-- not an "Iterator"
            #
            # This mapping effectively reorders @beartype to be the first
            # decorator decorating the callable underlying this context manager,
            # preserving consistency between return types and return type hints:
            #     # This branch detects and reorders this edge case...
            #     @beartype
            #     @contextmanager
            #     def muh_contextmanager(cls) -> Iterator[None]: yield
            #
            #     # ...to resemble this direct decoration instead.
            #     @contextmanager
            #     @beartype
            #     def muh_contextmanager(cls) -> Iterator[None]: yield
            contextmanager_basename: beartype_func_contextlib_contextmanager,
            asynccontextmanager_basename: (
                beartype_func_contextlib_asynccontextmanager),
        }
    }

    # ....................{ RETURN                         }....................
    # Return this dispatch table.
    return CLOSURE_DECORATOR_FILENAME_TO_BASENAME_TO_BEARTYPE_DECORATOR
