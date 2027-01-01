#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Project-wide :pep:`484`-, :pep:`612`-, or :pep:`646`-compliant **type parameter
reducers** (i.e., low-level callables converting :pep:`484`-compliant type
variables, :pep:`612`-compliant parameter specifications, and/or
:pep:`646`-compliant type variable tuples to lower-level type hints more readily
consumable by :mod:`beartype`).

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ TODO                               }....................
#FIXME: [PEP 696] Handle "PEP 696 – Type Defaults for Type Parameters" under
#Python >= 3.13:
#    https://peps.python.org/pep-0696
#
#This PEP induces edge cases in _make_hint_typearg_to_hint(). Notably, when the
#caller passes more type parameters than child hints to that factory, we
#currently silently ignore and thus preserve those "excess" type parameters.
#Under Python >= 3.13, however, we *MUST* instead now:
#* Manually iterate over any excess *LEADING* type parameters in left-to-right
#  parametrization order. For each such parameter:
#  * If that type parameter defines a default, map that parameter to that
#    default.
#  * Else, halt this iteration immediately.
#
#Note that:
#* Some (or even all) of the above logic may actually already be implicitly
#  supported due to the reduce_hint_typearg() reducer, which now supports PEP
#  696-compliant defaults.
#* This does apply to both PEP 484-compliant type variables *AND* PEP
#  646-compliant unpacked type variable tuples. Both can be defaulted.
#* This does *NOT* apply to *TRAILING* type parameters. PEP 696 mandates that
#  @beartype should raise an exception if *ANY* trailing type parameter
#  following an unpacked type variable tuple has a default. Just "Ugh!"

# ....................{ IMPORTS                            }....................
from beartype._cave._cavemap import NoneTypeOr
from beartype._check.convert._reduce._redrecurse import (
    is_hint_recursive,
    make_hint_sane_recursable,
)
from beartype._check.cls.call.calldataabc import BeartypeCallDataABC
from beartype._check.cls.hint.sane.hintsane import (
    HINT_SANE_IGNORABLE,
    HINT_SANE_RECURSIVE,
    HintSane,
)
from beartype._data.hint.sign.datahintsigns import (
    HintSignTypeVar,
    HintSignPep646TypeVarTupleUnpacked,
)
from beartype._data.kind.datakindiota import SENTINEL
from beartype._data.typing.datatypingport import Hint
from beartype._util.hint.pep.proposal.pep484.pep484typevar import (
    get_hint_pep484_typevar_bounded_constraints_or_none,
    # is_hint_pep484_typevar,
)
from beartype._util.hint.pep.proposal.pep696 import (
    get_hint_typearg_packed_default_or_sentinel)
from beartype._util.hint.pep.proposal.typearg.peptypeargpack import (
    pack_hint_typearg_unpacked)
from beartype._util.hint.pep.proposal.typearg.peptypeargtest import (
    is_hint_typearg_unpacked)
from beartype._util.hint.pep.utilpepsign import get_hint_pep_sign_or_none
from typing import Optional

# ....................{ REDUCERS                           }....................
def reduce_hint_typearg(
    call_curr: BeartypeCallDataABC,
    hint: Hint,
    hint_parent_sane: Optional[HintSane],
    exception_prefix: str,
    **kwargs
) -> HintSane:
    '''
    Reduce the passed PEP-compliant **unpacked type parameter** (i.e.,
    :pep:`484`-compliant type variable, :pep:`612`-compliant unpacked parameter
    specification, or :pep:`646`-compliant unpacked type variable tuple) to a
    lower-level type hint currently supported by :mod:`beartype`.

    This reducer is intentionally *not* memoized (e.g., by the
    ``callable_cached`` decorator), as reducers cannot be memoized.

    Parameters
    ----------
    call_curr : BeartypeCallDataABC
        **Beartype call metadata** (i.e., dataclass aggregating *all* common
        metadata encapsulating the user-defined callable, type, or statement
        currently being type-checked by the end user).
    hint : Hint
        Type parameter to be reduced.
    hint_parent_sane : Optional[HintSane]
        Either:

        * If the passed hint is a **root** (i.e., top-most parent hint of a tree
          of child hints), :data:`None`.
        * Else, the passed hint is a **child** of some parent hint. In this
          case, the **sanified parent type hint metadata** (i.e., immutable and
          thus hashable object encapsulating *all* metadata previously returned
          by :mod:`beartype._check.convert.convmain` sanifiers after
          sanitizing the possibly PEP-noncompliant parent hint of this child
          hint into a fully PEP-compliant parent hint).
    exception_prefix : str
        Human-readable substring prefixing raised exception messages.

    All remaining keyword-only parameters are silently ignored.

    Returns
    -------
    HintSane
        Either:

        * If this type parameter is **recursive** (i.e., previously transitively
          mapped to itself by a prior call to this reducer), this type parameter
          *must* be ignored to avoid infinite recursion. In this case, the
          :data:`.HINT_SANE_RECURSIVE` singleton.
        * Else if the type parameter lookup table encapsulated by the passed
          sanified parent type hint metadata maps this type parameter to another
          type hint, the latter.
        * Else if this type parameter is both unbounded and unconstrained, this
          type parameter is ignorable. In this case, the
          :data:`.HINT_SANE_IGNORABLE` singleton.
        * Else, this type parameter's lover-level bounds or constraints.
    '''
    # print(f'Reducing PEP 484 type parameter {hint} with parent hint {hint_parent_sane}...')

    # ....................{ LOCALS                         }....................
    # Child hint to which the passed type parameter is currently "bound".
    # Equivalently, this is the child hint subscripting the passed type
    # parameter of some parent hint (according to the type parameter lookup
    # table previously frozen with the passed sanified parent type hint
    # metadata) if any *OR* this type parameter as is (i.e., if this *NO* such
    # child hint subscripts this type parameter).
    #
    # In type parameter parlance, this type parameter semantically "binds" to
    # this child hint across all deeper nestings of the current branch of this
    # tree of type hints (i.e., tree of all child type hints transitively
    # accessible from any given root type hint), until possibly re-bound to a
    # different child hint by some subsequent subscription in a deeper nesting.
    # For the moment, this binding applies.
    hint_reduced = _get_hint_typearg_subbing(
        hint=hint, hint_parent_sane=hint_parent_sane)

    # 2-tuple of this type parameter and its current binding. Since *ANY*
    # nesting level of *ANY* branch of a type hint tree may rebind *ANY* type
    # parameter to *ANY* arbitrary hint, type parameters in and of themselves
    # are ambiguous with respect to recursion guard detection. Only the
    # combination of a type parameter and the child hint it binds to at any
    # nesting level of such a tree suffices: e.g.,
    #     from beartype.door import die_if_unbearable  # <-- unbearable machinery
    #
    #     # PEP 695-compliant type alias trivially aliasing the PEP
    #     # 585-compliant "list" type hint factory parametrized by a PEP
    #     # 484-compliant type variable (i.e., "typing.TypeVar" object).
    #     type list_T[T] = list[T]
    #
    #     # This statement-level runtime type-checker should raise an exception.
    #     # Why? The passed doubly-nested list fails to satisfy this type alias
    #     # non-recursively subscripted by yet another instance of itself
    #     # subscripted by a simple type, effectively matching *ONLY*
    #     # doubly-nested lists of integers.
    #     #
    #     # However, if the definition of the "hint_recursable" local variable
    #     # were instead simplified to merely "hint_recursable = hint" below,
    #     # this call would instead silently pass. Why? Let's take this one
    #     # incremental step at a time. This is a doozy. This always is:
    #     # 1. The outermost "list_T[list_T[int]]" hint binds "list_T[int]" to
    #     #    "T". Equivalently, "T -> list_T[int]" in typing jargon.
    #     # 2. This reducer is called. The make_hint_sane_recursable() factory
    #     #    called below records that "T" has been visited exactly one.
    #     # 3. The inner "list_T[int]" binds "int" to "T". Equivalently, "T ->
    #     #    int" in typing jargon.
    #     # 4. This reducer is called again. The is_hint_recursive() tester
    #     #    called below erroneously detects that "T" has already been
    #     #    visited, despite the fact that "T" has been re-bound since
    #     #    make_hint_sane_recursable() was previously called and thus *NOT*
    #     #    already visited under this binding.
    #     # 5. This reducer then erroneously returns "HINT_SANE_RECURSIVE"
    #     #    rather than "int", resulting in false positives.
    #     die_if_unbearable(([['Totally not an int.']], list_T[list_T[int]]))
    hint_recursable = (hint, hint_reduced)

    # ....................{ PHASE                          }....................
    # This reducer is divided into a series of sequential phases:
    # * Decide whether this type parameter is recursive.
    # * Map this type parameter to its associated target hint by the lookup
    #    table previously associated with this type parameter (if any).
    # * Reduce this type parameter to its default (if any).
    # * Reduce this type parameter to its bounded constraints (if any).
    # * Decide the recursion guard for this type parameter.
    #
    # All phases are non-trivial. The output of each phase is sanified hint
    # metadata (i.e., a "HintSane" object) containing the result of the decision
    # problem decided by that phase.

    # ....................{ PHASE ~ recurse                }....................
    # If this type parameter is recursive (i.e., previously transitively mapped
    # to itself by a prior call to this reducer), ignore this type parameter to
    # avoid infinite recursion.
    if is_hint_recursive(
        hint_recursable=hint_recursable,
        hint_parent_sane=hint_parent_sane,
        hint_recursable_depth_max=_TYPEARG_RECURSABLE_DEPTH_MAX,
    ):
        # print(f'Ignoring recursive type parameter {hint} with parent {hint_parent_sane}!')
        return HINT_SANE_RECURSIVE
    # Else, this type parameter is *NOT* recursive.

    # ....................{ PHASE ~ default                }....................
    # If this hint is still an unpacked type parameter...
    if is_hint_typearg_unpacked(hint_reduced):
        # Packed type parameter underlying this unpacked type parameter.
        hint_packed = pack_hint_typearg_unpacked(
            hint=hint_reduced, exception_prefix=exception_prefix)

        # PEP 696-compliant default parametrizing this type parameter if any
        # *OR* the sentinel placeholder otherwise (i.e., if this type parameter
        # has *NO* default).
        hint_default = get_hint_typearg_packed_default_or_sentinel(
            hintable=call_curr.decoratee,
            hint=hint_packed,
            exception_prefix=exception_prefix,
        )

        # If this type parameter has a default, reduce this type parameter to
        # this default.
        if hint_default is not SENTINEL:
            hint_reduced = hint_default
        # Else, this type parameter has *NO* default. In this case, preserve
        # this type parameter as is (for the moment).
    # Else, this hint is no longer a type parameter.

    # ....................{ PHASE ~ bounds                 }....................
    # Sign uniquely identifying this type parameter.
    hint_reduced_sign = get_hint_pep_sign_or_none(hint_reduced)  # pyright: ignore

    # If this hint is still a PEP 484-compliant type variable (e.g., due to
    # either not being mapped by this lookup table *OR* being mapped by this
    # lookup table to yet another type variable)...
    if hint_reduced_sign is HintSignTypeVar:
        # PEP-compliant hint synthesized from all bounded constraints
        # parametrizing this type parameter if any *OR* "None" otherwise (i.e.,
        # if this type parameter is both unbounded *AND* unconstrained).
        hint_reduced = get_hint_pep484_typevar_bounded_constraints_or_none(
            hintable=call_curr.decoratee,
            hint=hint_reduced,  # pyright: ignore
            exception_prefix=exception_prefix,
        )

        # If this type parameter is both unbounded *AND* unconstrained, this
        # type parameter is currently *NOT* type-checkable and is thus
        # ignorable. Reduce this type parameter to the ignorable singleton.
        if hint_reduced is None:
            return HINT_SANE_IGNORABLE
        # Else, this type parameter is either bounded *OR* constrained. In
        # either case, preserve this newly synthesized hint.
        # print(f'Reducing PEP 484 type parameter {repr(hint)} to {repr(hint_bound)}...')
        # print(f'Reducing non-beartype PEP 593 type hint {repr(hint)}...')
    # Else, this hint is *NOT* a PEP 484-compliant type variable. If this hint
    # was a type variable, one or more transitive parent hints previously mapped
    # this type parameter to a non-type variable.
    #
    # In any case, only type variables currently accept bounds and constraints;
    # neither PEP 612-compliant parameter specifications *NOR* PEP 646-compliant
    # type variable tuples accept bounds or constraints. Both are unconstrained
    # and thus are currently *NOT* type-checkable and thus are ignorable.
    #
    # If this hint is still a PEP 646-compliant unpacked type variable tuple
    # (e.g., due to either not being mapped by this lookup table *OR* being
    # mapped by this lookup table to yet another unpacked type variable tuple),
    # reduce this unconstrained type parameter to the ignorable singleton.
    elif hint_reduced_sign is HintSignPep646TypeVarTupleUnpacked:
        #FIXME: *HMMM*. This is *ABSOLUTELY* wrong. Type variable tuples aren't
        #like type variables. They actually signify something: notably, that
        #zero or more child hints should be matched. To do so, type variables
        #tuples should be reduced to the PEP 646-compliant unpacked fixed tuple
        #hint "*tuple[object, ...]". Ergo, this should instead resemble here:
        #    return make_hint_pep646_tuple_unpacked_prefix((object, ...))
        #
        #Of course, repeatedly recreating the same hint for *EVERY* single
        #type variable tuple is awful. Instead:
        #* Append a new public global variable to "pep646692" resembling:
        #      HINT_PEP646_TUPLE_UNPACKED_VARIADIC_ANY = make_hint_pep646_tuple_unpacked_prefix(
        #          (object, ...))
        #* Import and return that instead here: e.g.,
        #      return HINT_PEP646_TUPLE_UNPACKED_VARIADIC_ANY
        return HINT_SANE_IGNORABLE
    # Else, this hint is *NOT* a PEP 646-compliant unpacked type variable tuple.
    # In this case, this hint is *NOT* an unconstrained type parameter and thus
    # *NOT* trivially ignorable. Preserve this reduced hint as is.

    # ....................{ PHASE ~ guard                  }....................
    # Decide the recursion guard protecting this possibly recursive type
    # parameter against infinite recursion.
    #
    # Note that this guard intentionally applies to the original unreduced type
    # parameter rather than the newly reduced hint decided by the prior phase.
    # Thus, we pass "hint_recursable=hint" rather than
    # "hint_recursable=hint_reduced".
    hint_sane = make_hint_sane_recursable(
        # The recursable form of this type parameter is its original unreduced
        # form tested by the is_hint_recursive() recursion guard above.
        hint_recursable=hint_recursable,
        # The non-recursable form of this type parameter is its new reduced
        # form.
        hint_nonrecursable=hint_reduced,  # pyright: ignore
        hint_parent_sane=hint_parent_sane,
    )

    # ....................{ RETURN                         }....................
    # Return this metadata.
    return hint_sane

# ....................{ PRIVATE ~ constants                }....................
_TYPEARG_RECURSABLE_DEPTH_MAX = 0
'''
Value of the optional ``hint_recursable_depth_max`` parameter passed to the
:func:`.is_hint_recursive` tester by the :func:`.reduce_hint_pep484_typevar`
reducer.

This depth ensures that :pep:`484`- or :pep:`646`-compliant type parameters are
considered to be recursive *only* after having been recursed into at most this
many times before (i.e., *only* after having been visited exactly once as a
child hint of an arbitrary parent hint). By definition, type parameters are
guaranteed to *never* be parent hints. Ergo, recursing into type parameters
exactly once suffices to expand exactly one nesting level of non-trivial
recursive data structures. This mirrors the restrained recursion allowed by
other reducers.

Consider :pep:`695`-compliant type aliases, for example. Unlike type parameters,
type aliases are guaranteed to *always* be parent hints. The value of the
optional ``hint_recursable_depth_max`` parameter passed to the
:func:`.is_hint_recursive` tester by :pep:`695`-specific reducers is thus one
greater than the value of this global. Nonetheless, the real-world effect is
exactly the same: exactly one nesting level of type aliases is expanded.

Consider the following :pep:`484`-compliant generic recursively subscripted by
itself via a :pep:`484`-compliant type variable ``T``:

.. code-block:: python

   class GenericList[T](): ...
   RecursiveGenericList = GenericList[GenericList]

Instances of this generic satisfying the type hint ``RecursiveGenericList``
contain an arbitrary number of other instances of this generic, exhibiting this
internal structure:

.. code-block:: python

   recursive_generic_list = GenericList()
   recursive_generic_list.append(recursive_generic_list)

Halting recursion at the first expansion of the type parameter ``T`` then
reduces the type hint ``RecursiveGenericList`` to
``GenericList[GenericList[T]]``, , which reduces to
``GenericList[GenericList[HINT_SANE_RECURSIVE]]``, , which reduces to
``GenericList[GenericList]`` -- conveying exactly one layer of the internal
semantics of this recursive data structure.
'''

# ....................{ PRIVATE ~ getters                  }....................
#FIXME: Revise docstring up, yo. *sigh*
def _get_hint_typearg_subbing(
    hint: Hint, hint_parent_sane: Optional[HintSane]) -> Hint:
    '''
    Child hint subscripting the passed PEP-compliant **unpacked type parameter**
    (i.e., :pep:`484`-compliant type variable, :pep:`612`-compliant unpacked
    parameter specification, or :pep:`646`-compliant unpacked type variable
    tuple) in some parent hint according to the type parameter lookup table
    previously frozen with the passed **sanified parent type hint metadata**
    (i.e., :class:`.HintSane` object) if any *or* this unpacked type parameter
    as is otherwise (i.e., if this *no* child hint subscripts this type
    parameter in some parent hint).

    Parameters
    ----------
    hint : Hint
        Type parameter to be reduced.
    hint_parent_sane : Optional[HintSane]
        Either:

        * If the passed hint is a **root** (i.e., top-most parent hint of a tree
          of child hints), :data:`None`.
        * Else, the passed hint is a **child** of some parent hint. In this
          case, the **sanified parent type hint metadata** (i.e., immutable and
          thus hashable object encapsulating *all* metadata previously returned
          by :mod:`beartype._check.convert.convmain` sanifiers after
          sanitizing the possibly PEP-noncompliant parent hint of this child
          hint into a fully PEP-compliant parent hint).

    Returns
    -------
    '''
    assert isinstance(hint_parent_sane, NoneTypeOr[HintSane]), (
        f'{repr(hint_parent_sane)} neither sanified hint metadata nor "None".')

    # ....................{ LOCALS                         }....................
    # Child hint subscripting this type parameter in any parent hint if any *OR*
    # this type parameter as is otherwise (i.e., if *NO* child hint subscripts
    # this type parameter in a parent hint), defaulting to this type parameter.
    hint_subbing = hint

    # ....................{ SEARCH                         }....................
    # If...
    if (
        # This type parameter is not a root hint and is thus a child hint
        # subscripting a parent hint *AND*...
        hint_parent_sane is not None and
        # That parent hint of this type parameter maps one or more type
        # parameters...
        hint_parent_sane.typearg_to_hint_sub
    ):
        # Type parameter lookup table of this parent hint, localized for
        # usability and negligible efficiency. "Bah! Bah!", we say.
        typearg_to_hint_sub = hint_parent_sane.typearg_to_hint_sub

        # If a parent hint of this type parameter maps exactly one type
        # parameter, prefer a dramatically faster and simpler approach.
        if len(typearg_to_hint_sub) == 1:
            # Hint mapped to by this type parameter if one or more parent hints
            # previously mapped this type parameter to a hint *OR* this type
            # parameter as is otherwise (i.e., if this type parameter is
            # unmapped).
            #
            # Note that this one-liner looks ridiculous, but actually works.
            # More importantly, this is the fastest way to accomplish this.
            hint_subbing = typearg_to_hint_sub.get(hint, hint)  # type: ignore[call-overload]
        # Else, a parent hint of this type parameter mapped two or more type
        # parameters. In this case, fallback to a slower and more complicated
        # approach that avoids worst-case edge cases. This includes recursion in
        # type parameter mappings, which arises in non-trivial class hierarchies
        # involving two or more subscriptable type hints subscripted by two or
        # more type parameters that circularly cycle between one another: e.g.,
        #     from typing import Generic
        #     class GenericRoot[T](Generic[T]): pass
        #
        #     # This directly maps "{T: S}".
        #     class GenericLeaf[S](GenericRoot[S]): pass
        #
        #     # This directly maps "{S: T}", which then combines with the above
        #     # mapping to indirectly map "{S: T, T: S}". Clearly, this indirect
        #     # mapping provokes infinite recursion unless explicitly handled.
        #     GenericLeaf[T]
        else:
            # Type hints previously reduced from this type parameter,
            # initialized to this type parameter.
            hint_subbing_prev = hint

            # Shallow copy of this type parameter lookup table, coerced from an
            # immutable frozen dictionary into a mutable standard dictionary.
            # This enables type parameters reduced by the iteration below to be
            # popped off this copy as a simple (but effective) recursion guard.
            typearg_to_hint_stack = dict(typearg_to_hint_sub)

            #FIXME: [SPEED] *INEFFICIENT.* This has to be done either way, but
            #rather than reperform this O(n) algorithm on every single instance
            #of this type parameter, this algorithm should simply be performed
            #exactly *ONCE* in the
            #reduce_hint_subbed() reducer. Please
            #refactor this iteration over there *AFTER* the dust settles here.
            #FIXME: Actually, it's unclear how exactly this could be refactored
            #into the reduce_hint_subbed()
            #reducer. This reduction here only searches for a single typevar in
            #O(n) time. Refactoring this over to
            #reduce_hint_subbed() would require
            #generalizing this into an O(n**2) algorithm there, probably. Yow!

            # While...
            while (
                # This stack still contains one or more type parameters that
                # have yet to be reduced by this iteration *AND*...
                typearg_to_hint_stack and
                # This hint is still a type parameter...
                is_hint_typearg_unpacked(hint_subbing)
            ):
                # Hint mapped to by this type parameter if one or more parent
                # hints previously mapped this type parameter to a hint *OR*
                # this type parameter as is (i.e., if this type parameter is
                # unmapped).
                #
                # Note that this one-liner destructively pops this type
                # parameter off this temporary stack to prevent this type
                # parameter from being reduced more than once by an otherwise
                # recursive mapping. Since this stack is local to this reducer,
                # this behaviour is only locally destructive and thus safe.
                hint_subbing = typearg_to_hint_stack.pop(
                    hint_subbing_prev, hint_subbing_prev)  # pyright: ignore

                # If this type parameter maps to itself, this mapping is both
                # ignorable *AND* terminates this reduction.
                if hint_subbing is hint_subbing_prev:
                    break
                # Else, this type parameter does *NOT* map to itself.

                # Map this type parameter to this hint.
                hint_subbing_prev = hint_subbing
        # print(f'...to hint {hint} via type parameter lookup table!')
    # Else, this type parameter is unmapped.

    # ....................{ RETURN                         }....................
    # Return this child hint.
    return hint_subbing
