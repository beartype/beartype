#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Beartype **Decidedly Object-Oriented Runtime-checking (DOOR) literal type hint
classes** (i.e., :class:`beartype.door.TypeHint` subclasses implementing support
for :pep:`586`-compliant :attr:`typing.Literal` type hints).

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ IMPORTS                            }....................
from beartype.door._cls.doorabc import (
    TypeHint,
    TupleTypeHints,
)
from beartype._util.cache.func.utilcacheproperty import (
    get_property_var_name,
    property_cached,
)
from beartype._util.hint.pep.proposal.pep586 import make_hint_pep586
from beartype._util.hint.pep.proposal.pep484.pep484604union import (
    make_hint_pep484604_union)
from collections.abc import Hashable

# ....................{ SUBCLASSES                         }....................
class LiteralTypeHint(TypeHint):
    '''
    **Literal type hint wrapper** (i.e., high-level object encapsulating a
    low-level :pep:`586`-compliant :attr:`typing.Literal` type hint).
    '''

    # ..................{ CLASS VARIABLES                    }..................
    # Slot all instance variables defined on this object to minimize the time
    # complexity of both reading and writing variables across frequently called
    # @beartype decorations. Slotting has been shown to reduce read and write
    # costs by approximately ~10%, which is non-trivial.
    __slots__ = (
        # Instance variables implicitly defined by each decoration of a property
        # method by the @property_cached decorator below, whose names are
        # dynamically precomputed by this getter. It doesn't have to make sense.
        get_property_var_name('_args_types_frozenset'),
        get_property_var_name('_union_args_unpacked_wrapped'),
        get_property_var_name('_union_arg_types_wrapped'),
    )

    # ..................{ PRIVATE ~ properties               }..................
    @property
    def _is_args_ignorable(self) -> bool:

        # Return true to present PEP 586-compliant literal hints as subscripted
        # from the low-level perspective of physically existing child hints.
        # Doing so prevents logic elsewhere (e.g., the
        # UnsubscriptedTypeHint._is_subhint_branch() method) from erroneously
        # treating PEP 586-compliant literal hints as unsubscripted.
        return False


    @property
    def _args_wrapped_tuple(self) -> TupleTypeHints:

        # Return the empty tuple to present PEP 586-compliant literal hints as
        # unsubscripted from the high-level perspective of semantically
        # comparable child hints. The arguments subscripting a literal hint are
        # (typically, anyway) *NOT* PEP-compliant type hints and thus *CANNOT*
        # be safely wrapped by "TypeHint" instances. These arguments are merely
        # arbitrary values.
        #
        # Note that this property getter is intentionally *NOT* memoized with
        # @property_cached, as Python already efficiently guarantees the empty
        # tuple to be a singleton.
        return ()

    # ..................{ PRIVATE ~ properties : custom      }..................
    # Custom private properties required *ONLY* be methods defined below.

    #FIXME: Unit test us up, please. *sigh*
    @property  # type: ignore
    @property_cached
    def _args_types_frozenset(self) -> frozenset[tuple[object, type]]:
        '''
        Frozen set of 2-tuples ``(hint_child, hint_child_type)`` for each child
        literal ``hint_child`` subscripting this :pep:`586`-compliant literal
        hint, where:

        * ``hint_child`` is that child literal.
        * ``hint_child_type`` is the type of that child literal.

        This frozen set is memoized for efficiency.

        Design
        ------
        Note that this frozen set intentionally associates each child literal
        with its type. Why? Obscure edge cases in the
        :meth:`._is_subhint` method, which leverages this low-level set to
        efficiently detect whether one literal hint subscripted by one or more
        child literals is a subhint of another literal hint possibly subscripted
        by a different number of child literals. Notably, ``1 == True`` in
        Python, due to frankly indefensible decisions baked into the design of
        Python; however, ``Literal[1] != Literal[True]``, due to :pep:`586`
        requiring that two literal hints compare equal only if both:

        * The child literals subscripting each of those hints are pairwise equal
          *and*...
        * Those child literals share the exact same pairwise types.
        '''

        # Frozen set of the 2-tuple of each child literal subscripting this
        # literal hint *AND* the type of that child literal.
        return frozenset(
            (hint_child, type(hint_child)) for hint_child in self._args)

    # ..................{ PRIVATE ~ properties : custom union}..................
    #FIXME: Unit test us up, please. *sigh*
    @property  # type: ignore
    @property_cached
    def _union_args_unpacked_wrapped(self) -> TypeHint:
        '''
        If this :pep:`586`-compliant literal hint is subscripted by:

        * Only one child literal (e.g., ``typing.Literal[0xBEEFBABE]``), this
          same type hint wrapper unmodified (e.g.,
          ``beartype.door.TypeHint(typing.Literal[0xBEEFBABE])``).
        * Two or more child literals (e.g., ``typing.Literal[0xCAFEBABE,
          'so cafe so babe']``)), a type hint wrapper wrapping the :pep:`484`-
          or :pep:`604`-compliant union iteratively subscripted by one new
          :pep:`586`-compliant literal hint subscripted by each of these child
          literals alone (e.g.,
          ``beartype.door.TypeHint(typing.Literal[0xCAFEBABE] |
          typing.Literal['so cafe so babe'])``).
        '''

        # If this literal hint is subscripted by only one child literal, return
        # this literal hint as is unmodified.
        #
        # Technically, this is merely an optimization; unions subscripted by
        # only one child hint transparently reduce to that child hint.
        # Pragmatically, this improves both readability and sanity. Everyone
        # expects unions to be preserved rather than destroyed regardless of the
        # number of child hints subscripting those unions.
        if len(self._args) == 1:
            return self
        # Else, this literal hint is subscripted by two or more child literals.

        # Tuple comprised of one PEP 586-compliant literal hint subscripted by
        # each child hint subscripting this parent literal hint (e.g.,
        # "(Literal[1], Literal[2])" if this hint is "Literal[1, 2]").
        union_literals = tuple(
            make_hint_pep586((hint_child,)) for hint_child in self._args)

        # PEP 484- or 604-compliant union subscripted by these new PEP
        # 586-compliant literal hints (e.g., "UnionTypeHint(Literal[1] |
        # Literal[2]))" if this hint is "Literal[1, 2]")
        hint_union_literals = make_hint_pep484604_union(union_literals)
        # print(f'hint_union: {hint_union}')

        # Return this union wrapped by "TypeHint".
        return TypeHint(hint_union_literals)


    #FIXME: Unit test us up, please. *sigh*
    @property  # type: ignore
    @property_cached
    def _union_arg_types_wrapped(self) -> TypeHint:
        '''
        If this :pep:`586`-compliant literal hint is subscripted by:

        * Only one child literal (e.g., ``typing.Literal[0xBEEFBABE]``), a type
          hint wrapper wrapping the type of that child literal (e.g.,
          ``beartype.door.TypeHint(int)``).
        * Two or more child literals (e.g., ``typing.Literal[0xCAFEBABE,
          'so cafe so babe']``)), a type hint wrapper wrapping the :pep:`484`-
          or :pep:`604`-compliant union subscripted by the types of all of those
          child literals (e.g., ``beartype.door.TypeHint(int | str)``).
        '''

        # If this literal hint is subscripted by only one child literal, create
        # and return a type hint wrapper wrapping the type of that literal.
        #
        # Technically, this is merely an optimization; unions subscripted by
        # only one child hint transparently reduce to that child hint.
        # Pragmatically, this improves both readability and sanity. Everyone
        # expects unions to be preserved rather than destroyed regardless of the
        # number of child hints subscripting those unions.
        if len(self._args) == 1:
            return TypeHint(type(self._args[0]))
        # Else, this literal hint is subscripted by two or more child literals.

        # Tuple of the types of all child literals subscripting this hint.
        union_types = tuple(type(hint_child) for hint_child in self._args)

        # PEP 484- or 604-compliant union subscripted by these types.
        hint_union_types = make_hint_pep484604_union(union_types)
        # print(f'union_child_types: {union_child_types}')

        # Return this union wrapped by "TypeHint".
        return TypeHint(hint_union_types)

    # ..................{ PRIVATE ~ factories                }..................
    def _make_hash(self) -> int:

        # Low-level hashable object to be hashed below as the hash for this
        # wrapper, defaulting to the literal hint encapsulated by this wrapper.
        wrapper_hashable: Hashable = self._hint

        # If this PEP 586-compliant literal hint is subscripted by two or more
        # child hints, return the hash of a new PEP 484- or 604-compliant union
        # over one new PEP 586-compliant literal hint subscripted by each such
        # child hint individually rather than simply returning the hash of this
        # hint as is. Why? To preserve consistency between this hint and that
        # union, which compare equal and *MUST* thus share the same hash: e.g.,
        #     >>> from beartype.door import TypeHint
        #     >>> from typing import Literal
        #     >>> foo = TypeHint(Literal[1, 2])
        #     >>> bar = TypeHint(Literal[1] | Literal[2])
        #     >>> foo == bar
        #     True  # <-- woah
        #     >>> hash(foo) == hash(bar)
        #     True  # <-- this edge case requires this edge case logic *sigh*
        #
        # Specifically, return the same hash as that returned by the hint
        # wrapper wrapping a PEP 484- or 604-compliant union iteratively
        # subscripted by one new PEP 586-compliant literal hint subscripted by
        # each child literal subscripting this parent literal hint (e.g.,
        # "UnionTypeHint(Literal[1] | Literal[2]))" if this hint is "Literal[1,
        # 2]") rather than simply returning the hash of that union as is. Why?
        # To preserve consistency between this hint and that union wrapper,
        # which compare equal and *MUST* thus share the same hash.
        if len(self._args) >= 2:
            wrapper_hashable = self._union_args_unpacked_wrapped
        # Else, this PEP 586-compliant literal hint is subscripted by either one
        # or no child hints.
        #
        # If this hint is subscripted *ONLY* by the PEP 484-compliant "None"
        # singleton (i.e., "Literal[None]"), return the same hash as that
        # returned by the hint wrapper wrapping that singleton (i.e.,
        # "NoneTypeHint(None)") rather than simply returning the hash of this
        # hint as is. Why? To preserve consistency between this hint and that
        # wrapper, which compare equal and *MUST* thus share the same hash.

        #FIXME: This branch should arguably be shifted into the
        #_union_args_unpacked_wrapped() property accessed above and this
        #*ENTIRE* method then reduced to merely:
        #    return hash(self._union_args_unpacked_wrapped)
        elif len(self._args) == 1 and self._args[0] is None:
            wrapper_hashable = TypeHint(None)  # pyright: ignore
        # Else, this hint is *NOT* subscripted only by the PEP 484-compliant
        # "None" singleton (i.e., "Literal[None]").
        #
        # This hint is thus subscripted by either one non-"None" child hint *OR*
        # no child hints. In either case, preserve this default hashable.

        # Hash this hashable object, yo! *sigh*
        return hash(wrapper_hashable)

    # ..................{ PRIVATE ~ testers                  }..................
    def _is_subhint(self, other: TypeHint) -> bool:

        # Note that this entire method body could be compacted into a single
        # "return" statement but that doing so would hamper debuggability,
        # intelligibility, and readability. For your sanity, we prefer sanity.

        # If the type of each child hint subscripting this literal hint is
        # a subhint (e.g., subclass) of the passed hint, return true.
        #
        # This test handles the admittedly uncommon edge case of comparison
        # against the PEP-noncompliant type of the single child literal
        # subscripting this PEP 586-compliant literal hint: e.g.,
        #     >>> TypeHint(Literal[True]) <= bool
        #     True
        #
        # This test makes little sense until one considers category and group
        # theory. Consider the algebraic number field of integers. There exist
        # countably infinite integers. The set of all integers thus exists,
        # albeit only in the abstract sense. Next, consider a PEP 586-compliant
        # literal hint subscripted by two or more integers (e.g., "Literal[1,
        # 2]"). Semantically, that hint describes the proper subset of integers
        # "{1, 2}". Likewise, the builtin type "int" describes the countably
        # infinite set of all integers. Ergo, *ANY* PEP 586-compliant literal
        # hint subscripted by two or more integers could be considered a subhint
        # of "int". Why? Because one *COULD* (in the abstract, anyway)
        # programmatically construct a total and complete PEP 586-compliant
        # literal hint subscripted by *ALL* possible integers; that hint would
        # then be semantically equivalent to and thus a subhint of "int". Given
        # that, any smaller literal hint *MUST* also then be a subhint of "int".
        # The same logic generalizes to:
        # * *ANY* PEP 586-compliant literal hint subscripted by one integer,
        #   which could be said to describe the proper subset of integers
        #   containing *ONLY* that integer.
        # * *ANY* PEP 586-compliant literal hint subscripted by *ANY* other
        #   types of literals, by the same exact argument.
        #
        # Note that unlike most type hints, each child hint subscripting this
        # literal is typically *NOT* a valid type hint in and of itself (e.g.,
        # "Literal[True]" is a valid type hint, but "True" is not). This test
        # thus *CANNOT* be reduced to this simpler and seemingly more sensible
        # variant:
        #     return all(
        #         hint_child.is_subhint(other)
        #         for hint_child in self._args_wrapped_tuple
        #     )
        if self._union_arg_types_wrapped <= other:
            # print(f'{self} <= {other}? [union literal types] True')
            return True
        # Else, the type of each child hint subscripting this literal hint is
        # *NOT* a subhint (e.g., subclass) of the passed hint.
        #
        # If both...
        #
        # This test handles the admittedly uncommon uncommon edge case of
        # comparison against PEP 484- or 604-compliant unions subscripted by
        # zero or more other arbitrary child hints *AND* one or more PEP
        # 586-compliant literal hints each subscripted by at least the same
        # child literals subscripting this literal hint: e.g.,
        #     >>> TypeHint(Literal[True, False]) <=
        #     ... TypeHint(Literal[True] | Literal[False] | str)
        #     True
        elif (
            # This literal hint is subscripted by two or more child literals
            # *AND*...
            len(self._args) >= 2 and
            # The PEP 484- or 604-compliant union iteratively subscripted by one
            # new PEP 586-compliant literal hint subscripted by each child
            # literal subscripting this parent literal hint (e.g.,
            # "UnionTypeHint(Literal[1] | Literal[2]))" if this hint is
            # "Literal[1, 2]") is a subhint of the passed hint...
            self._union_args_unpacked_wrapped <= other
        ):
            # Then return true.
            # print(f'{self} <= {other}? [union literals] True')
            return True
        # Else, either this literal hint is subscripted by only one child
        # literal *OR* this literal hint is subscripted by two or more child
        # literals but the union described above is *NOT* a subhint of the
        # passed hint.

        # However, this literal hint *COULD* still be a subhint of that hint
        # according to standard typing semantics (e.g., due to itself being a
        # child hint subscripting the passed hint). Decide whether this is the
        # case by deferring to our superclass, which then internally defers to
        # our subclass-specific _is_subhint_branch() method defined below. This
        # fallback is the *ONLY* case calling that method.
        #
        # This test handles common edge cases, including comparison against:
        # * PEP 484-compliant "typing.Any" singleton: e.g.,
        #       >>> TypeHint(Literal[True]) <= TypeHint(typing.Any)
        #       True
        # * PEP 484- or 604-compliant unions subscripted by zero or more other
        #   arbitrary child hints *AND* this same literal hint: e.g.,
        #     >>> TypeHint(Literal[True]) <=
        #     ... TypeHint(Literal[True] | Literal[False] | str)
        #     True
        # * PEP 586-compliant literal hint subscripted by at least the same
        #   child literals subscripting this literal hint: e.g.,
        #       >>> TypeHint(Literal[True]) <= TypeHint(Literal[True, False])
        #       True
        is_subhint_super = super()._is_subhint(other)
        # print(f'{self} <= {other}? [super] {is_subhint_super}')
        return is_subhint_super


    def _is_subhint_branch(self, branch: 'TypeHint') -> bool:

        # If the passed hint is also a literal hint, return true only if the
        # frozen set of both all child literals subscripting this literal hint
        # *AND* the types of those child literals is a subset of the frozen set
        # of both all child literals subscripting the passed literal hint *AND*
        # the types of those child literals.
        if isinstance(branch, LiteralTypeHint):
            is_subhint_branch_literals = (
                self._args_types_frozenset <= branch._args_types_frozenset)
            # print(f'[branch] {self} <= {branch}? [literals] {is_subhint_branch_literals}')
            return is_subhint_branch_literals
        # Else, the passed hint is *NOT* also a literal hint.

        # Defer to the superclass implementation.
        is_subhint_branch_super = super()._is_subhint_branch(branch)
        # print(f'[branch] {self} <= {branch}? [super] {is_subhint_branch_super}')
        return is_subhint_branch_super
