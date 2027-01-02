#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Beartype **sanified type hint metadata dataclass** (i.e., class aggregating
*all* metadata returned by :mod:`beartype._check.convert.convmain` sanifiers).

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ TODO                               }....................
#FIXME: *IMPLEMENT THE INHERITANCE WALL.* Pretty critical. Grep the codebase for
#"HINT_SIGNS_NONPHYSICAL" for further details on this. So fun! So typing! *sigh*

# ....................{ IMPORTS                            }....................
from beartype.roar._roarexc import _BeartypeDecorHintSanifyException
from beartype._cave._cavemap import NoneTypeOr
from beartype._data.kind.datakindiota import (
    SENTINEL,
    Iota,
)
from beartype._data.kind.datakindmap import FROZENDICT_EMPTY
from beartype._data.kind.datakindset import FROZENSET_EMPTY
from beartype._data.typing.datatyping import FrozenSetHintSigns
from beartype._data.typing.datatypingport import (
    Hint,
    TypeArgUnpackedToHintImmutable,
)
from beartype._util.cls.metacls.utilmetaclsslot import BeartypeSlottedMetaclass
from beartype._util.kind.maplike.utilmapfrozen import (
    FrozenDict,
    FrozenDictHashableToInt,
)
from beartype._util.utilobjmake import permute_object
from beartype._util.utilobjtest import is_object_hashable
from collections.abc import Iterable
from typing import (
    TYPE_CHECKING,
    Any,
    Optional,
    Union,
)

# ....................{ FACTORIES                          }....................
#FIXME: Unit test us up, please.
def make_hint_sane(
    hint_parent_sane: Optional['HintSane'], **kwargs) -> 'HintSane':
    '''
    **Sanified type hint metadata** (i.e., immutable and thus hashable object
    encapsulating *all* metadata returned by some
    :mod:`beartype._check.convert.convmain` sanifier after sanitizing a possibly
    PEP-noncompliant hint into a fully PEP-compliant hint), initialized by all
    passed keyword parameters as possibly sanified child type hint metadata of
    the passed sanified parent type hint metadata (if any).

    This factory propagates (cascades) all previously sanified metadata
    associated with this parent hint (e.g., type variable lookup tables) down
    onto this child hint and is thus preferable to directly (and usually
    unsafely) instantiating the lower-level :class:`.HintSane` type.

    Parameters
    ----------
    hint_parent_sane : Optional[HintSane]
        Either:

        * If this recursable hint is a root type hint, :data:`None`.
        * Else, **sanified parent type hint metadata** (i.e., immutable and thus
          hashable object encapsulating *all* metadata previously returned by
          :mod:`beartype._check.convert.convmain` sanifiers after sanitizing
          the possibly PEP-noncompliant parent hint of this recursable hint into
          a fully PEP-compliant parent hint).

    All remaining keyword parameters are passed as is to the lower-level
    :meth:`.HintSane.__init__` initializer.

    Returns
    -------
    HintSane
        Sanified type hint metadata initialized by all passed keyword parameters
        *except* the ``hint_parent_sane`` parameter, which this factory function
        internally uses to decide how to instantiate this metadata.
    '''
    assert isinstance(hint_parent_sane, NoneTypeOr[HintSane]), (
        f'{repr(hint_parent_sane)} neither sanified hint metadata nor "None".')

    # Return either...
    return (
        # If this hint has *NO* parent, this is a root hint. In this case, the
        # lower-level "HintSane" type directly instantiated by these parameters;
        HintSane(**kwargs)
        if hint_parent_sane is None else
        # Else, this hint has a parent and is thus a child hint. In this case,
        # the lower-level "HintSane" type defined as the composite of (in
        # order):
        # * *ALL* previously sanified metadata associated with this parent hint
        #   (e.g., type variable lookup table).
        # * *ALL* remaining passed keyword parameters, thus silently overriding
        #   parent-specific metadata where the two collide.
        hint_parent_sane.permute_sane(**kwargs)
    )

# ....................{ METACLASSES                        }....................
#FIXME: Unit test us up, please.
class _HintSaneMetaclass(BeartypeSlottedMetaclass):
    '''
    Metaclass of all **sanified type hint metadata** (i.e., immutable and thus
    hashable object encapsulating *all* metadata returned by some
    :mod:`beartype._check.convert.convmain` sanifier after sanitizing a possibly
    PEP-noncompliant hint into a fully PEP-compliant hint).

    This metaclass augments the standard root metaclass :class:`type` with
    sanified type hint metadata-aware caching. When an external caller attempts
    to instantiate the :class:`.HintSane` type against an arbitrary type hint
    (e.g., ``HintSane(list[str])``), this metaclass efficiently (in order):

    #. Decides whether that hint is memoizable or not. If that caller passed:

       * *No* optional keyword parameters on instantiating that type against
         that hint (e.g., ``HintSane(list[int])``), that hint is memoizable.
       * *Any* optional keyword parameters on instantiating that type against
         that hint (e.g., ``HintSane(hint=list[T], typearg_to_hint_sub={T: int})``),
         that hint is unmemoizable.

    #. If that hint is unmemoizable, inefficiently returns a new unmemoized
       instance of that type against those parameters.
    #. If an instance of that type has already been cached for that hint,
       returns that instance directly.
    #. Instantiates a new instance of that type passed that hint.
    #. Caches that instance against that hint for subsequent reuse.
    #. Returns that instance.

    This metaclass is superior to the usual approach of implementing the caching
    design pattern: overriding the :meth:`__new__` method of a cached type to
    conditionally create a new instance of that type only if an instance has
    *not* already been created. Why? Because that approach unavoidably re-calls
    the :meth:`__init__` method of a previously initialized singleton instance
    on each instantiation of that type. Doing so is usually considered harmful.

    This metaclass instead guarantees that the :meth:`__init__` method of a
    cached instance is only called exactly once on the first instantiation of
    that type.

    See Also
    --------
    https://stackoverflow.com/a/8665179/2809027
        StackOverflow answer strongly inspiring this implementation.
    '''

    # ..................{ INSTANTIATORS                      }..................
    def __call__(
        cls: '_HintSaneMetaclass',

        # Mandatory parameters.
        hint: Hint,

        # Optional keyword-only parameters.
        **kwargs,
    ) -> 'HintSane':
        '''
        Factory constructor magically instantiating and returning a possibly
        cached instance of the :class:`HintSane` type appropriate for
        encapsulating the passed low-level type hint and optional keyword
        parameters passed to the :meth:`HintSane.__init__` method.

        Parameters
        ----------
        cls : _HintSaneMetaclass
            The :class:`HintSane` type, whose type is this metaclass.
        hint : Hint
            Low-level type hint to be wrapped by an :class:`HintSane` instance.

        All remaining optional keyword parameters are passed as is to the
        :meth:`HintSane.__init__` method.

        Returns
        -------
        HintSane
            :class:`HintSane` object wrapping this hint.
        '''
        # print(f'[ _TypeHintMetaclass.__call__(hint={repr(hint)}, **kwargs={kwargs}) ]')

        # True only if this hint is hashable.
        is_hint_hashable = is_object_hashable(hint)

        # If this hint is unhashable, this hint is also unmemoizable. Why?
        # Because hints are memoized as hashable dictionary keys. In this case,
        # notify the caller and avoid attempting to memoize this hint below.
        if not is_hint_hashable:
            kwargs['is_check_expr_cacheable'] = False
        # Else, this hint is hashable.

        #FIXME: Actually, keyword parameters totally *CAN* be memorized. We even
        #do so elsewhere! Just efficiently convert from keyword to positional
        #parameters in a tuple to memoize this properly. Not worth the pain at
        #the moment. Still, worth noting. *shrug*
        # If the caller passed one or more optional keyword parameters, this
        # sanified hint metadata *CANNOT* be memoized. In this case, create an
        # unmemoized instance of that metadata in the standard way.
        if kwargs:
            # print('[ _HintSaneMetaclass.__call__ ] instantiating unmemoized...')
            hint_sane = super().__call__(hint, **kwargs)
        # Else, this sanified hint metadata can be memoized. In this case...
        else:
            # Sanified hint metadata previously cached against this hint if any
            # *OR* the sentinel placeholder otherwise.
            hint_sane = _HINT_TO_HINTSANE_get(hint, SENTINEL)

            # If this metadata has yet to be cached, sanify this hint and cache
            # the resulting metadata against this hint.
            if hint_sane is SENTINEL:
                hint_sane = _HINT_TO_HINTSANE[hint] = super().__call__(hint)
            # Else, this metadata has already been cached.

        # Return this metadata.
        return hint_sane  # pyright: ignore

# ....................{ CLASSES                            }....................
#FIXME: Unit test us up, please.
class HintSane(object, metaclass=_HintSaneMetaclass):
    '''
    **Sanified type hint metadata** (i.e., immutable and thus hashable object
    encapsulating *all* metadata returned by some
    :mod:`beartype._check.convert.convmain` sanifier after sanitizing a possibly
    PEP-noncompliant hint into a fully PEP-compliant hint).

    Caveats
    -------
    **Callers should avoid instantiating this class directly,** which fails to
    propagate sanified type hint metadata from parent to child type hints
    through the tree of type hints rooted at the current root type hint. For
    safety, this class is *only* safe instantiable by calling the higher-level
    :func:`.make_hint_sane` factory function, which correctly propagates.

    **Callers should avoid modifying this metadata.** For efficiency, this class
    does *not* explicitly prohibit modification of this metadata. Nonetheless,
    this class is implemented under the assumption that callers *never* modify
    this metadata. This metadata is effectively frozen. Any attempts to modify
    this metadata *will* induce nondeterminism throughout :mod:`beartype`,
    especially in memoized callables accepting and/or returning this metadata.

    Attributes
    ----------
    hint : Hint
        Type hint sanified (i.e., sanitized) from a possibly insane type hint
        into a hopefully sane type hint by a
        :mod:`beartype._check.convert.convmain` function.
    hint_parents_signs : FrozenSetHintSigns
        Frozen set of the signs uniquely identifying all **child-varying
        transitive parent type hints** of the current type hint (i.e.,
        transitive parent type hints whose existence requires :mod:`beartype` to
        vary the type-checking code it dynamically generates for child type
        hints transitively subscripting those parent type hints). Most type
        hints are *not* child-varying but instead **child-invariant** (i.e.,
        context-free with respect to subscription such that :mod:`beartype`
        dynamically generates the same type-checking code for the same type
        hints regardless of whether those type hints transitively subscript
        parent type hints or not). Thus, this frozen set intentionally excludes
        the signs of most type hints. Prominent examples of child-varying
        transitive parent type hints whose signs are tracked by this frozen set
        include:

        * **Subclass parent type hints** (i.e., either :pep:`484`-compliant
          ``typing.Type[...]`` *or* :pep:`585`-compliant ``type[...]`` type
          hints). Since most typing standards ultimately reduce to a series of
          :func:`isinstance`-based runtime type-checks, most type hints could be
          considered **instance type hints.** Subclass type hints are an obvious
          exception, instead reducing to a series of :func:`issubclass`-based
          runtime type-checks. Type hint reducers returning type hints
          unsuitable for being passed as the second parameter to the
          :func:`issubclass` builtin are encouraged to test whether the
          :data:`beartype._data.hint.sign.datahintsigns.HintSignType` sign is in
          this frozen set and, if so, conditionally transform this current type
          hint into an output type hint suitable for being passed as that
          parameter. Examples include:

          * :pep:`484`-compliant **unsubscripted type hint factories** (e.g.,
            :obj:`typing.List`), which are *not* actually types and thus
            unsuitable for being passed as the second parameter to the
            :func:`issubclass` builtin.
          * :pep:`484`- and :pep:`585`-compliant **subscripted type hints**
            (e.g., ``list[int]``), which are also *not* actually types and thus
            unsuitable for being passed as the second parameter to the
            :func:`issubclass` builtin.
          * :pep:`593`-compliant **metahints** (i.e., type hints of the form
            ``typing.Annotated[hint, obj_1, ..., obj_2]``). *All* arbitrary
            objects following the first child type hint subscripting a metahint
            are irrelevant to a transitive parent subclass type hint and should
            thus be stripped by the :pep:`593`-specific reducer. For example,
            subclass type hints of the forms:

            * ``typing.Type[typing.Annotated[cls, ...]]`` *or*
              ``type[typing.Annotated[cls, ...]]`` should be reduced to
              ``typing.Type[type]`` *or* ``type[type]``.
            * ``typing.Type[typing.Union[cls1, typing.Annotated[cls2, ...]]]``
              *or* ``type[typing.Union[cls1, typing.Annotated[cls2, ...]]]``
              should be reduced to ``typing.Type[typing.Union[cls1, cls2]]``
              *or* ``type[typing.Union[cls1, cls2]]``.
    hint_recursable_to_depth : frozendict[Hashable, int]
        Recursion guard implemented as a frozen dictionary mapping from each
        **transitive recursable parent hint** (i.e., direct or indirect parent
        hint of this sanified child hint such that that parent hint explicitly
        supports recursion) to that parent hint's **recursion depth** (i.e.,
        total number of times that parent hint has been visited during the
        current search from the root type hint down to this sanified child
        hint). If a previously visited child child hint subscripting this child
        hint already resides in this recursion guard, that child child hint has
        already been visited by prior iteration and is thus recursive. Since
        recursive hints are valid (rather than constituting an unexpected
        error), callers are expected to detect this valid use case and silently
        short-circuit infinite recursion by avoiding revisiting previously
        visited recursive hints. How? By iteratively calling the pair of:

        * The
          :func:`beartype._check.convert._reduce._redrecurse.is_hint_recursive`
          tester *before* attempting to reduce any possibly insane forms of this
          sanified hint. If that tester returns :data:`True`, that reducer
          should return the
          :obj:`beartype._check.cls.hint.sane.hintsane.HINT_SANE_RECURSIVE` singleton
          rather than performing its customary reduction.
        * The
          :func:`beartype._check.convert._reduce._redrecurse.make_hint_sane_recursable`
          factory *after* performing its customary reduction, preventing the
          next recursive call of that reducer when passed any possibly insane
          forms of this sanified hint from inducing infinite recursion.

        Confused? Welcome to Recursive Land: "Where nothing makes sense and you
        can never get off Guido's Wild Ride."
    is_check_expr_cacheable : bool
        :data:`True` only if the pure-Python expression dynamically generated by
        the low-level :func:`beartype._check.code.codemain.make_check_expr` code
        factory to type-check this sanified type hint is **cacheable** (i.e.,
        memoizable). Although this is the common case, the type-checking code
        generated for some hints is **contextual** (i.e., conditionally depends
        on local or global state associated with the callable, scope, or type
        annotated by this hint). Contextual code is uncachable. This includes
        type-checking code generated for:

        * The :pep:`673`-compliant :obj:`typing.Self` singleton type hint, which
          contextually depends on the current **type stack** (i.e., hierarchy of
          types currently decorated by the :func:`beartype.beartype` decorator).
        * *All* :pep:`484`-compliant **stringified forward reference type
          hints** (e.g., ``list['OuterType.InnerType[T]']``), which may refer to
          arbitrary attributes relative to the local and global scopes of the
          currently decorated callables and types. Moreover, disambiguating
          ``"."``-delimited relative nested classnames from ``"."``-delimited
          absolute package and module names *cannot* be decided merely through
          trivial string parsing. Resolving *any* stringified forward reference
          contextually depends on these local and global scopes. For example,
          the same stringified forward reference ``'list[str]'`` refers to the
          standard :pep:`585`-compliant type hint ``list[str]`` in the first
          following type hint but then contextually refers to a user-defined
          :pep:`585`-compliant subscripted generic shadowing the builtin
          :class:`list` type in the second following type hint:

          .. code-block:: python

             # "'list[str]'" refers to the standard type hint "list[str]" here.
             @beartype
             def muh_sane_func(muh_sane_arg: 'list[str]') -> None: pass

             # Shadow the builtin "list" and "str" types, because insane.
             class list[T](): ...
             class str(): ...

             # "'list[str]'" refers to this non-standard "list" generic
             # subscripted by this non-standard "str" type here.
             @beartype
             def muh_insane_func(muh_insane_arg: 'list[str]') -> None: pass
    typearg_to_hint_sub : TypeArgUnpackedToHintImmutable
        **Type parameter lookup table** (i.e., frozen dictionary mapping from
        all **PEP-compliant unpacked type parameters** (i.e.,
        :pep:`484`-compliant type variable, :pep:`612`-compliant unpacked
        parameter specification, or :pep:`646`-compliant unpacked type variable
        tuple) originally parametrizing the unsubscripted forms of all
        transitive parent hints of this hint if any to the corresponding child
        hints subscripting those parent hints). This table enables a proper
        subset of type parameters to be efficiently reduced to non-type
        parameters during dynamic generation of type-checking code, including:

        * :pep:`484`- or :pep:`585`-compliant **subscripted generics.** For
          example, this table enables runtime type-checkers to reduce the
          semantically useless pseudo-superclass ``list[T]`` to the
          semantically useful pseudo-superclass ``list[int]`` at decoration time
          in the following example:

          .. code-block:: python

             class MuhGeneric[T](list[T]): pass

             @beartype
             def muh_func(muh_arg: MuhGeneric[int]) -> None: pass

        * :pep:`695`-compliant **subscripted type aliases.** For example, this
          table enables runtime type-checkers to reduce the semantically useless
          type hint ``muh_type_alias[float]`` to the semantically useful type
          hint ``float | int`` at decoration time in the following example:

          .. code-block:: python

             type muh_type_alias[T] = T | int

             @beartype
             def muh_func(muh_arg: muh_type_alias[float]) -> None: pass
    _hash : int
        Hash identifying this object, precomputed for efficiency.
    '''

    # ..................{ CLASS VARIABLES                    }..................
    # Slot all instance variables defined on this object to minimize the time
    # complexity of both reading and writing variables across frequently
    # called @beartype decorations. Slotting has been shown to reduce read and
    # write costs by approximately ~10%, which is non-trivial.
    __slots__ = (
        'hint',
        'hint_parents_signs',
        'hint_recursable_to_depth',
        'is_check_expr_cacheable',
        'typearg_to_hint_sub',
        '_hash',
    )


    # Squelch false negatives from mypy. This is absurd. This is mypy. See:
    #     https://github.com/python/mypy/issues/5941
    if TYPE_CHECKING:
        hint: Hint
        hint_parents_signs: FrozenSetHintSigns
        hint_recursable_to_depth: FrozenDictHashableToInt
        is_check_expr_cacheable: bool
        typearg_to_hint_sub: TypeArgUnpackedToHintImmutable
        _hash: int


    _INIT_ARG_NAMES = frozenset((
        var_name
        for var_name in __slots__
        # Ignore private slotted instance variables defined above.
        if not var_name.startswith('_')
    ))
    '''
    Frozen set of the names of all parameters accepted by the :meth:`.init`
    method, defined as the frozen set comprehension of all public slotted
    instance variables of this class.

    This frozen set enables efficient membership testing.
    '''

    # ..................{ INITIALIZERS                       }..................
    def __init__(
        self,

        # Mandatory parameters.
        hint: Hint,

        # Optional keyword-only parameters.
        *,
        hint_parents_signs: FrozenSetHintSigns = FROZENSET_EMPTY,
        hint_recursable_to_depth: FrozenDictHashableToInt = FROZENDICT_EMPTY,
        is_check_expr_cacheable: bool = True,
        is_unmemoized: bool = False,
        typearg_to_hint_sub: TypeArgUnpackedToHintImmutable = (
            FROZENDICT_EMPTY),
    ) -> None:
        '''
        Initialize this sanified type hint metadata with the passed parameters.

        Parameters
        ----------
        is_unmemoized : bool, default: False
            Mostly ignorable placeholder keyword-only parameter whose only
            reason for existence is to enable callers to explicitly unmemoize
            instantiations of this type. This works despite doing nothing. Why?
            The :class:`._HintSaneMetaclass` metaclass avoids unmemoizing
            instantiations of this type when one or more keyword parameters are
            passed! Technically, this is a keyword parameter. It is so dumb.

        See the class docstring for details on all remaining keyword parameters.
        '''
        assert isinstance(hint_parents_signs, frozenset), (
            f'{repr(hint_parents_signs)} not frozen set.')
        assert isinstance(hint_recursable_to_depth, FrozenDict), (
            f'{repr(hint_recursable_to_depth)} not frozen dictionary.')
        assert isinstance(is_check_expr_cacheable, bool), (
            f'{repr(is_check_expr_cacheable)} not boolean.')
        assert isinstance(is_unmemoized, bool), (
            f'{repr(is_unmemoized)} not boolean.')
        assert isinstance(typearg_to_hint_sub, FrozenDict), (
            f'{repr(typearg_to_hint_sub)} not frozen dictionary.')

        # Classify all passed parameters as instance variables.
        self.hint = hint
        self.hint_parents_signs = hint_parents_signs
        self.hint_recursable_to_depth = hint_recursable_to_depth
        self.is_check_expr_cacheable = is_check_expr_cacheable
        self.typearg_to_hint_sub = typearg_to_hint_sub

        # Hash identifying this object, precomputed for efficiency.
        self._hash = hash((
            hint,
            hint_parents_signs,
            hint_recursable_to_depth,
            is_check_expr_cacheable,
            typearg_to_hint_sub,
        ))

    # ..................{ DUNDERS                            }..................
    def __hash__(self) -> int:
        '''
        Hash identifying this sanified type hint metadata.

        Returns
        -------
        int
            This hash.
        '''

        return self._hash


    def __eq__(self, other: object) -> bool:
        '''
        :data:`True` only if this sanified type hint metadata is equal to the
        passed arbitrary object.

        Parameters
        ----------
        other : object
            Arbitrary object to be compared for equality against this metadata.

        Returns
        -------
        Union[bool, type(NotImplemented)]
            Either:

            * If this other object is also sanified type hint metadata, either:

              * If these metadatum share equal instance variables, :data:`True`.
              * Else, :data:`False`.

            * Else, :data:`NotImplemented`.
        '''

        # Return either...
        return (
            # If this other object is also sanified hint metadata, true only
            # if these metadatum share the same instance variables;
            (
                # Optional micro-optimization. If these two dataclasses:
                # * Share the same hash, they *COULD* be equal. In this case,
                #   further comparison testing is warranted.
                # * Have differing hashes, they *CANNOT* be equal. In this case,
                #   *NO* further comparison testing is warranted.
                self._hash == other._hash and

                # Mandatory instance variable comparisons.
                self.hint == other.hint and
                self.hint_parents_signs == other.hint_parents_signs and
                self.hint_recursable_to_depth == (
                    other.hint_recursable_to_depth) and
                self.is_check_expr_cacheable is (
                    other.is_check_expr_cacheable) and
                self.typearg_to_hint_sub == other.typearg_to_hint_sub
            )
            if isinstance(other, HintSane) else
            # Else, this other object is *NOT* also sanified hint metadata. In
            # this case, the standard singleton informing Python that this
            # equality comparator fails to support this comparison.
            NotImplemented  # type: ignore[return-value]
        )


    def __repr__(self) -> str:
        '''
        Machine-readable representation of this metadata.
        '''

        # Note that this implementation is *NOT* worth optimizing or memoizing.
        # This dunder method is typically *ONLY* called during debugging.

        # If this metadata is an ignorable singleton, return the unqualified
        # basename of this singleton for disambiguity and debuggability.
        if self is HINT_SANE_IGNORABLE:
            return 'HINT_SANE_IGNORABLE'
        elif self is HINT_SANE_RECURSIVE:
            return 'HINT_SANE_RECURSIVE'
        # Else, this metadata is *NOT* an ignorable singleton.

        # Represent this metadata with just the minimal subset of metadata
        # needed to reasonably describe this metadata.
        return (
            f'{self.__class__.__name__}('
            f'hint={repr(self.hint)}, '
            f'hint_parents_signs={repr(self.hint_parents_signs)}, '
            f'hint_recursable_to_depth={repr(self.hint_recursable_to_depth)}, '
            f'is_check_expr_cacheable={repr(self.is_check_expr_cacheable)}, '
            f'typearg_to_hint_sub={repr(self.typearg_to_hint_sub)}'
            f')'
        )

    # ..................{ PERMUTERS                          }..................
    def permute_sane(self, **kwargs) -> 'HintSane':
        '''
        Shallow copy of this metadata such that each passed keyword parameter
        overwrites the instance variable of the same name in this copy.

        This method also imposes a **parental wall** (i.e., semantic boundary
        preventing inheritance of some of this metadata by child type hints
        transitively subscripting this current hint). Specifically, the metadata
        returned by this method:

        * If this current hint physically imposes a parental wall, resets the
          :attr:`.hint_parents_signs` frozen set back to the empty frozen set.
        * Else, efficiently inherits (i.e., reuses) that frozen set.

        Parameters
        ----------
        Keyword parameters of the same name and type as instance variables of
        this object (e.g., ``hint: Hint``, ``typearg_to_hint_sub:
        TypeArgUnpackedToHint``).

        Returns
        -------
        HintSane
            Shallow copy of this metadata such that each keyword parameter
            overwrites the instance variable of the same name in this copy.

        Raises
        ------
        _BeartypeDecorHintSanifyException
            If the name of any passed keyword parameter is *not* that of an
            existing instance variable of this object.
        '''

        # Set us up the permutation! Make your time!
        return permute_object(
            obj=self,
            init_arg_name_to_value=kwargs,
            init_arg_names=self._INIT_ARG_NAMES,
            exception_cls=_BeartypeDecorHintSanifyException,
        )

# ....................{ HINTS                              }....................
HintOrSane = Union[Hint, HintSane]
'''
:pep:`484`-compliant type hint matching either a type hint *or* **sanified type
hint metadata** (i.e., :class:`.HintSane` object).
'''


HintSaneOrSentinel = Union[HintSane, Iota]
'''
:pep:`484`-compliant type hint matching either **sanified type hint metadata**
(i.e., :class:`.HintSane` object) *or* the sentinel placeholder.
'''

# ....................{ HINTS ~ container                  }....................
DictHintSaneToAny = dict[HintSane, Any]
'''
PEP-compliant type hint matching a dictionary mapping from keys that are
**sanified type hint metadata** (i.e., :class:`.HintSane` objects) to arbitrary
objects.
'''


IterableHintSane = Iterable[HintSane]
'''
PEP-compliant type hint matching an iterable of zero or more **sanified type
hint metadata** (i.e., :class:`.HintSane` objects).
'''


ListHintOrSane = list[HintOrSane]
'''
PEP-compliant type hint matching a list of zero or more items, each of which is
either a type hint *or* **sanified type hint metadata** (i.e.,
:class:`.HintSane` object).
'''


ListHintSane = list[HintSane]
'''
PEP-compliant type hint matching a list of zero or more **sanified type hint
metadata** (i.e., :class:`.HintSane` objects).
'''


SetHintSane = set[HintSane]
'''
PEP-compliant type hint matching a set of zero or more **sanified type hint
metadata** (i.e., :class:`.HintSane` objects).
'''


TupleHintSane = tuple[HintSane, ...]
'''
PEP-compliant type hint matching a tuple of zero or more **sanified type hint
metadata** (i.e., :class:`.HintSane` objects).
'''

# ....................{ PRIVATE ~ globals                  }....................
_HINT_TO_HINTSANE: dict[Hint, HintSane] = {}
'''
**Sanified type hint metadata cache** (i.e., dictionary mapping from each
PEP-compliant type hint previously encapsulated by a :class:`.HintSane` object
to that object).

The private :class:`._HintSaneMetaclass` metaclass internally leverages this
cache to effectively memoize the proper subset of :class:`.HintSane` objects
that are safely memoizable.

Caveats
-------
**This cache is currently non-thread-safe.** Why? Efficiency. Guaranteeing
thread-safety would require securing the critical slice with thread-locking
primitives, harming efficiency and thus the whole point of caching. Thankfully,
cached values are *never* directly exposed to end users. Thread-locking this
cache would only uselessly inhibit efficiency for no tangible benefit.
'''


_HINT_TO_HINTSANE_get = _HINT_TO_HINTSANE.get
'''
:meth:`dict.get` method bound to this dictionary.
'''

# ....................{ SINGLETONS                         }....................
# Note that the "HintSane" singletons instantiated below are intentionally
# defined *ONLY* after defining all private globals required to do so above.
# Due to metaclass-implemented memoization, order is significant here.

HINT_IGNORABLE = Any
'''
**Ignorable sanified type hint** (i.e., arbitrary singleton type hint
encapsulated by the metadata to which *all* deeply or shallowly ignorable type
hints are reduced by :mod:`beartype._check.convert.convmain` sanifiers).
'''


HINT_SANE_IGNORABLE = HintSane(hint=HINT_IGNORABLE, is_unmemoized=True)
'''
**Ignorable sanified type hint metadata** (i.e., singleton :class:`.HintSane`
instance to which *all* deeply or shallowly ignorable type hints are reduced by
:mod:`beartype._check.convert.convmain` sanifiers).

This singleton enables callers to trivially differentiate ignorable from
unignorable hints. After sanification, if a hint is sanified to:

* Literally this singleton, then that hint is ignorable.
* Any other object, then that hint is unignorable.
'''


HINT_SANE_RECURSIVE = HintSane(hint=HINT_IGNORABLE, is_unmemoized=True)
'''
**Recursive sanified type hint metadata** (i.e., singleton :class:`.HintSane`
instance to which **deeply recursive type hints** (i.e., recursive type hints
whose reducers recursively expand to at least two levels of recursion) are
reduced by :mod:`beartype._check.convert.convmain` sanifiers).

This singleton enables callers to trivially differentiate deeply recursive from
ignorable hints. While deeply recursive hints are ignorable in *most* contexts,
deeply recursive hints are unignorable in *some* contexts (e.g., child hints
subscripting parent unions). Differentiating between these two cases thus
requires a distinct singleton from the comparable and significantly more common
:data:`.HINT_SANE_IGNORABLE` singleton.

After sanification, if a hint is sanified to:

* Literally this singleton, then that hint is deeply recursive.
* Any other object, then that hint is *not* deeply recursive.
'''
