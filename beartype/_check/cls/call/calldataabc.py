#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
**Beartype call metadata dataclass superclass** (i.e., abstract base class (ABC)
declaring a general-purpose API aggregating *all* common metadata required to
dynamically generate type-checking code by the low-level private
:func:`beartype._check.code.codemain.make_check_expr` factory function on behalf
of high-level public APIs such as the :func:`beartype.beartype` decorator and
:func:`beartype.door.die_if_unbearable` and :func:`beartype.door.is_bearable`
statement-level type-checkers).

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ IMPORTS                            }....................
from abc import abstractmethod
# from beartype.roar import BeartypeDecorHintPep484ForwardRefStrException
from beartype._cave._cavemap import NoneTypeOr
from beartype._check.cls.hint.sane.hintsane import HintSane
from beartype._conf.confmain import BeartypeConf
from beartype._util.cls.metacls.utilmetaclsslot import BeartypeSlottedABCMeta
from beartype._data.typing.datatyping import (
    Decoratee,
    Pep649749HintableAnnotations,
    # TypeException,
    TypeStack,
)
from beartype._data.typing.datatypingport import Hint
from collections.abc import Callable
from typing import (
    TYPE_CHECKING,
    Optional,
)

# ....................{ SUBCLASSES                         }....................
class BeartypeCallDataABC(object, metaclass=BeartypeSlottedABCMeta):
    '''
    **Beartype call metadata dataclass superclass** (i.e., abstract base class
    (ABC) of all dataclass subclasses encapsulating the user-defined callable,
    type, or statement currently being type-checked by the end user).

    This general-purpose API is used to dynamically generate type-checking code
    by the low-level :func:`beartype._check.code.codemain.make_check_expr`
    code factory on behalf of high-level public APIs. Each concrete subclass of
    this ABC aggregates metadata unique to some high-level public API,
    including:

    * The :func:`beartype.beartype` decorator.
    * The :func:`beartype.door.die_if_unbearable` statement-level type-checker.
    * The :func:`beartype.door.is_bearable` statement-level type-checker.

    Attributes
    ----------
    cls_stack : TypeStack
        **Type stack**, defined as either:

        * If an external hierarchy of one or more (nested) types is currently
          being decorated by the :func:`beartype.beartype` decorator, the tuple
          of these types (in nesting order from outermost to innermost type).
        * Else, :data:`None`.

        See also the parameter of the same name accepted by the
        :func:`beartype._decor.decorcore.beartype_object` function.
    decoratee : Callable | type | None
        **Decoratee** (i.e., external callable or class currently being
        decorated by the :func:`beartype.beartype` decorator if any), defined as
        either:

        * If an external callable or class is currently being decorated by the
          :func:`beartype.beartype` decorator, that callable or class.
        * Else, :data:`None`.
    decoratee_annotations : dict[str, Hint] | None
        **Decoratee type hint dictionary**, defined as either:

        * If an external callable is currently being decorated by the
          :func:`beartype.beartype` decorator, the dictionary mapping from the
          name of each annotated parameter or return accepted by that callable
          to the type hint annotating that parameter or return.
        * If an external class is currently being decorated by the
          :func:`beartype.beartype` decorator, the dictionary mapping from the
          name of each annotated class variable defined on that class to the
          type hint annotating that class variable.
        * Else, :data:`None`.

    These attributes are sufficiently ubiquitous to warrant their unconditional
    definition in this ABC, enabling callers to transparently access these
    instance variables regardless of which concrete subclass is being used.
    '''

    # ..................{ CLASS VARIABLES                    }..................
    # Slot all instance variables defined on this object to minimize the time
    # complexity of both reading and writing variables across frequently
    # called @beartype decorations. Slotting has been shown to reduce read and
    # write costs by approximately ~10%, which is non-trivial.
    __slots__ = (
        'cls_stack',
        'decoratee',
        'decoratee_annotations',
    )

    # Squelch false negatives from mypy. This is absurd. This is mypy. See:
    #     https://github.com/python/mypy/issues/5941
    if TYPE_CHECKING:
        cls_stack: TypeStack
        decoratee: Optional[Decoratee]
        decoratee_annotations: Optional[Pep649749HintableAnnotations]

    # Coerce instances of this class to be unhashable, preventing spurious
    # issues when accidentally passing these instances to memoized callables by
    # implicitly raising a "TypeError" exception on the first call to those
    # callables. There exists no tangible benefit to permitting these instances
    # to be hashed (and thus also cached), since these instances are:
    # * Specific to the decorated callable and thus *NOT* safely cacheable
    #   across functions applying to different decorated callables.
    # * In a subset of concrete subclasses, already cached (e.g., via the
    #   acquire_instance() function called by the "beartype._decor.decormain"
    #   submodule).
    #
    # See also:
    #     https://docs.python.org/3/reference/datamodel.html#object.__hash__
    __hash__ = None  # type: ignore[assignment]

    # ..................{ INITIALIZERS                       }..................
    def __init__(
        self,

        # Optional parameters.
        cls_stack: TypeStack = None,
        decoratee: Optional[Decoratee] = None,
        decoratee_annotations: Optional[Pep649749HintableAnnotations] = None,
    ) -> None:
        '''
        Initialize this metadata with the passed parameters.

        Parameters
        ----------
        See also the class docstring. For generality, all parameters are
        optional and default to :data:`None`.
        '''
        assert isinstance(cls_stack, NoneTypeOr[tuple]), (
            f'{repr(cls_stack)} neither tuple nor "None".')
        assert isinstance(decoratee, NoneTypeOr[_DecorateeTypes]), (
            f'{repr(decoratee)} neither callable, class, nor "None".')
        assert isinstance(decoratee_annotations, NoneTypeOr[dict]), (
            f'{repr(decoratee_annotations)} neither dictionary nor "None".')

        # Classify all passed parameters as instance variables.
        self.cls_stack = cls_stack
        self.decoratee = decoratee
        self.decoratee_annotations = decoratee_annotations

    # ..................{ PROPERTIES                         }..................
    #FIXME: Unit test us up, please.
    @property
    def is_minified(self) -> bool:
        '''
        :data:`True` only if this beartype call metadata is already in
        **minified form** (i.e., if this metadata is already the minimal
        metadata required to type-check the callable
        currently being decorated by the :func:`beartype.beartype` decorator at
        the post-decoration time that callable is subsequently called).

        This property is equivalent to the following equality:

        .. code-block:: python

           call_curr.is_minified == (call_curr is call_curr.minify())
        '''

        # Return true by default, as almost *ALL* concrete subclasses of this
        # ABC are already minified.
        return True

    # ..................{ MINIFIERS                          }..................
    def minify(self) -> 'BeartypeCallDataABC':
        '''
        **Beartype callable decorator call minimal metadata** (i.e., dataclass
        encapsulating the minimal metadata required to type-check the
        user-defined callable, type, or statement currently being type-checked
        by the end user) minified from this possibly maximal metadata.

        Specifically:

        * If this metadata is **beartype callable decorator call maximal
          metadata** (i.e.,
          :class:`beartype._check.cls.call.calldatadecorfunc.BeartypeCallDecorFuncData`
          instance), this minifier creates and returns the minimal metadata from
          this maximal metadata by calling the
          :meth:`beartype._check.cls.call.calldatadecorfunc.BeartypeCallDecorFuncData.minify`
          method.
        * Else, this minifier transparently returns this metadata unmodified.
          All other metadata is effectively already "minified."

        Returns
        -------
        BeartypeCallDataABC
            Minimal metadata minified from this possibly maximal metadata.
        '''

        # Return this metadata unmodified, which suffices in the common case for
        # concrete subclasses of this abstract superclass whose implementations
        # store only the minimal metadata required.
        return self

    # ..................{ ABSTRACT ~ resolvers               }..................
    @abstractmethod
    def resolve_hint_pep484_ref_str(
        self,

        # Mandatory parameters.
        conf: BeartypeConf,
        hint: str,
        hint_parent_sane: Optional[HintSane],

        # Optional parameters.
        exception_prefix: str = '',
    ) -> Hint:
        '''
        Resolve the passed :pep:`484`-compliant **stringified forward reference
        type hint** (i.e., string referring to an actual type hint that
        typically has yet to be defined in the local or global scopes of the
        type-checking call encapsulated by this metadata) to that actual hint.

        This resolver is intentionally *not* memoized (e.g., by the
        ``@callable_cached`` decorator). Resolving both absolute *and* relative
        forward references assumes contextual context (e.g., the fully-qualified
        name of the object to which relative forward references are relative to)
        that *cannot* be safely and context-freely memoized away.

        Parameters
        ----------
        conf : BeartypeConf
            **Beartype configuration** (i.e., self-caching dataclass
            encapsulating all flags, options, settings, and other metadata
            configuring this resolution).
        hint : str
            Stringified forward reference type hint to be resolved.
        hint_parent_sane : Optional[HintSane]
            Either:

            * If this forward reference is a **root** (i.e., top-most parent
              hint of a tree of child hints), :data:`None`.
            * Else, this forward reference is a **child** of some parent hint.
              In this case, the **sanified parent type hint metadata** (i.e.,
              immutable and thus hashable object encapsulating *all* metadata
              previously returned by :mod:`beartype._check.convert.convmain`
              sanifiers after sanitizing the possibly PEP-noncompliant parent
              hint of this forward reference into a fully PEP-compliant parent
              hint).
        exception_cls : Type[Exception], default: BeartypeDecorHintForwardRefException
            Type of exception to be raised in the event of a fatal error.
            Defaults to :exc:`.BeartypeDecorHintForwardRefException`.
        exception_prefix : str, default: ''
            Human-readable substring prefixing raised exception messages.
            Defaults to the empty string.

        Returns
        -------
        Hint
            Non-string type hint to which this reference refers.

        Raises
        ------
        exception_cls
            If attempting to dynamically evaluate this reference against both
            the global and local scopes of the type-checking call encapsulated
            by this metadata raises an exception, typically due to this
            reference being syntactically invalid as Python.
        '''

        pass

# ....................{ PRIVATE ~ constants                }....................
_DecorateeTypes = (type, Callable)
'''
Tuple of the types of all possible **decoratees** (i.e., pure-Python callables
and classes currently being directly decorated by the :mod:`beartype.beartype`
decorator).
'''
