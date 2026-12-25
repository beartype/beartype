#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Project-wide **callable code object utilities** (i.e., callables introspecting
**code objects** (i.e., instances of the :class:`.CallableCodeObjectType` type)
underlying all pure-Python callables).

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ IMPORTS                            }....................
from beartype.roar._roarexc import _BeartypeUtilCallableException
from beartype._cave._cavefast import (
    CallableCodeObjectType,
    CallableFrameType,
    FunctionType,
    GeneratorCType,
)
from beartype._data.typing.datatyping import (
    Codeobjable,
    TupleStrOrNoneAndStr,
    TypeException,
)
from collections.abc import Callable
from typing import (
    Any,
    Optional,
)

# ....................{ GETTERS                            }....................
def get_func_codeobject(
    # Mandatory parameters.
    func: Codeobjable,

    # Optional parameters.
    is_unwrap: bool = False,
    exception_cls: TypeException = _BeartypeUtilCallableException,
    exception_prefix: str = '',
) -> CallableCodeObjectType:
    '''
    **Code object** (i.e., instance of the :class:`.CallableCodeObjectType`
    type) underlying the passed **codeobjable** (i.e., pure-Python object
    directly associated with a code object) if this object is codeobjable *or*
    raise an exception otherwise (e.g., if this object is *not* codeobjable).

    For convenience, this getter also accepts a code object, in which case that
    code object is simply returned as is.

    Code objects have a docstring under CPython resembling:

    .. code-block:: python

       Code objects provide these attributes:
           co_argcount         number of arguments (not including *, ** args
                               or keyword only arguments)
           co_code             string of raw compiled bytecode
           co_cellvars         tuple of names of cell variables
           co_consts           tuple of constants used in the bytecode
           co_filename         name of file in which this code object was
                               created
           co_firstlineno      number of first line in Python source code
           co_flags            bitmap: 1=optimized | 2=newlocals | 4=*arg |
                               8=**arg | 16=nested | 32=generator | 64=nofree |
                               128=coroutine | 256=iterable_coroutine |
                               512=async_generator
           co_freevars         tuple of names of free variables
           co_posonlyargcount  number of positional only arguments
           co_kwonlyargcount   number of keyword only arguments (not including
                               ** arg)
           co_lnotab           encoded mapping of line numbers to bytecode
                               indices
           co_name             name with which this code object was defined
           co_names            tuple of names of local variables
           co_nlocals          number of local variables
           co_qualname         fully-qualified name with which this code object
                               was defined (Python >= 3.11 only)
           co_stacksize        virtual machine stack space required
           co_varnames         tuple of names of arguments and local variables
           co_lines()          returns an iterator that yields successive
                               bytecode ranges
           co_positions()      returns an iterator of source code positions for
                               each bytecode instruction
           replace()           returns a copy of the code object with a new
                               values

    Parameters
    ----------
    func : Codeobjable
        Codeobjable to be inspected.
    is_unwrap: bool, default: False
        :data:`True` only if this getter implicitly calls the
        :func:`beartype._util.func.utilfuncwrap.unwrap_func_all` function to
        unwrap this possibly higher-level wrapper into a possibly lower-level
        wrappee *before* returning the code object of that wrappee. Note that
        doing so incurs worst-case time complexity :math:`O(n)` for :math:`n`
        the number of lower-level wrappees wrapped by this wrapper. Defaults to
        :data:`False` for efficiency.
    exception_cls : TypeException, default: _BeartypeUtilCallableException
        Type of exception to be raised in the event of a fatal error. Defaults
        to :class:`._BeartypeUtilCallableException`.
    exception_prefix : str, default: ''
        Human-readable label prefixing the message of any exception raised in
        the event of a fatal error. Defaults to the empty string.

    Returns
    -------
    CallableCodeObjectType
        Code object underlying this codeobjable.

    Raises
    ------
    exception_cls
         If this codeobjable has *no* code object and is thus *not* pure-Python.
    '''

    # Code object underlying this callable if this callable is pure-Python *OR*
    # "None" otherwise.
    func_codeobj = get_func_codeobject_or_none(func=func, is_unwrap=is_unwrap)

    # If this callable is *NOT* pure-Python...
    if func_codeobj is None:
        # Avoid circular import dependencies.
        from beartype._util.func.utilfunctest import die_as_func_not_codeobjable

        # Raise a human-readable exception describing this calamity.
        die_as_func_not_codeobjable(
            func=func,
            exception_cls=exception_cls,
            exception_prefix=exception_prefix,
        )
    # Else, this callable is pure-Python and this code object exists.

    # Return this code object.
    return func_codeobj  # type: ignore[return-value]


def get_func_codeobject_or_none(
    # Mandatory parameters.
    #
    # Note that the "func" parameter is intentionally annotated as "Any" rather
    # than "Codeobjable", as this tester transparently supports *ALL* objects.
    func: Any,

    # Optional parameters.
    is_unwrap: bool = False,
) -> Optional[CallableCodeObjectType]:
    '''
    **Code object** (i.e., instance of the :class:`.CallableCodeObjectType`
    type) underlying the passed **codeobjable** (i.e., pure-Python object
    directly associated with a code object) if this object is codeobjable *or*
    :data:`None` otherwise (e.g., if this object is *not* codeobjable).

    Specifically, if the passed object is a:

    * Pure-Python function, this getter returns the code object of that
      function (i.e., ``func.__code__``).
    * Pure-Python bound method wrapping a pure-Python unbound function, this
      getter returns the code object of the latter (i.e.,
      ``func.__func__.__code__``).
    * Pure-Python call stack frame, this getter returns the code object of the
      pure-Python callable encapsulated by that frame (i.e., ``func.f_code``).
    * Pure-Python generator, this getter returns the code object of that
      generator (i.e., ``func.gi_code``).
    * Code object, this getter returns that code object as is.
    * Any other object, this getter raises an exception.

    Caveats
    -------
    If ``is_unwrap``, **this callable has worst-case time complexity**
    :math:`O(n)` **for** :math:`n` **the number of lower-level wrappees wrapped
    by this higher-level wrapper.** That parameter should thus be disabled in
    time-critical code paths; instead, the lowest-level wrappee returned by the
    :func:``beartype._util.func.utilfuncwrap.unwrap_func_all` function should be
    temporarily stored and then repeatedly passed.

    Parameters
    ----------
    func : Any
        Codeobjable to be inspected.
    is_unwrap: bool, default: False
        :data:`True` only if this getter implicitly calls the
        :func:`beartype._util.func.utilfuncwrap.unwrap_func_all` function to
        unwrap this possibly higher-level wrapper into a possibly lower-level
        wrappee *before* returning the code object of that wrappee. Note that
        doing so incurs worst-case time complexity :math:`O(n)` for :math:`n`
        the number of lower-level wrappees wrapped by this wrapper. Defaults to
        :data:`False` for both efficiency and disambiguity.

    Returns
    -------
    Optional[CallableCodeObjectType]
        Either:

        * If this codeobjable is pure-Python, the code object underlying this
          codeobjable.
        * Else, :data:`None`.

    See Also
    --------
    :func:`.get_func_codeobject`
        Further details.
    '''
    assert isinstance(is_unwrap, bool), f'{is_unwrap} not boolean.'

    # Avoid circular import dependencies.
    from beartype._util.func.utilfunctest import is_func_boundmethod
    from beartype._util.func.utilfuncwrap import (
        unwrap_func_all,
        unwrap_func_boundmethod_once,
    )

    # For efficiency, tests are intentionally ordered in decreasing likelihood
    # of a successful match. An equivalent algorithm could also technically be
    # written as a chain of "getattr(func, '__code__', None)" calls, but doing
    # so would both be less efficient *AND* render this getter less robust. Why?
    # Because the getattr() builtin internally calls the __getattr__() and
    # __getattribute__() dunder methods (either of which could raise arbitrary
    # exceptions) and is thus considerably less safe.

    # If this object is already a code object, return this object as is.
    if isinstance(func, CallableCodeObjectType):
        return func
    # Else, this object is *NOT* already a code object.
    #
    # If this callable is a bound method, reduce this callable to the unbound
    # function underlying this bound method.
    elif is_func_boundmethod(func):
        func = unwrap_func_boundmethod_once(func)
    # Else, this callable is *NOT* a pure-Python bound method.

    # Code object to be returned, defaulting to "None".
    func_codeobj = None

    # If this object is a pure-Python function...
    #
    # Note that this test is intentionally a new "if" conditional rather than an
    # extension of the prior "elif" conditional. Doing so trivially unwraps
    # the pure-Python function encapsulated by a bound method descriptor. \o/
    if isinstance(func, FunctionType):
        # If unwrapping this function...
        if is_unwrap:
            # Lower-level object wrapped by this function, which is *NOT*
            # guaranteed to also be a pure-Python function.
            func = unwrap_func_all(func)

            # If this lower-level object is also a pure-Python function,
            # return the code object of this function.
            if isinstance(func, FunctionType):
                func_codeobj = func.__code__
            # Else, this lower-level object is *NOT* a pure-Python function.
        # Else, this function is *NOT* being unwrapped. In this case, trivially
        # return the code object of this function.
        else:
            func_codeobj = func.__code__
    # Else, this object is *NOT* a pure-Python function.
    #
    # If this object is a pure-Python generator, return this generator's code
    # object.
    elif isinstance(func, GeneratorCType):
        func_codeobj = func.gi_code
    # Else, this object is *NOT* a pure-Python generator.
    #
    # If this object is a call stack frame, return this frame's code object.
    elif isinstance(func, CallableFrameType):
        #FIXME: *SUS AF.* This is likely to behave as expected *ONLY* for frames
        #encapsulating pure-Python callables. For frames encapsulating C-based
        #callables, this is likely to fail with an "AttributeError" exception.
        #That said, we have *NO* idea how to test this short of defining our own
        #C-based callable accepting a pure-Python callable as a callback
        #parameter and calling that callback. Are there even C-based callables
        #like that in the wild?
        func_codeobj = func.f_code
    # Else, this object is *NOT* a call stack frame. Since none of the above
    # tests matched, this object *MUST* be a C-based callable. Return "None"!

    # Return this code object.
    return func_codeobj

# ....................{ GETTERS ~ attribute : tuple        }....................
#FIXME: Unit test us up, yo. *sigh*
def get_func_codeobject_filename_basename(func: Callable) -> (
    TupleStrOrNoneAndStr):
    '''
    2-tuple ``(module_filename, codeobject_basename)`` such that:

    * ``module_filename`` is either:

      * If the module defining the passed pure-Python callable was physically
        defined in a file on the local filesystem, the absolute filename of that
        file according to the code object underlying that object.
      * Else (e.g., if the passed pure-Python callable was only dynamically
        defined in-memory), :data:`None`.

    * ``codeobject_basename`` is the unqualified basename of the passed
      pure-Python callable according to the code object underlying that object.

    This getter is a high-level convenience simplifying access to this metadata
    for callers requiring both. Why? Because only the 2-tuple of *both* the
    absolute filename and unqualified basename of a callable suffices to
    uniquely identify that callable. The unqualified basename alone does *not*
    suffice, clearly. Clearly. Truly, the word "clearly" means nothing.

    This getter is intentionally *not* memoized (e.g., by the
    ``@callable_cached`` decorator). The caller is advised to do so as needed.

    Parameters
    ----------
    func : Callable
        Pure-Python callable to be inspected.

    Returns
    -------
    tuple[str | None, str]
        2-tuple ``(module_filename, codeobject_basename)`` as described above.

    Raises
    ------
    _BeartypeUtilCallableException
        If the passed callable is *not* pure-Python (e.g., is C-based).
    '''
    assert callable(func), f'{repr(func)} uncallable.'

    # Code object of this callable.
    func_codeobject = get_func_codeobject(func)

    # Absolute filename of the module defining this callable.
    func_filename = get_codeobject_filename(func_codeobject)

    # Unqualified basename of this callable.
    func_basename = get_codeobject_basename(func_codeobject)

    # Return these two uniquely identifying strings.
    return (func_filename, func_basename)

# ....................{ GETTERS ~ attribute : filename     }....................
#FIXME: Unit test us up, please. *sigh*
def get_codeobject_filename(codeobj: CallableCodeObjectType) -> Optional[str]:
    '''
    Absolute filename of the pure-Python source code file physically defining
    the **lexical scope** (i.e., module, class, callable) executed by the passed
    code object if that object is executed by such a file, the string constant
    :data:`beartype._data.func.datafunccodeobj.CODEOBJECT_FILENAME_EVAL` if
    that code object is executed dynamically in-memory outside such a file, *or*
    :data:`None` otherwise (e.g., if that code object fails to even define the
    ``co_filename`` instance variable, as can occur under third-party Python
    interpreters like PyPy).

    Parameters
    ----------
    codeobj : CallableCodeObjectType
        Code object to introspect the absolute filename of.

    Returns
    -------
    Optional[str]
        Either:

        * If this code object defines the ``co_filename`` instance variable, the
          value of that variable.
        * Else, :data:`None`.
    '''
    assert isinstance(codeobj, CallableCodeObjectType), (
        f'{repr(codeobj)} not code object.')

    # Absolute filename of the pure-Python source code file defining that
    # callable if this code object offers that metadata *OR* "None" otherwise.
    #
    # Note that we intentionally do *NOT* assume all code objects to offer this
    # metadata (e.g., by unconditionally returning "func_codeobj.co_filename").
    # Why? Because PyPy yet again. For inexplicable reasons, PyPy provides
    # *ALL* C-based builtins (e.g., len()) with code objects failing to provide
    # this metadata. Yes, this is awful. Yes, this is the Python ecosystem.
    return getattr(codeobj, 'co_filename', None)

# ....................{ GETTERS ~ attribute : basename     }....................
#FIXME: Unit test us up, please. *sigh*
def get_codeobject_basename(codeobj: CallableCodeObjectType) -> str:
    '''
    Unqualified basename of the **physical lexical scope** (i.e., module, class,
    callable) of the passed code object if that object is executed inside a
    scope that physically exists *or* the string constant
    :data:`beartype._data.func.datafunccodeobj.CODEOBJECT_BASENAME_MODULE_OR_EVAL`
    if that code object is executed dynamically in-memory outside such a scope.

    This getter returns the value of the ``co_qualname`` attribute defined on
    this code object.

    Parameters
    ----------
    codeobj : CallableCodeObjectType
        Code object to introspect the absolute filename of.

    Returns
    -------
    str
        Unqualified basename of this code object.
    '''
    assert isinstance(codeobj, CallableCodeObjectType), (
        f'{repr(codeobj)} not code object.')

    # Return the "co_qualname" attribute defined on the passed code object.
    return codeobj.co_qualname  # type: ignore[attr-defined]


#FIXME: Unit test us up, please. *sigh*
def get_codeobject_basename_last(codeobj: CallableCodeObjectType) -> str:
    '''
    Last ``"."``-delimited component of the unqualified basename of the
    **physical lexical scope** (i.e., module, class, callable) of the passed
    code object if that object is executed inside a scope that physically exists
    *or* the string constant
    :data:`beartype._data.func.datafunccodeobj.CODEOBJECT_BASENAME_MODULE_OR_EVAL`
    if that code object is executed dynamically in-memory outside such a scope.

    This getter returns the value of the ``co_name`` attribute defined on this
    code object.

    Parameters
    ----------
    codeobj : CallableCodeObjectType
        Code object to introspect the absolute filename of.

    Returns
    -------
    str
        Last ``"."``-delimited component of the unqualified basename of this
        code object.
    '''
    assert isinstance(codeobj, CallableCodeObjectType), (
        f'{repr(codeobj)} not code object.')

    # Tread trepidatiously, intrepid one-liner!
    return codeobj.co_name
