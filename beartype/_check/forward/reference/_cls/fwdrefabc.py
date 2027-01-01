#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Beartype **forward reference abstract base classes (ABCs)** (i.e., low-level
class hierarchy deferring the resolution of a stringified type hint referencing
an attribute that has yet to be defined and annotating a class or callable
decorated by the :func:`beartype.beartype` decorator).

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ IMPORTS                            }....................
from beartype.roar import BeartypeDecorHintForwardRefException
from beartype._cave._cavefast import HintPep484749RefObjectType
from beartype._check.cls.call.calldataabc import BeartypeCallDataABC
from beartype._check.forward.reference._cls.fwdrefmeta import (
    BeartypeForwardRefMetaclass)
from beartype._check.cls.hint.sane.hintsane import HintSane
from beartype._conf.confmain import BeartypeConf
from beartype._data.typing.datatyping import (
    FuncLocalParentCodeObjectWeakref,
    LexicalScopeMutable,
)
from typing import (
    NoReturn,
    Optional,
)

# ....................{ SUPERCLASSES                       }....................
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
# CAUTION: The names of *ALL* class variables declared below *MUST* be both:
# * Prefixed by "__".
# * Suffixed by "_beartype__".
#
# If this is *NOT* done, these variables could induce a namespace conflict with
# user-defined subpackages, submodules, and classes of the same names
# concatenated via the BeartypeForwardRefMetaclass.__getattr__() dunder method.
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

#FIXME: Unit test us up, please.
class BeartypeForwardRefABC(object, metaclass=BeartypeForwardRefMetaclass):
    '''
    Abstract base class (ABC) of all **forward reference proxy subclasses**
    (i.e., classes whose
    :class:`beartype._check.forward.reference._cls.fwdrefmeta.BeartypeForwardRefMetaclass`
    metaclass defers the resolution of forward reference type hints referencing
    type hints that have yet to be defined in the lexical scopes of external
    callers).

    Note that the call to the low-level
    :func:`beartype._util.cls.utilclsmake.make_type` factory function performed
    by the higher-level
    :func:`beartype._check.forward.reference.fwdrefproxy._proxy_hint_ref` proxy
    function defines these additional class attributes on *all* subclasses of
    this ABC, which are thus guaranteed to exist at early proxy creation without
    requiring this proxy to be resolved to its target referent type hint:

    * ``__module__``, the fully-qualified name of the module containing the
      target referent type hint this proxy subclass refers to.
    * ``__name__``, the unqualified basename of the target referent type hint
      this proxy subclass refers to.

    Caveats
    -------
    **This ABC prohibits instantiation.** This ABC *only* exists to sanitize,
    simplify, and streamline the definition of subclasses passed as the second
    parameter to the :func:`isinstance` builtin, whose
    :class:`.BeartypeForwardRefMetaclass.__instancecheck__` dunder method then
    implicitly resolves the forward references encapsulated by those subclasses.
    The :func:`.make_forwardref_subtype` function dynamically creates and
    returns one concrete subclass of this ABC for each unique forward reference
    required by the :func:`beartype.beartype` decorator, whose :attr:`hint_name`
    class variable is the name of the attribute referenced by that reference.
    '''

    # ....................{ CLASS VARS ~ mandatory         }....................
    __call_curr_beartype__: BeartypeCallDataABC = None  # type: ignore[assignment]
    '''
    **Beartype call metadata** (i.e., dataclass aggregating *all* common
    metadata encapsulating the user-defined callable, type, or statement
    currently being type-checked by the end user).

    This class variable is mandatory but defaults to :data:`None` to improve
    debuggability in the event of developer error [read: us].
    '''


    __conf_beartype__: BeartypeConf = None  # type: ignore[assignment]
    '''
    **Beartype configuration** (i.e., self-caching dataclass encapsulating all
    settings configuring type-checking for the referent referred to by this
    forward reference subclass).

    This class variable is mandatory but defaults to :data:`None` to improve
    debuggability in the event of developer error [read: us].
    '''


    __exception_prefix_beartype__: str = 'Forward reference '
    '''
    Human-readable substring prefixing exception messages raised by methods
    defined by this ABC, the metaclass of this ABC, and concrete subclasses of
    this ABC.

    Caveats
    -------
    **Callers are advised to call the**
    :func:`beartype._check.forward.reference.fwdrefset.set_beartype_ref_proxies_classvars_uninitted`
    **setter to overwrite both this and other defaults for this substring across
    multiple forward reference proxies simultaneously with a more contextually
    specific substring.** This substring temporarily defaults to a globally
    reasonable substring until subsequently replaced with yet another temporary
    default for each concrete subclass by
    :func:`beartype._check.forward.reference.fwdrefproxy._proxy_hint_ref`.
    However, both of these defaults are inappropriate for leaking to end users.
    '''


    __hint_str_beartype__: str = None  # type: ignore[assignment]
    '''
    Stringified type hint expression by this forward reference subclass. If this
    expression originates from:

    * A :pep:`484`-compliant quoted forward reference, this expression is either
      the absolute (i.e., fully-qualified) or relative (i.e., unqualified) name
      of this unresolved type hint to be proxied.
    * A :pep:`749`-compliant unquoted forward reference, this expression is an
      arbitrary Python expression to be proxied. Like :pep:`484`-compliant
      quoted forward references, this expression may be constrained to the
      absolute or relative name of an unresolved hint. Unlike
      :pep:`484`-compliant quoted forward references, this expression could be
      an arbitrary Python expression that is *not* trivially reducible to a
      simple string.

    This class variable is mandatory but defaults to :data:`None` to improve
    debuggability in the event of developer error [read: us].
    '''


    __hint_parent_sane_beartype__: Optional[HintSane] = None
    '''
    Either:

    * If this forward reference is a **root** (i.e., top-most parent hint of a
      tree of child hints), :data:`None`.
    * Else, this forward reference is a **child** of some parent hint. In this
      case, **sanified parent type hint metadata** (i.e., immutable and thus
      hashable object encapsulating *all* metadata previously returned by
      :mod:`beartype._check.convert.convmain` sanifiers after sanitizing the
      possibly PEP-noncompliant parent hint of this forward reference into a
      fully PEP-compliant parent hint).
    '''

    # ....................{ CLASS VARS ~ optional          }....................
    __hint_pep749_ref_beartype__: Optional[HintPep484749RefObjectType] = None
    '''
    :pep:`749`-compliant **forward reference type hint** (i.e.,
    higher-level pure-Python object-oriented :class:`annotationlib.ForwardRef`
    object defining a dynamically resolvable reference referring to the
    lower-level type hint encapsulated by this forward reference subclass) if
    this subclass originates from such an object *or* :data:`None` otherwise
    (i.e., if this subclass does *not* originate from such an object).
    '''


    __scope_name_beartype__: Optional[str] = None
    '''
    Fully-qualified name of the lexical scope to which the type hint referenced
    by this forward reference subclass is relative if that type hint is relative
    (i.e., if :attr:`__hint_str_beartype__` is relative) *or* ignored otherwise
    (i.e., if :attr:`__hint_str_beartype__` is absolute).

    Caveats
    -------
    **Callers should not assume this class variable to be a non-empty string.**
    Specifically, if this proxy encapsulates a:

    * :pep:`484`-compliant stringified forward reference type hint, this name is
      guaranteed to be a non-empty string.
    * :pep:`749`-compliant object-oriented forward reference type hint, this
      name is either a non-empty string *or* :data:`None` (depending on that
      hint).
    '''


    __func_local_parent_codeobj_weakref_beartype__: (
        FuncLocalParentCodeObjectWeakref) = None
    '''
    C-based **weak reference proxy** (i.e., :class:`weakref.ref` object) weakly
    referring to the C-based code object underlying the lexical scope of the
    parent type or callable whose body locally defines the **locally decorated
    callable** (i.e., :func:`beartype.beartype`-decorated pure-Python callable
    locally defined inside another pure-Python callable) if this forward
    reference proxy subtype proxies a :pep:`484`-compliant stringified forward
    reference type hint annotating a locally decorated callable *or*
    :data:`None` otherwise (i.e., if that hint annotates either no decorated
    callable *or* a globally decorated callable).

    Caveats
    -------
    This weak reference proxy intentionally proxies a **stack frame code
    object** (i.e., the
    :attr:`beartype._cave._cavefast.CallableCodeObjectType.f_code` instance
    variable providing the lower-level code object underlying a higher-level
    stack frame) rather than a stack frame itself. Why? Because CPython
    currently prohibits weak references to stack frames: e.g.,

    .. code-block:: python

       >>> import sys, weakref
       >>> weakref.ref(sys._getframe())
       TypeError: cannot create weak reference to 'frame' object

    Motivation
    ----------
    This class variable enables this subtype to conditionally resolve an
    otherwise unresolvable edge case. Generally speaking, there exist four
    different kinds of stringified forward references (in decreasing order of
    resolution triviality and thus efficiency as well):

    * **References trivially resolveable at early decoration time.** In this
      case, *no* forward reference proxy subtype is required at all. Instead,
      the referent a reference refers to is resolved during decoration. In the
      following example, since the user imports the :pep:`585`-compliant generic
      :class:`collections.abc.Collection` *before* annotating the
      :func:`beartype.`beartype`-decorated ``muh_easy_func`` function by the
      reference ``'Collection[str]'`` *and* since the :class:`str` builtin
      requires no importation, the :func:`beartype.`beartype` decorator fully
      resolves that reference at decoration time (*without* needing to create a
      forward reference proxy subtype): e.g.,

      .. code-block:: python

         from beartype import beartype
         from collections.abc import Collection

         # @beartype resolves 'Collection[str]' immediately at decoration time!
         @beartype
         def muh_easy_func(muh_arg: 'Collection[str]'): ...

    * **References globally resolveable at later call time.** Suppose that
      references *cannot* be trivially resolved at early decoration time but
      that these references are either:

      * The absolute names of global type hints defined in external modules.
        These references can be globally resolved at later call time by
        dynamically importing those external modules and then accessing those
        hints from the global scopes of those modules.
      * The relative names of global type hints that have yet to be defined in
        the current module. These references can be globally resolved at later
        call time by trivially accessing those hints from the global scope of
        the current module (which requires no importation, obviously).

      To do so, the :func:`beartype.beartype` decorator replaces each
      unresolvable reference annotating the decorated callable by a forward
      reference proxy subtype encapsulating those absolute names. In the
      following example, since the user failed to import the
      :pep:`585`-compliant generic :class:`collections.abc.Collection` *before*
      annotating the :func:`beartype.`beartype`-decorated ``muh_harder_func``
      function by the reference ``'Collection[str]'``, the
      :func:`beartype.`beartype` decorator has no choice but to wrap that
      reference by a forward reference proxy subtype. That proxy then
      subsequently resolves that reference on the first call to that function by
      dynamically importing that generic from its module: e.g.,

      .. code-block:: python

         from beartype import beartype

         # @beartype wraps this forward reference by a forward reference proxy!
         @beartype
         def muh_harder_func(muh_arg: 'collections.abc.Collection[str]'): ...

         # @beartype resolves that forward reference at call time (i.e., now)!
         muh_harder_func(('This', 'is', 'harder', 'than', 'it', 'looks.'))

    * **References locally resolveable at later local call time.** Suppose that
      references *cannot* be trivially resolved at early decoration time but
      that these references are neither the absolute names of global type hints
      defined in external modules *nor* the relative names of global type hints
      that have yet to be defined in the current module. By elimination, these
      references *must* be the relative names of local type hints that have yet
      to be defined in the local scopes of the parent callables defining the
      :func:`beartype.beartype`-decorated callables annotated by these
      references. Further suppose that these callables are subsequently called
      in the same local scopes. These references can then be locally resolved at
      that call time by non-trivially (in order):

      #. Introspecting up the call stack for the first stack frame whose code
         object is the same code object weakly referred to by this
         ``__func_local_parent_codeobj_weakref_beartype__`` class variable.
      #. Dynamically resolving this reference against the global and local scope
         of that stack frame.

      In the following example, since the :func:`beartype.`beartype`-decorated
      ``muh_hardest_func`` function is locally defined by the parent
      ``muh_parent_func`` function *and* since the :pep:`484`-compliant generic
      ``MuhLocalType`` is undefined at the time ``muh_hardest_func`` is defined,
      the :func:`beartype.`beartype` decorator has no choice but to wrap the
      reference ``'MuhLocalType[str]'`` by a forward reference proxy subtype.
      That proxy then subsequently resolves that reference on the first call to
      that function in the same local scope (as described above): e.g.,

      .. code-block:: python

         def muh_parent_func():
             from beartype import beartype

             # @beartype wraps this forward reference by a reference proxy!
             @beartype
             def muh_hardest_func(muh_arg: 'MuhLocalType[str]'): ...

             class MuhLocalType[T](): ...

             # @beartype resolves that reference at this local call time!
             muh_hardest_func(MuhLocalType[str]())

    * **References totally unresolveable at later call time.** Suppose that
      references *cannot* be trivially resolved at early decoration time, that
      these references are the relative names of local type hints that have
      yet to be defined in the local scopes of the parent callables defining the
      :func:`beartype.beartype`-decorated callables annotated by these
      references, and that these callables are only subsequently called outside
      those local scopes. In this case, the stack frame whose code object is the
      same code object weakly referred to by this
      ``__func_local_parent_codeobj_weakref_beartype__`` class variable no
      longer exists! Since the call stack no longer contains a relevant stack
      frame, those hints are inaccessible. Although these proxies could raise a
      fatal exception in this edge case, doing so would only constitute a false
      positive and thus be harmful to QA. Why? Because pure static type-checkers
      (e.g., :mod:`mypy`) *can* resolve these references. Although unresolveable
      from the limited purview of runtime type-checking, these references are
      entirely PEP-compliant and thus nonetheless valid. These proxies thus have
      *no* choice but to conditionally ignore these references by dynamically
      reducing them to the ignorable :class:`object` superclass.

      In the following example, since the :func:`beartype.`beartype`-decorated
      ``muh_hardest_func`` function is locally defined by the parent
      ``muh_parent_func`` function, since the :pep:`484`-compliant generic
      ``MuhLocalType`` is undefined at the time ``muh_hardest_func`` is defined,
      *and* since ``muh_hardest_func`` is only externally called after being
      returned by ``muh_parent_func``, the proxy wrapping the reference
      ``'MuhLocalType[str]'`` has no choice but to ignore that reference by
      reducing it to :class:`object` on the first call to that function in the
      external global scope (as described above): e.g.,

      .. code-block:: python

         def muh_parent_func():
             from beartype import beartype

             # @beartype wraps this forward reference by a reference proxy!
             @beartype
             def muh_hardest_func(muh_arg: 'MuhLocalType[str]'): ...

             class MuhLocalType[T](): ...
             return muh_hardest_func, MuhLocalType

         muh_hardest_func, SomeNonlocalType = muh_parent_func()

         # @beartype *CANNOT* resolve that reference at this local call time!
         # Technically, this call satisfies the forward reference annotating
         # this function. Pragmatically, @beartype has *NO* means of resolving
         # that forward reference and thus falls back to silently ignoring it.
         muh_hardest_func(SomeNonlocalType[str]())
    '''

    # ....................{ INITIALIZERS                   }....................
    def __new__(cls, *args, **kwargs) -> NoReturn:
        '''
        Prohibit instantiation by unconditionally raising an exception.
        '''

        # Instantiatable. It's a word or my username isn't @UncleBobOnAStick.
        raise BeartypeDecorHintForwardRefException(
            f'{repr(BeartypeForwardRefABC)} subclass '
            f'{repr(cls)} not instantiatable.'
        )

# ....................{ SUPERCLASSES ~ subscription        }....................
#FIXME: Unit test us up, please.

# Note that this subclass is referenced in class scope by subsequent subclasses
# and thus intentionally declared first.
class BeartypeForwardRefSubbedABC(BeartypeForwardRefABC):
    '''
    Abstract base class (ABC) of all **subscripted forward reference
    subclasses** (i.e., classes whose :class:`.BeartypeForwardRefMetaclass`
    metaclass defers the resolution of stringified type hints referencing actual
    type hints that have yet to be defined, subscripted by any arbitrary
    positional and keyword parameters).

    Subclasses of this ABC typically encapsulate user-defined generics that have
    yet to be declared (e.g., ``"MuhGeneric[int]"``).

    Caveats
    -------
    **This ABC currently ignores subscription.** Technically, this ABC *does*
    store all positional and keyword parameters subscripting this forward
    reference. Pragmatically, this ABC otherwise silently ignores these
    parameters by deferring to the superclass :meth:`.is_instance` method (which
    reduces to the trivial :func:`isinstance` call). Why? Because **generics**
    (i.e., :class:`typing.Generic` subclasses) themselves behave in the exact
    same way at runtime.
    '''

    # ....................{ PRIVATE ~ class vars           }....................
    __args_beartype__: tuple = None  # type: ignore[assignment]
    '''
    Tuple of all positional arguments subscripting this forward reference.
    '''


    __kwargs_beartype__: LexicalScopeMutable = None  # type: ignore[assignment]
    '''
    Dictionary of all keyword arguments subscripting this forward reference.
    '''


#FIXME: Unit test us up, please.
class BeartypeForwardRefSubbableABC(BeartypeForwardRefABC):
    '''
    Abstract base class (ABC) of all **subscriptable forward reference
    subclasses** (i.e., classes whose :class:`.BeartypeForwardRefMetaclass`
    metaclass defers the resolution of stringified type hints referencing actual
    type hints that have yet to be defined, transparently permitting these type
    hints to be subscripted by any arbitrary positional and keyword parameters).
    '''

    # ....................{ DUNDERS                        }....................
    @classmethod
    def __class_getitem__(
        cls, *args, **kwargs) -> type[BeartypeForwardRefSubbedABC]:
        '''
        Create and return a new **subscripted forward reference subclass**
        (i.e., concrete subclass of the :class:`.BeartypeForwardRefSubbedABC`
        abstract base class (ABC) deferring the resolution of the type hint with
        the passed name, subscripted by the passed positional and keyword
        arguments).

        This dunder method enables this forward reference subclass to
        transparently masquerade as any subscriptable type hint factory,
        including subscriptable user-defined generics that have yet to be
        declared (e.g., ``"MuhGeneric[int]"``).

        This dunder method is intentionally *not* memoized (e.g., by the
        :func:`callable_cached` decorator). Ideally, this dunder method *would*
        be memoized. Sadly, there exists no means of efficiently caching either
        non-variadic or variadic keyword arguments. Although technically
        feasible, doing so imposes practical costs defeating the entire point of
        memoization.
        '''

        # Avoid circular import dependencies.
        from beartype._check.forward.reference.fwdrefproxy import (
            proxy_hint_pep484_ref_str_subbed)

        # Create and return a new subscripted forward reference proxy extending
        # this subscriptable forward reference proxy with the passed parameters.
        return proxy_hint_pep484_ref_str_subbed(
            call_curr=cls.__call_curr_beartype__,
            conf=cls.__conf_beartype__,
            exception_prefix=cls.__exception_prefix_beartype__,
            func_local_parent_codeobj_weakref=(
                cls.__func_local_parent_codeobj_weakref_beartype__),
            scope_name=cls.__scope_name_beartype__,  # type: ignore[arg-type]
            hint_name=cls.__hint_str_beartype__,
            hint_parent_sane=cls.__hint_parent_sane_beartype__,
            args=args,
            kwargs=kwargs,
        )

# ....................{ TUPLES                             }....................
BeartypeForwardRefSubbableABC_BASES = (BeartypeForwardRefSubbableABC,)
'''
1-tuple containing *only* the :class:`.BeartypeForwardRefSubbableABC`
superclass to reduce space and time consumption.
'''


BeartypeForwardRefSubbedABC_BASES = (BeartypeForwardRefSubbedABC,)
'''
1-tuple containing *only* the :class:`.BeartypeForwardRefSubbedABC`
superclass to reduce space and time consumption.
'''
