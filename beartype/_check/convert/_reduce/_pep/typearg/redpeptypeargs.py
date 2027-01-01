#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Project-wide :pep:`484`-, :pep:`612`-, or :pep:`646`-compliant **parametrized
type hint reducers** (i.e., low-level callables converting arbitrary hints
parametrized by zero or more :pep:`484`-compliant type variables,
:pep:`612`-compliant parameter specifications, and/or :pep:`646`-compliant type
variable tuples to lower-level type hints more readily consumable by
:mod:`beartype`).

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ TODO                               }....................
#FIXME: [PEP 612] *WOOPS.* Generics can be subscripted by PEP 612-compliant
#parameter specifications: e.g.,
#    # This example literally appears in PEP 696.
#    Ts = TypeVarTuple("Ts")
#    P = ParamSpec("P", default=[float, bool])
#    class Foo(Generic[Ts, P]): ...  # Valid
#
#Brutal. Welp. Let's implement that if somebody actually complains about that,
#please. Doing so will require generalizing everything below. Pretty annoying,
#but... what can you do? *sigh*

# ....................{ IMPORTS                            }....................
from beartype.roar import BeartypeDecorHintPep484612646Exception
from beartype._check.cls.call.calldataabc import BeartypeCallDataABC
from beartype._check.cls.hint.sane.hintsane import (
    # FrozenDictHintToInt,
    HintOrSane,
    HintSane,
    make_hint_sane,
)
from beartype._check.pep.typearg.checkpeptypearg import (
    die_if_hint_typearg_unpacked_bound_unbearable)
from beartype._data.hint.sign.datahintsigns import (
    HintSignPep646TypeVarTupleUnpacked)
from beartype._data.kind.datakindiota import SENTINEL
from beartype._data.kind.datakindmap import FROZENDICT_EMPTY
from beartype._data.typing.datatyping import (
    TypeArgUnpacked,
    Pep649749Hintable,
    TupleTypeArgsUnpacked,
)
from beartype._data.typing.datatypingport import (
    Hint,
    TypeArgUnpackedToHintImmutable,
    TypeArgUnpackedToHintMutable,
    TupleHints,
)
from beartype._util.hint.pep.proposal.pep646.pep646692unpack import (
    make_hint_pep646_tuple_unpacked_prefix)
from beartype._util.hint.pep.proposal.typearg.peptypeargtest import (
    is_hint_typearg_unpacked)
from beartype._util.hint.pep.utilpepget import (
    get_hint_pep_childs,
    get_hint_pep_origin,
    get_hint_pep_typeargs_unpacked,
)
from beartype._util.hint.pep.utilpepsign import get_hint_pep_sign_or_none
from beartype._util.kind.maplike.utilmapfrozen import FrozenDict
from collections.abc import MutableMapping
from typing import Optional

# ....................{ REDUCERS                           }....................
#FIXME: Document how PEP 646-compliant unpacked type variable tuples intersect
#with the "Caveats" in the docstring below, please. *megasigh*
def reduce_hint_subbed(
    # Mandatory parameters.
    call_curr: BeartypeCallDataABC,
    hint: Hint,

    # Optional parameters.
    hint_parent_sane: Optional[HintSane] = None,
    exception_prefix: str = '',
) -> HintOrSane:
    '''
    Reduce the passed **subscripted hint** (i.e., derivative hint produced by
    subscripting an unsubscripted hint originally parametrized by one or more
    PEP-compliant **unpacked type parameters** (i.e., :pep:`484`-compliant type
    variables, :pep:`612`-compliant unpacked parameter specifications, or
    :pep:`646`-compliant unpacked type variable tuples) by one or more child
    hints) to either:

    * If the passed hint is parametrized by *no* type parameters, this hint as
      is unmodified.
    * Else, **sanified type hint metadata** (i.e., :class:`.HintSane` object)
      describing the reduction of this subscripted hint to the underlying
      unsubscripted hint and corresponding **type parameter lookup table**
      (i.e., immutable dictionary mapping from those same type parameters to
      those same child hints).

    This reducer is intentionally *not* memoized (e.g., by the
    ``callable_cached`` decorator), as reducers cannot be memoized.

    Caveats
    -------
    **This reducer does not validate these type parameters to actually be type
    parameters.** Instead, this function defers that validation to the caller.
    Why? Efficiency, mostly. Avoiding the need to explicitly validate these type
    parameters reduces the underlying mapping operation to a fast one-liner.

    Specifically, let:

    * ``typeargs`` be the tuple of the zero or more type parameters
      parametrizing the unsubscripted hint underlying the passed subscripted
      hint.
    * ``hint_sub_childs`` be the tuple of the zero or more child hints subscripting
      the passed subscripted hint.

    Then this reducer validates the sizes of these tuple to be constrained as:

    .. code-block:: python

       len(typeargs) >= len(hint_sub_childs) > 0

    Equally, the passed hint *must* be subscripted by at least one child hint.
    For each such child hint, the unsubscripted hint originating this
    subscripted hint *must* be parametrized by a corresponding type parameter.
    The converse is *not* the case, as:

    * For the first type parameter, there also *must* exist a corresponding
      child hint to map to that type parameter.
    * For *all* type parameters following the first, there need *not* exist a
      corresponding child hint to map to that type parameter. Type parameters
      with *no* corresponding child hints are simply silently ignored (i.e.,
      preserved as type parameters rather than mapped to other hints).

    Equivalently:

    * Both of these tuples *must* be **non-empty** (i.e., contain one or more
      items).
    * This tuple of type parameters *must* contain at least as many items as
      this tuple of child hints. Therefore:

      * This tuple of type parameters *may* contain exactly as many items as
        this tuple of child hints.
      * This tuple of type parameters *may* contain strictly more items than
        this tuple of child hints.
      * This tuple of type parameters must *not* contain fewer items than this
        tuple of child hints.

    Parameters
    ----------
    call_curr : BeartypeCallDataABC
        **Beartype call metadata** (i.e., dataclass aggregating *all* common
        metadata encapsulating the user-defined callable, type, or statement
        currently being type-checked by the end user).
    hint : Hint
        Subscripted hint to be inspected.
    hint_parent_sane : Optional[HintSane], default: None
        Either:

        * If the passed hint is a **root** (i.e., top-most parent hint of a tree
          of child hints), :data:`None`.
        * Else, the passed hint is a **child** of some parent hint. In this
          case, the **sanified parent type hint metadata** (i.e., immutable and
          thus hashable object encapsulating *all* metadata previously returned
          by :mod:`beartype._check.convert.convmain` sanifiers after
          sanitizing the possibly PEP-noncompliant parent hint of this child
          hint into a fully PEP-compliant parent hint).

        Defaults to :data:`None`.
    exception_prefix : str, default: ''
        Human-readable substring prefixing raised exception messages. Defaults
        to the empty string.

    Returns
    -------
    HintOrSane
        Either:

        * If the unsubscripted hint (e.g., :class:`typing.Generic`) originating
          this subscripted hint (e.g., ``typing.Generic[S, T]``) is parametrized
          by *no* type parameters, that unsubscripted hint as is.
        * Else, that unsubscripted hint is parametrized by one or more type
          parameters. In this case, the **sanified type hint metadata** (i.e.,
          :class:`.HintSane` object) describing this reduction.

    Raises
    ------
    BeartypeDecorHintPep484612646Exception
        If the passed hint is unsubscripted.
    BeartypeDecorHintPep484TypeVarViolation
        If one of the child hints subscripting this subscripted hint violates
        the bounds or constraints of one of the type parameters originally
        parametrizing the unsubscripted hint underlying this subscripted hint.
    '''
    # print(f'Reducing subscripted hint {repr(hint)} with parent hint {repr(hint_parent_sane)}...')

    # ....................{ LOCALS                         }....................
    # Unsubscripted type alias originating this subscripted hint.
    hint_unsubbed = get_hint_pep_origin(
        hint=hint,
        exception_cls=BeartypeDecorHintPep484612646Exception,
        exception_prefix=exception_prefix,
    )

    #FIXME: [SPEED] Inefficient. This getter internally creates and then
    #discards a full-blown list object just to create this unpacked tuple.
    #Instead, we should:
    #* Call get_hint_pep_typeargs_packed() instead here.
    #* In the _make_hint_typearg_to_hint() factory:
    #  * Detect packed rather than unpacked type variable tuples everywhere.
    #  * Manually pack the detected type variable tuple when mapping this type
    #    variable tuple to another hint: e.g.,
    #        hint_pep646_typevartuple_unpacked = (
    #            make_hint_pep646_typevartuple_unpacked_subbed(
    #                 hint_pep646_typevartuple))
    #        typearg_to_hint_sub[hint_pep646_typevartuple_unpacked] = (
    #            hint_sub_childs_excess_tuple_unpacked)

    # Tuple of all unpacked type parameters parametrizing this unsubscripted
    # hint. Note that:
    # * PEP 484-compliant subscripted parametrized generics incorrectly report
    #   being unparametrized, due to outstanding issues in the "typing" module.
    #   Since these issues *ONLY* apply to subscripted rather than unsubscripted
    #   parametrized generics, we strongly prefer the latter for the purposes of
    #   introspecting type parameters:
    #       >>> from beartype.typing import Generic, TypeVar
    #       >>> T = TypeVar('T')
    #       >>> class Ugh(Generic[T]): pass
    #       >>> get_hint_pep_typeargs_packed(Ugh)
    #       (~T,)  # <-- this is good
    #       >>> get_hint_pep_typeargs_packed(Ugh[int])
    #       ()  # <----- THIS IS BAD. wtf, "typing"?
    # * PEP 695-compliant "type" alias syntax superficially appears to
    #   erroneously permit type aliases to be parametrized by non-type
    #   parameters. In truth, "type" syntax simply permits type aliases to be
    #   parametrized by type parameters that ambiguously share the same names as
    #   builtin types -- which then silently shadow those types for the duration
    #   of those aliases. This is terribad. This is Python:
    #     >>> type muh_alias[int] = float | complex  # <-- *gulp*
    #     >>> muh_alias.__parameters__
    #     (int,)  # <-- doesn't look good so far
    #     >>> muh_alias.__parameters__[0] is int  # <-- will the real "int" stand up?
    #     False  # <-- something good finally happened
    typeargs = get_hint_pep_typeargs_unpacked(hint_unsubbed)
    # print(f'typeargs: {typeargs}')

    # Tuple of all child hints subscripting this subscripted hint.
    hint_sub_childs = get_hint_pep_childs(hint)
    # print(f'hint_sub_childs: {hint_sub_childs}')

    # ....................{ NOOP                           }....................
    # If either...
    if (
        # This unsubscripted hint is parametrized by no type parameters *OR*...
        #
        # In this case, *NO* type parameter lookup table can be produced by this
        # reduction. Note this is an uncommon edge case. Examples include:
        # * Parametrizations of the PEP 484-compliant "typing.Generic"
        #   superclass (e.g., "typing.Generic[S, T]"). In this case, the
        #   original unsubscripted "typing.Generic" superclass remains
        #   unparametrized despite that superclass later being parametrized.
        not typeargs or
        # This unsubscripted hint is parametrized by the exact same type
        # parameters as this subscripted hint is subscripted by, in which case
        # the resulting type parameter lookup table would uselessly be the
        # identity mapping from each of these type parameters to itself. While
        # an identity type parameter lookup table could trivially be produced,
        # doing so would convey *NO* meaningful semantics and thus be pointless.
        hint_sub_childs == typeargs
    # Then reduce this subscripted hint to simply this unsubscripted hint, as
    # type parameter lookup tables are then irrelevant.
    ):
        return hint_unsubbed
    # Else, this unsubscripted hint is parametrized by one or more type
    # parameters. In this case, produce a type parameter lookup table mapping
    # these type parameters to child hints subscripting this subscripted hint.

    # ....................{ REDUCE                         }....................
    # Decide the type parameter lookup table for this hint. Specifically, reduce
    # this subscripted hint to:
    # * The semantically useful unsubscripted hint originating this semantically
    #   useless subscripted hint.
    # * The type parameter lookup table mapping all type parameters
    #   parametrizing this unsubscripted hint to all non-type parameter hints
    #   subscripting this subscripted hint.

    # Parent hint's type parameter lookup table, defined as either...
    typearg_to_hint_sub_parent = (
        # If this hint has a parent hint and is thus *NOT* a root hint, the type
        # parameter lookup table previously associated with that parent.
        hint_parent_sane is not None and
        hint_parent_sane.typearg_to_hint_sub
        # Else, the empty frozen dictionary.
    ) or FROZENDICT_EMPTY

    # Type parameter lookup table mapping each of these type parameters to each
    # of these child hints.
    typearg_to_hint_sub = _make_hint_typearg_to_hint(
        # Initialize this hint's type parameter lookup table to a shallow copy
        # of this parent hint's type parameter lookup table.
        typearg_to_hint_sub_merged=dict(typearg_to_hint_sub_parent),
        hintable=call_curr.decoratee,
        hint=hint,
        typeargs=typeargs,
        hint_sub_childs=hint_sub_childs,
        exception_prefix=exception_prefix,
    )
    # print(f'Reduced subscripted {hint} to type parameter lookup table {typearg_to_hint_sub}!')

    # Metadata encapsulating this hint and type parameter lookup table such
    # that any other metadata associated with this parent hint (e.g.,
    # recursable hint IDs) is "cascaded" down onto this child hint as well.
    hint_sane = make_hint_sane(
        hint=hint_unsubbed,
        hint_parent_sane=hint_parent_sane,
        typearg_to_hint_sub=typearg_to_hint_sub,
    )

    # ....................{ RETURN                         }....................
    # print(f'Reduced subscripted hint {repr(hint)} to unsubscripted hint metadata {repr(hint_sane)}!')

    # Return this metadata.
    return hint_sane

# ....................{ PRIVATE ~ factories                }....................
#FIXME: Unit test that this reducer reduces PEP 646-compliant unpacked type
#variable tuples, please. *sigh*
def _make_hint_typearg_to_hint(
    typearg_to_hint_sub_merged: TypeArgUnpackedToHintMutable,
    hintable: Optional[Pep649749Hintable],
    hint: Hint,
    typeargs: TupleTypeArgsUnpacked,
    hint_sub_childs: TupleHints,
    exception_prefix: str,
) -> TypeArgUnpackedToHintImmutable:
    '''
    Immutable type parameter lookup table mapping from the passed :pep:`484`- or
    :pep:`646`-compliant **unpacked type parameters** (i.e.,
    :pep:`484`-compliant type variables,:pep:`612`-compliant unpacked parameter
    specifications, or :pep:`646`-compliant unpacked type variable tuples) to
    the associated passed type hints as key-value pairs of this table.

    This factory is intentionally *not* memoized (e.g., by the
    ``callable_cached`` decorator). Why? Because the ``hintable`` parameter is
    typically a module, type, or callable contextually depending on lexical
    scope and thus effectively prohibiting memoization. Nonetheless, note that
    this factory is expensive in both time and space. Notably, this factory
    creates and returns a dictionary mapping each type parameter in the passed
    tuple of type parameters to the associated type hint in the passed tuple of
    type hints with the same 0-based tuple index as that type parameter.

    Parameters
    ----------
    typearg_to_hint_sub_merged : TypeArgUnpackedToHintMutable
        **Merged type parameter lookup table** (i.e., dictionary mapping from
        all unpacked type parameters originally parametrizing the unsubscripted
        forms of both this hint *and* all transitive parent hints of this hint
        if any to the corresponding child hints subscripting these hints).
    typearg_to_hint_sub_merged : TypeArgUnpackedToHintMutable
        **Merged type parameter lookup table** (i.e., dictionary mapping from
        all unpacked type parameters originally parametrizing the unsubscripted
        forms of both this hint *and* all transitive parent hints of this hint
        if any to the corresponding child hints subscripting these hints).
    hintable : Optional[Pep649749Hintable]
        **Hintable** (i.e., pure-Python module, type, or callable annotated by
        this hint) to be passed as the optional ``owner`` parameter to the
        low-level :func:`annotationlib.call_evaluate_function` function
        underlying this high-level getter if any *or* :data:`None` otherwise
        (e.g., if this hint was passed directly to either the
        :func:`beartype.door.is_bearable` or
        :func:`beartype.door.die_if_unbearable` functions and thus originates
        from no hintable). A non-:data:`None` hintable is required to resolve
        unquoted forward references transitively subscripting this hint.
    hint : Hint
        Parent hint presumably both subscripted by these child hints. This
        parent hint is currently only used to generate human-readable exception
        messages in the event of fatal errors.
    typeargs : TupleTypeArgsUnpacked
        Tuple of one or more child type parameters originally parametrizing the
        origin underlying this parent hint.
    hint_sub_childs : TupleHints
        Tuple of zero or more child type hints subscripting this parent hint,
        which those type parameters map to.
    exception_prefix : str
        Human-readable substring prefixing raised exception messages.

    Returns
    -------
    TypeArgUnpackedToHint
        Type parameter lookup table mapping these type parameters to these child
        hints.

    Raises
    ------
    BeartypeDecorHintTypeArgException
        If either:

        * This tuple of type parameters is empty.
        * This tuple of type hints is empty.
        * This tuple of type hints contains more items than this tuple of type
          parameters.
    BeartypeDecorHintPep484TypeVarViolation
        If one of these type hints violates the bounds or constraints of one of
        these type parameters.
    '''
    assert isinstance(typearg_to_hint_sub_merged, MutableMapping), (
        f'{repr(typearg_to_hint_sub_merged)} not mutable mapping.')
    assert isinstance(typeargs, tuple), (
        f'{repr(typeargs)} not tuple.')
    assert isinstance(hint_sub_childs, tuple), (
        f'{repr(hint_sub_childs)} not tuple.')
    # print(f'Merging subscripted {hint} parent table {typearg_to_hint_sub_parent}...')
    # print(f'typeargs: {typeargs}')
    # print(f'hint_sub_childs: {hint_sub_childs}')

    # ....................{ PREAMBLE                       }....................
    # Number of passed type parameters and child hints respectively.
    typeargs_len = len(typeargs)
    hint_sub_childs_len = len(hint_sub_childs)

    # If *NO* type parameters were passed, raise an exception.
    if not typeargs_len:
        raise BeartypeDecorHintPep484612646Exception(
            f'{exception_prefix}'
            f'type hint {repr(hint)} parametrized by no type parameters (i.e., '
            f'PEP 484 type variables, '
            f'PEP 612 unpacked parameter specifications, or '
            f'PEP 646 unpacked type variable tuples).'
        )
    # Else, one or more type parameters were passed.

    # ....................{ LOCALS                         }....................
    # 0-based index of the current type parameter *AND* corresponding child hint
    # of the passed tuples visited by the "while" loop below.
    hints_index_curr = 0

    # 0-based index of the last type parameter *AND* corresponding child hint of
    # the passed tuples to be visited by the "while" loop below, intentionally
    # defined as the maximum number of type parameters or child hints. Why?
    # Because two relevant edge cases then arise:
    # * If more type parameters than child hints were passed, this calculation
    #   induces the "while" loop below to silently ignore those trailing type
    #   parameters that lack corresponding trailing child hints -- exactly as
    #   required and documented by the above docstring. This case is valid! \o/
    # * If more child hints than type parameters were passed, two sub-edge cases
    #   now arise:
    #   * If one of these type parameters is a PEP 646-compliant unpacked type
    #     variable tuple, this parent edge case is valid. Although more child
    #     hints than type parameters were passed, a single unpacked type
    #     variable tuple consumes zero or more excess child hints (i.e., child
    #     hints *NOT* already consumed by one or more trailing PEP 484-compliant
    #     type variables).
    #   * If none of these type parameters is a PEP 646-compliant unpacked type
    #     variable tuple, this parent edge case is invalid. Validation below
    #     will subsequently detect this invalid case and raise an exception.
    hints_index_last = max(typeargs_len, hint_sub_childs_len) - 1

    # Either:
    # * If the passed tuple of type parameters contains one or more PEP
    #   646-compliant unpacked type variable tuples, the 0-based index of
    #   the first such type parameter.
    # * Else, "None".
    #
    # This local variable is used to detect and track such type parameters.
    hints_pep646_typevartuple_index: Optional[int] = None

    # ....................{ PHASE ~ pep : 484 : typevar    }....................
    # In this first phase, we map all *LEADING* PEP 484-compliant type variables
    # parametrizing the beginning of this parent subscripted hint until
    # discovering the first PEP 646-compliant type variable tuple (if any)
    # parametrizing the middle of this parent subscripted hint. Notably:
    # * Type variables only map to and thus "consume" a single child hint.
    #   Mapping leading type variables is trivial.
    # * Type variable tuples map to and thus "consume" zero or more child hints.
    #   Mapping both type variable tuples *AND* the trailing type variables that
    #   follow them is comparatively non-trivial. Special care is warranted.

    # While the 0-based index of the current leading type variable does *NOT*
    # exceed that of the last child hint to be visited by this loop, one or
    # more leading type variables remain unvisited. In this case...
    while hints_index_curr <= hints_index_last:
        # print(f'Visiting leading type parameter index {hints_index_curr} <= {hints_index_last}...')

        # If the 0-based index of this leading type variable exceeds that of the
        # last type variable, more child hints than type parameters were passed.
        # Why? Because, if fewer or the same number of child hints as type
        # parameters were passed, then this index would *NEVER* exceed that of
        # the last type variable. But this index exceeded that of the last type
        # variable! The converse must thus be true. Raise an exception.
        #
        # Note that it is conditionally valid for the caller to pass more child
        # hints than type parameters if one of the previously visited type
        # parameters is a PEP 646-compliant unpacked type variable tuple, which
        # would have then consumed all excess child hints. However, one of these
        # type parameters is *NOT* an unpacked type variable tuple. Why? Because
        # if one of these type parameters was such a tuple, then this "while"
        # loop would have already been prematurely terminated by the "break"
        # statement below. Clearly, though, this "while" loop is still
        # iterating! Ergo, the converse must yet again be true.
        if hints_index_curr >= typeargs_len:
            raise BeartypeDecorHintPep484612646Exception(
                f'{exception_prefix}'
                f'type hint {repr(hint)} '
                f'number of subscripted child hints {hint_sub_childs_len} exceeds '
                f'number of parametrized type parameters {typeargs_len} '
                f'(i.e., {hint_sub_childs_len} > {typeargs_len}).'
            )
        # Else, the 0-based index of this type variable does *NOT* exceed that
        # of the last child hint.

        # Current leading type parameter.
        typearg = typeargs[hints_index_curr]

        # Sign uniquely identifying this type parameter.
        typearg_sign = get_hint_pep_sign_or_none(typearg)  # pyright: ignore
        # print(f'Visiting leading type parameter {typearg} of {typearg_sign}...')

        # If this type parameter is a PEP 646-compliant unpacked type variable
        # tuple...
        if typearg_sign is HintSignPep646TypeVarTupleUnpacked:
            # 0-based index of this unpacked type variable tuple.
            hints_pep646_typevartuple_index = hints_index_curr

            # Immediately halt all further visitation of type parameters and
            # child hints by this iteration. Unpacked type variable tuples
            # greedily consume all remaining child hints and thus warrant
            # special handling below.
            break
        # Else, this type parameter is *NOT* an unpacked type variable tuple.
        #
        # If the 0-based index of this trailing child hint exceeds that of the
        # last child hint, more type parameters than child hints were passed by
        # similar logic as above. In this case...
        #
        # Note that this condition is intentionally tested here *AFTER* ensuring
        # that this parent hint is parametrized by *NO* unpacked type variable
        # tuple. Why? Because it is conditionally valid for the caller to pass
        # exactly *ONE* more type parameter than child hints if one of those
        # type parameters is an unpacked type variable tuple, which would have
        # then consumed *ZERO* child hints and thus effectively *NOT* have been
        # passed at all. Testing this condition *AFTER* detecting an unpacked
        # type variable tuple enables that type parameter to be correctly mapped
        # to the empty tuple below.
        elif hints_index_curr >= hint_sub_childs_len:
            # If *NO* child hints were passed, raise an exception.
            if not hint_sub_childs_len:
                raise BeartypeDecorHintPep484612646Exception(
                    f'{exception_prefix}'
                    f'type hint {repr(hint)} '
                    f'subscripted by no child type hints but '
                    f'parametrized by PEP 484 type variables '
                    f'{repr(typeargs)} necessarily matching '
                    f'at least one child hint.'
                )
            # Else, one or more child hints were passed.

            # Immediately halt all further visitation of type parameters and
            # child hints by this iteration. All remaining type variables will
            # be silently ignored and thus preserved as is *WITHOUT* being
            # mapped -- a valid edge case.
            break
        # Else, the 0-based index of this child hint does *NOT* exceed that
        # of the last child hint.

        # Current leading child hint.
        hint_sub_child = hint_sub_childs[hints_index_curr]
        # print(f'Mapping typearg {typearg} -> hint {hint}...')
        # print(f'is_hint_nonpep_type({hint})? {is_hint_nonpep_type(hint, False)}')

        # Raise an exception if either:
        # * This type parameter is a PEP 484-compliant type variable *AND*
        #   this child hint violates this type variable's bounded constraints.
        # * This type parameter is *NOT* a PEP 484-compliant type variable.
        die_if_hint_typearg_unpacked_bound_unbearable(
            hintable=hintable,
            hint=hint_sub_child,
            typearg=typearg,
            exception_prefix=exception_prefix,
        )
        # Else, this type parameter is a PEP 484-compliant type variable *AND*
        # this child hint satisfies this type variable's bounded constraints.

        # Map this source type variable to this target child hint, possibly
        # overwriting any prior such mapping of this type variable by either
        # this call or a prior call of this function.
        _merge_hint_typearg_to_hint_sub(
            typearg_to_hint_sub_merged=typearg_to_hint_sub_merged,
            typearg=typearg,
            hint_sub_child=hint_sub_child,
        )
        # print(f'Mapping {typearg} to {hint_sub_child}...')

        # Iterate the 0-based index of the current type parameter *AND*
        # corresponding child hint to be visited by the next loop iteration.
        hints_index_curr += 1

    # ....................{ PHASE ~ pep : 646              }....................
    # If exactly one PEP 646-compliant unpacked type variable tuple was visited
    # by the "while" loop above...
    if hints_pep646_typevartuple_index is not None:
        _make_hint_pep646_typearg_to_hint(
            typearg_to_hint_sub_merged=typearg_to_hint_sub_merged,
            hintable=hintable,
            hint=hint,
            typeargs=typeargs,
            hint_sub_childs=hint_sub_childs,
            hints_pep646_typevartuple_index=hints_pep646_typevartuple_index,
            # 0-based index of the first trailing child hint to be visited last
            # by this factory, initialized to that of the first child hint
            # following the last *LEADING* child hint consumed by the "while"
            # loop above. This and all following child hints have yet to be
            # consumed and thus remain available for consumption by trailing
            # type parameters.
            hints_pep646_child_index_first=hints_index_curr,
            exception_prefix=exception_prefix,
        )
    # Else, a PEP 646-compliant unpacked type variable tuple was *NOT* visited
    # by the "while" loop above. In this case, that loop has already
    # successfully visited all PEP 484-compliant type variables and thus all
    # type parameters parametrizing this parent subscripted hint. We are done!

    # ....................{ RETURN                         }....................
    # Return this table, coerced into an immutable frozen dictionary.
    return FrozenDict(typearg_to_hint_sub_merged)  # pyright: ignore


def _make_hint_pep646_typearg_to_hint(
    typearg_to_hint_sub_merged: TypeArgUnpackedToHintMutable,
    hintable: Optional[Pep649749Hintable],
    hint: Hint,
    typeargs: TupleTypeArgsUnpacked,
    hint_sub_childs: TupleHints,
    hints_pep646_typevartuple_index: int,
    hints_pep646_child_index_first: int,
    exception_prefix: str,
) -> None:
    '''
    Add all remaining :pep:`646`-compliant mappings from the passed :pep:`484`-
    or :pep:`646`-compliant **type parameters** (i.e., :pep:`484`-compliant type
    variables or :pep:`646`-compliant type variable tuples) to the associated
    passed type hints as key-value pairs of this table.

    The higher-level :pep:`646`-agnostic
    :func:`._make_hint_pep646_typearg_to_hint` factory defers to this
    lower-level :pep:`646`-specific factory *after* that higher-level factory
    adds all :pep:`484`-compliant type variables preceding the first
    :pep:`646`-specific type variable tuple to this table. Ergo, this
    lower-level factory is responsible for adding both that type variable tuple
    *and* all following type parameters to this table.

    Parameters
    ----------
    hints_pep646_typevartuple_index : int
        0-based index of the first :pep:`646`-compliant unpacked type variable
        tuple in the passed tuple of type parameters.
    hints_pep646_child_index_first : int
        0-based index of the first trailing child hint to be visited last by
        this factory, initialized to that of the first child hint following
        the last *leading* child hint consumed by the parent
        :func:`._make_hint_typearg_to_hint` factory. This and all following
        child hints have yet to be consumed and thus remain available for
        consumption by trailing type parameters.

    See also the parent :func:`._make_hint_typearg_to_hint` factory docstring
    for details on all remaining parameters.
    '''

    # ....................{ PHASE ~ pep : 484 : typevar    }....................
    # In this next phase, we map all *TRAILING* PEP 484-compliant type variables
    # parametrizing the ending of this parent subscripted hint. These variables
    # follow the first (and ideally only) PEP 646-compliant type variable tuple
    # parametrizing the middle of this parent subscripted hint.
    #
    # The "while" loop above iterates forward over type variables starting at
    # the first type variable, as is customary for most iteration. In contrast,
    # the "while" loop below iterates backward over type variables starting at
    # the last type variable. Why? Because type variable tuples greedily consume
    # all remaining child hints that have yet to be consumed by a trailing type
    # variable. To decide which child hints remain to be consumed by a type
    # variable tuple requires that we first consume as many trailing child hints
    # as possible by as many trailing type variables exist. Whatever child hints
    # remain are then apportioned to the type variable tuple.
    # print(f'hints_pep646_typevartuple_index: {hints_pep646_typevartuple_index}')

    # This unpacked type variable tuple.
    hint_pep646_typevartuple = typeargs[hints_pep646_typevartuple_index]

    # 0-based index of the current trailing type parameter visited by the
    # "while" loop below, initialized to that of the last type parameter.
    hints_pep646_typearg_index_curr = len(typeargs) - 1
    # print(f'hints_pep646_typearg_index_curr: {hints_pep646_typearg_index_curr}')

    # 0-based index of the current trailing child hint visited by the "while"
    # loop below, initialized to that of the last child hint.
    hints_pep646_child_index_curr = len(hint_sub_childs) - 1
    # print(f'hints_pep646_child_index_curr: {hints_pep646_child_index_curr}')

    # 0-based index of the first trailing type parameter to be visited last by
    # the "while" loop below, initialized to that of the first type parameter
    # following this unpacked type variable tuple. This and all following type
    # parameters have yet to consume any child hints and thus *MUST* thus
    # consume those child hints before this unpacked type variable tuple if
    # given a fallback chance to greedily do so below. Every type parameter
    # necessarily consumes exactly one child hint and thus assumes precedence
    # over any unpacked type variable tuple, which permissively consumes zero or
    # more child hints.
    hints_pep646_typearg_index_first = hints_pep646_typevartuple_index + 1
    # print(f'hints_pep646_typearg_index_first: {hints_pep646_typearg_index_first}')

    # print(f'hints_pep646_child_index_first: {hints_pep646_child_index_first}')

    # While the 0-based index of the current trailing type parameter still
    # follows that of the unpacked type variable tuple to *NOT* be visited by
    # this loop, one or more trailing type parameters remain unconsumed. In this
    # case...
    while hints_pep646_typearg_index_curr >= hints_pep646_typearg_index_first:
        # print(f'Visiting trailing type parameter index {hints_pep646_typearg_index_curr}...')
        # print(f'>= {hints_pep646_typearg_index_first}...')

        # Current trailing type parameter.
        typearg = typeargs[hints_pep646_typearg_index_curr]

        # Sign uniquely identifying this type parameter.
        typearg_sign = get_hint_pep_sign_or_none(typearg)  # pyright: ignore
        # print(f'Visiting trailing type parameter {typearg} of {typearg_sign}...')

        # If this type parameter is a second PEP 646-compliant unpacked type
        # variable tuple, raise an exception. PEP 646 mandates that generics be
        # parametrized by at most one unpacked type variable tuple.
        if typearg_sign is HintSignPep646TypeVarTupleUnpacked:
            raise BeartypeDecorHintPep484612646Exception(
                f'{exception_prefix}'
                f'type hint {repr(hint)} '
                f'parametrized by PEP 646-noncompliant type parameters '
                f'{repr(typeargs)} containing two or more PEP 646 '
                f'unpacked type variable tuples, including:\n'
                f'* {repr(hint_pep646_typevartuple)} at index '
                f'{hints_pep646_typevartuple_index}.\n'
                f'* {repr(typearg)} at index '
                f'{hints_pep646_typearg_index_curr}.\n'
            )
        # Else, this type parameter is *NOT* a second PEP 646-compliant unpacked
        # type variable tuple.
        #
        # If the 0-based index of this trailing child hint precedes that of the
        # first trailing child hint, more type parameters than child hints were
        # passed by similar logic as above. In this case, immediately halt all
        # further visitation of type parameters and child hints by this
        # iteration. All remaining type variables will be silently ignored and
        # thus preserved as is *WITHOUT* being mapped -- a valid edge case.
        #
        # Note that, unlike above, it is valid for *NO* child hints to be
        # passed. Why? Because this hint is parametrized by an unpacked type
        # variable tuple, which will then consume *ZERO* child hints below.
        elif hints_pep646_child_index_curr < hints_pep646_child_index_first:
            # print('Ignoring all trailing excess type parameters...')
            break
        # Else, the 0-based index of this trailing child hint exceeds or is
        # equal to that of the first trailing child hint.

        # Current trailing child hint.
        hint_sub_child = hint_sub_childs[hints_pep646_child_index_curr]

        # Raise an exception if either:
        # * This type parameter is a PEP 484-compliant type variable *AND* this
        #   child hint violates this type variable's bounds.
        # * This type parameter is *NOT* a PEP 484-compliant type variable.
        die_if_hint_typearg_unpacked_bound_unbearable(
            hintable=hintable,
            hint=hint_sub_child,
            typearg=typearg,
            exception_prefix=exception_prefix,
        )
        # Else, this type parameter is a PEP 484-compliant type variable *AND*
        # this child hint satisfies this type variable's bounds.

        # Map this source type variable to this target child hint, possibly
        # overwriting any prior such mapping of this type variable by either
        # this call or a prior call of this function.
        _merge_hint_typearg_to_hint_sub(
            typearg_to_hint_sub_merged=typearg_to_hint_sub_merged,
            typearg=typearg,
            hint_sub_child=hint_sub_child,
        )
        # print(f'Mapping {typearg} to {hint_sub_child}...')

        # Iterate the 0-based indices of the current type parameter *AND*
        # corresponding child hint to be visited by the next loop iteration.
        hints_pep646_typearg_index_curr -= 1
        hints_pep646_child_index_curr -= 1

    # ....................{ PHASE ~ pep : 646 : tuple      }....................
    # In this next phase, we map the sole PEP 646-compliant unpacked type
    # variable tuple parametrizing the middle of this parent subscripted hint.
    # This unpacked type variable tuple:
    # * Follows the leading PEP 484-compliant type variables mapped by the first
    #   phase above.
    # * Precedes the trailing PEP 484-compliant type variables mapped by the
    #   second phase above.
    #
    # If...
    if (
        # The 0-based index of the current type parameter to be consumed is that
        # of the middle unpacked type variable tuple *AND*...
        #
        # In this case, *ALL* trailing type parameters were consumed. The only
        # remaining type parameter to be consumed is the middle unpacked type
        # variable tuple.
        (
            hints_pep646_typearg_index_curr ==
            hints_pep646_typevartuple_index
        ) and
        # The 0-based index of the current trailing child hint to be consumed is
        # or exceeds that of the last *LEADING* child hint consumed by the
        # "while" loop far above...
        #
        # Two cases arise. The 0-based index of the current trailing child hint
        # to be consumed is either:
        # * Exactly that of the last *LEADING* child hint. Then *ALL* trailing
        #   child hints were consumed by the "while" loop above. Zero trailing
        #   child hints remain to be consumed by this unpacked type variable
        #   tuple -- a valid edge case.
        # * Greater than that of the last *LEADING* child hint. Then one or more
        #   trailing child hints were *NOT* consumed by the "while" loop above.
        #   One or more trailing child hints remain to be consumed by this
        #   unpacked type variable tuple -- also a valid use case.
        #
        # In either case, zero or more trailing child hints were *NOT* consumed
        # by the "while" loop above. Since an unpacked type variable tuple
        # permissively consumes zero or more child hints, this unpacked type
        # variable tuple should now do so.
        (
            hints_pep646_child_index_curr >=
            hints_pep646_child_index_first - 1
        )
    ):
        # print('Mapping unpacked type variable tuple to excess child hints...')

        # Tuple of the zero or more excess child hints *NOT* already consumed
        # above by a trailing type variable, defined here as the slice of the
        # tuple of the zero or more trailing child hints...
        #
        # Note that raw tuples are, by definition, PEP-noncompliant. Ergo, this
        # tuple is PEP-noncompliant as well and thus unsuitable for being
        # directly mapped to this unpacked type variable tuple.
        hint_sub_childs_excess = hint_sub_childs[
            # Starting at the index of the first trailing child hint *AND*...
            hints_pep646_child_index_first:
            # Ending at the index of the last excess trailing child hint. Note
            # that slice syntax requires incrementing the last index, which it
            # treats as analogous to a length. Specifically, slice syntax
            # ignores the item at the last index.
            #
            # Oh, Python... You sweet summer child.
            hints_pep646_child_index_curr + 1
        ]
        # print(f'hint_sub_childs_excess: {hint_sub_childs_excess}')

        # Target hint to which this unpacked type variable will be mapped below,
        # synthesized from this PEP-noncompliant tuple slice into a
        # PEP-compliant type hint.
        hint_pep646_typevartuple_target: Hint = SENTINEL  # type: ignore[assignment]

        # If exactly one child hint has *NOT* already consumed, directly map
        # this unpacked type variable to this child hint rather than mapping
        # this unpacked type variable to the 1-tuple containing this child hint.
        #
        # Note that this is *NOT* merely a negligible optimization, although
        # this is technically that. This edge case is required to correctly map
        # unpacked type variable tuples to other unpacked type variable tuples
        # *WITHOUT* triggering infinite recursion. Why? Because the
        # reduce_hint_typearg() function reduces unpacked type variable tuples
        # that have been previously mapped to unpacked type variable tuples with
        # iteration over the returned "typearg_to_hint_sub_merged" dictionary.
        # For efficiency and simplicity, that iteration only supports direct
        # mappings. That iteration does *NOT* support an unpacked type variable
        # tuple mapping to a 1-tuple containing an unpacked type variable tuple.
        # Consider an example that would induce infinite recursion (unless
        # explicitly handled):
        #     from typing import Generic, TypeVarTuple
        #
        #     Ts = TypeVarTuple('Ts')
        #     Tt = TypeVarTuple('Tt')
        #
        #     class RootGeneric(    Generic[*Ts]): pass
        #     class StemGeneric(RootGeneric[*Tt]): pass
        #     class LeafGeneric(StemGeneric[*Ts]): pass
        if len(hint_sub_childs_excess) == 1:
            hint_pep646_typevartuple_target = hint_sub_childs_excess[0]
        # Else, either zero *OR* two or more child hints have *NOT* already been
        # consumed. In either case, only a tuple of child hints correctly
        # expresses this excessive mapping.
        else:
            #FIXME: [SPEED] Inefficient. This factory internally creates and
            #then discards a full-blown list object just to create this
            #unpacked tuple. Instead, we should:
            #* Define a new make_hint_pep646_tuple_unpacked_pure() factory,
            #  dynamically creating and returning a new semantically equivalent
            #  pure-Python "typing.Unpack[tuple[...]]" hint.
            #* Call that factory here instead.

            # PEP 646-compliant unpacked tuple hint of the form
            # "*tuple[hint_sub_childs_excess[0], ..., hint_sub_childs_excess[N]]".
            hint_pep646_typevartuple_target = (
                make_hint_pep646_tuple_unpacked_prefix(
                    hint_sub_childs_excess))
        # print(f'hint_pep646_typevartuple_target: {hint_pep646_typevartuple_target}')

        # Map this source type variable tuple to this target child hint,
        # possibly overwriting any prior such mapping of this type variable
        # tuple by either this call or a prior call of this function.
        #
        # Note that PEP standards support mapping type variable tuples *ONLY* to
        # other type variable tuples or unpacked tuple hints. Since the former
        # fails to apply here, only the latter applies. Consider PEP 696, for
        # example, which explicitly states:
        #     TypeVarTuple defaults are defined using the same syntax as
        #     TypeVars but use an unpacked tuple of types instead of a single
        #     type or another in-scope TypeVarTuple (see Scoping Rules).
        #
        #     DefaultTs = TypeVarTuple(
        #         "DefaultTs", default=Unpack[tuple[str, int]])
        #
        # In the terminology of this factory function, the above example would
        # effectively add this mapping to "typearg_to_hint_sub_merged":
        #     {DefaultTs: *tuple[str, int]], ...}
        _merge_hint_typearg_to_hint_sub(
            typearg_to_hint_sub_merged=typearg_to_hint_sub_merged,
            typearg=hint_pep646_typevartuple,
            hint_sub_child=hint_pep646_typevartuple_target,
        )

# ....................{ PRIVATE ~ mergers                  }....................
def _merge_hint_typearg_to_hint_sub(
    typearg_to_hint_sub_merged: TypeArgUnpackedToHintMutable,
    typearg: TypeArgUnpacked,
    hint_sub_child: Hint,
) -> None:
    '''
    Selectively override in the passed merged type parameter lookup table any
    existing binding of the passed **unpacked type parameter** (i.e.,
    :pep:`484`-compliant type variable, :pep:`612`-compliant unpacked parameter
    specification, or :pep:`646`-compliant unpacked type variable tuple) to a
    child type hint subscripting a transitive parent type hint of the **current
    subscripted type hint** (i.e., being reduced by the
    :func:`.reduce_hint_subbed` reducer) with a new binding of this same type
    parameter to the passed child type hint subscripting this current hint.

    Parameters
    ----------
    typearg_to_hint_sub_merged : TypeArgUnpackedToHintMutable
        **Merged type parameter lookup table** (i.e., dictionary mapping from
        all unpacked type parameters originally parametrizing the unsubscripted
        forms of both this hint *and* all transitive parent hints of this hint
        if any to the corresponding child hints subscripting these hints).
    typearg : TypeArgUnpacked
        Source unpacked type parameter to be mapped to this child hint.
    hint_sub_child : Hint
        Target child hint subscripting the current subscripted hint.
    '''
    assert isinstance(typearg_to_hint_sub_merged, MutableMapping), (
        f'{repr(typearg_to_hint_sub_merged)} not mutable mapping.')

    # (Possibly non-type parameter) child hint subscripting this same type
    # parameter of a transitive parent of this hint if any *OR* the sentinel
    # placeholder otherwise (i.e., if no child hint subscripts this type
    # parameter of a transitive parent of this hint).
    hint_sub_parent = typearg_to_hint_sub_merged.get(typearg, SENTINEL)

    # If either...
    if (
        # No child hint subscripts this type parameter of a transitive parent of
        # this hint *OR*...
        #
        # In this case, *NO* conflict exists. Mapping this type parameter to the
        # child hint subscripting this hint is thus intrinsically safe.
        hint_sub_parent is SENTINEL or
        # Else, some child hint subscripts this type parameter of a transitive
        # parent of this hint. Ergo, both this hint *AND* a transitive parent
        # hint of this hint subscript this type parameter by a child hint.
        # Unless these two child hints are exactly the same (which is unlikely),
        # a merge conflict now arises. In Python, a variable can only be bound
        # to one value at any given time. Likewise, in Pytho's typing theory, a
        # type parameter can only be bound to one child hint at any given time.
        # A type parameter *CANNOT* be concurrently bound to multiple child
        # hints. There exists only a one-to-one mapping between any type
        # parameter and the child hint subscripting that type parameter. Which
        # of these child hints do we map this type parameter to, then? The
        # answer to that question is both easy to implement and synopsize, but
        # somewhat less easy to accept in full:
        # * We prefer to map this type parameter to the child hint subscripting
        #   this hint (rather than a transitive parent of this hint) in *ALMOST*
        #   all cases. The exception is:
        #   * We selectively map this type parameter to the child hint
        #     subscripting a transitive parent of this hint (rather than this
        #     hint) *ONLY* when:
        #     * The child hint subscripting this hint is also a type parameter
        #       (which is non-ideal) *AND*...
        #     * The child hint subscripting that transitive parent of this hint
        #       is *NOT* also a type parameter (which is ideal). Mapping to
        #       non-type parameters thus takes precedence over mapping to type
        #       parameters.
        #
        #     This edge case is rare, occurring *ONLY* for mutually recursive
        #     PEP 695-compliant type aliases in which two or more type aliases
        #     participate in a cyclic chain of recursion. Consider the example:
        #         >>> type A[T] = list[B[T]]
        #         >>> type B[U] = set[U] | A[U]  # <-- OHNOES
        #         >>> is_bearable([[{'42',}]], A[int])
        #         False
        #
        # The child hint subscripting this type parameter of a transitive parent
        # of this hint is itself a type parameter *OR*...
        #
        # Two cases then arise. Either:
        # * The child hint subscripting this type parameter of this hint is
        #   *NOT* a type parameter and is thus concrete. Concrete type hints
        #   impose strict semantic constraints and are thus *MUCH* more
        #   meaningful than abstract type parameters, which impose only loose
        #   semantic constraints (e.g., upper type bounds). In this case, this
        #   child hint clearly takes precedence over the target type parameter
        #   subscripting this source type parameter of a transitive parent of
        #   this hint. Remapping the prior mapping of this source type parameter
        #   from that target type parameter to this child hint is thus ideal.
        # * The child hint subscripting this type parameter of this hint is also
        #   a type parameter and thus also abstract. This target type parameter
        #   *STILL* takes precedence over that target type parameter
        #   subscripting this source type parameter of a transitive parent of
        #   this hint. Why? Because, all else being equal, the child hint
        #   specifically subscripting this hint is more semantically applicable
        #   to this hint than the equivalent child hint inherited from a
        #   transitive parent of this hint. Remapping the prior mapping of this
        #   source type parameter from that target type parameter to this
        #   concrete child hint is thus *STILL* ideal.
        is_hint_typearg_unpacked(hint_sub_parent)   # pyright: ignore
    ):
        # print(f'Remapping {typearg} from parent subscripted child hint {hint_sub_parent}...')
        # print(f'...to current hint subscripted child hint {hint_sub_child}!')

        # Bind this source type parameter to either...
        typearg_to_hint_sub_merged[typearg] = (  # pyright: ignore
            # If the child hint subscripting this type parameter of this hint is
            # also a type parameter and thus also abstract, then two cases
            # arise. Either:
            # * A transitive parent of this hint previously bound this child
            #   hint type parameter to yet another target type hint. In this
            #   case, bind this source type parameter to that target type hint
            #   (rather than this child hint type parameter).
            # * *NO* transitive parent of this hint previously bound this child
            #   hint type parameter to yet another target type hint. In this
            #   case, fallback to binding this source type parameter to this
            #   child hint type parameter.
            typearg_to_hint_sub_merged.get(hint_sub_child, hint_sub_child)
            if is_hint_typearg_unpacked(hint_sub_child) else
            # Else, the child hint subscripting this type parameter of this hint
            # is *NOT* also a type parameter and is thus concrete. In this case,
            # bind this source type parameter to this concrete child hint.
            hint_sub_child
        )
    # Else, the child hint subscripting this type parameter of a transitive
    # parent of this hint is *NOT* also a type parameter and is thus concrete.
    #
    # If the child hint subscripting this type parameter of this hint is *NOT*
    # also a type parameter, then both of these child hints are concrete.
    # Similar logic as above applies. This child hint *STILL* takes precedence
    # over that child parameter subscripting this source type parameter of a
    # transitive parent of this hint. Why? Because, all else being equal, the
    # child hint specifically subscripting this hint is more semantically
    # applicable to this hint than the equivalent child hint inherited from a
    # transitive parent of this hint. Remapping the prior mapping of this source
    # type parameter from that child hint to this child hint is *STILL* ideal.
    elif not is_hint_typearg_unpacked(hint_sub_child):
        # print(f'Remapping {typearg} from parent subscripted child hint {hint_sub_parent}...')
        # print(f'...to current hint subscripted child hint {hint_sub_child}!')
        typearg_to_hint_sub_merged[typearg] = hint_sub_child
    # Else, the child hint subscripting this type parameter of this hint is also
    # a type parameter and thus abstract. However, as established above, the
    # child hint subscripting this type parameter of a transitive parent of this
    # hint is concrete! Concrete child hints *ALWAYS* take precedence over
    # abstract child hints. This is thus the *ONE AND ONLY* edge case in which
    # remapping the prior mapping of this source type parameter from that
    # concrete child hint to this target type parameter would be non-ideal, due
    # to erroneously relaxing the strict semantic constraints imposed by a
    # concrete child hint to the loose semantic constraints imposed by an
    # abstract type parameter. The correct decision is to instead preserve the
    # existing mapping of this source type parameter to the concrete child hint
    # subscripting a transitive parent of this hint.
