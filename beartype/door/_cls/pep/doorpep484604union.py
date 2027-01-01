#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
**Decidedly Object-Oriented Runtime-checking (DOOR) union type hint classes**
(i.e., :class:`beartype.door.TypeHint` subclasses implementing support
for :pep:`484`-compliant :attr:`typing.Optional` and :attr:`typing.Union` type
hints and :pep:`604`-compliant ``|``-delimited union type hints).

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ IMPORTS                            }....................
from beartype.door._cls.doorabc import (
    CollectionTypeHints,
    FrozenSetTypeHints,
    TupleTypeHints,
    TypeHint,
)
from beartype._util.cache.func.utilcacheproperty import (
    get_property_var_name,
    property_cached,
)
from typing import (
    Any,
    Union,
)

# ....................{ SUBCLASSES                         }....................
class UnionTypeHint(TypeHint):
    '''
    **Union type hint wrapper** (i.e., high-level object encapsulating a
    low-level :pep:`484`-compliant :attr:`typing.Optional` or
    :attr:`typing.Union` type hint *or* :pep:`604`-compliant ``|``-delimited
    union type hint).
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
        # get_property_var_name('_args_wrapped_frozenset'),
        # get_property_var_name('_branches'),
        get_property_var_name('_branches_unique'),
        get_property_var_name('_branches_unique_frozenset_or_hint_child'),
    )

    # ..................{ PRIVATE ~ properties               }..................
    @property
    def _branches(self) -> CollectionTypeHints:

        # Immutable iterable of all branches (i.e., high-level type hint
        # wrappers encapsulating all low-level child hints subscripting
        # (indexing) the low-level parent hint encapsulated by this high-level
        # parent type hint wrapper. Look. Just go with it. We do. Every day.
        #
        # Note that union-specific logic defined throughout this submodule
        # should typically instead access the higher-level union-specific
        # "_branches_unique" property defined below.
        # return self._args_wrapped_frozenset
        return self._args_wrapped_tuple


    @property  # type: ignore
    @property_cached
    def _branches_unique(self) -> TupleTypeHints:
        '''
        Tuple of all **subhint-unique branches** (i.e., high-level type hint
        wrappers encapsulating all low-level **subhint-unique child hints**
        (i.e., child hints that are *not* subhints of any other child hint)
        subscripting this union) of this union.

        If this union is unsubscripted (e.g., is the :pep:`484`-compliant
        unsubscripted :obj:`typing.Union` type hint factory), this union is
        implicitly subscripted by :obj:`typing.Any` under :pep:`484`
        conventions. In thas case, this property pretends this union was
        explicitly subscripted by :obj:`typing.Any` by trivially returning the
        1-tuple singleton ``(TypeHint(typing.Any),)`. Don't ask. We don't.

        Returns
        -------
        tuple[TypeHint, ...]
            Tuple of all subhint-unique branches of this type hint wrapper.
        '''

        # ..................{ IMPORTS                        }..................
        # Avoid circular import dependencies.
        from beartype.door._cls.pep.doorpep586 import LiteralTypeHint
        from beartype.door._cls.pep.pep484.doorpep484any import AnyTypeHint

        # ..................{ PREAMBLE                       }..................
        # Frozen set of the zero or more high-level child "TypeHint" wrappers
        # wrapping the possibly non-unique low-level child hints subscripting
        # this union.
        branches_nonunique = self._branches

        # If this union is unsubscripted (e.g., is the unsubscripted
        # PEP 484-compliant "typing.Union" type hint factory), this union is
        # implicitly subscripted by the PEP 484-compliant "typing.Any" child
        # type hint singleton under PEP 484 conventions. In this case, pretend
        # this union was explicitly subscripted by that child hint *BEFORE*
        # introspecting child hints below.
        #
        # Note that this property is memoized and thus computed once for the
        # unsubscripted PEP 484-compliant "typing.Union" type hint factory for
        # the lifetime of the active Python interpreter. Ergo, there is *NO*
        # benefit to explicitly caching this frozen set (e.g., as a global).
        if not branches_nonunique:
            # print(f'Reducing {self} to "TypeHint(Any)"...')
            branches_nonunique = frozenset((TypeHint(Any),))
        # Else, this union is subscripted by one or more child hints.
        # print(f'args_wrapped_frozenset: {args_wrapped_frozenset}')

        # ..................{ LOCALS                         }..................
        # List of all subhint-unique child hints subscripting this union, where
        # the ad-hoc term "subhint-unique" (which we totally just made up) is
        # defined here as "is *NOT* a subhint of any other child hint
        # subscripting this union." For example:
        # * Given the union "numbers.Number | float | int", this set is simply
        #   "{numbers.Number,}". Why? Because the builtin "float" and "int"
        #   types are both subhints of the standard "numbers.Number" type and
        #   thus redundant rather than unique.
        #
        # This hash has the minor disadvantage of increased time complexity but
        # the major advantage of preserving consistency between equality and
        # hashes. Specifically, doing so ensures that semantically equivalent
        # unions (e.g., "numbers.Number | float" and "numbers.Number | int"),
        # both compare equal *AND* share the same hash.
        branches_unique = []

        # 0-based index of the child hint subscripting this union currently
        # being visited by the outer "while" loop below.
        branch_this_index = 0

        # 0-based index of the child hint subscripting this union currently
        # being visited by the inner "while" loop below.
        branch_that_index = 0

        # Efficiently indexable list of all trivially unique child hints (i.e.,
        # child hints that are *NOT* trivial duplicates of one another)
        # subscripting this union.
        #
        # Note that this sequence is intentionally defined as a mutable list
        # rather than an immutable tuple, due to being mutated during iteration
        # in subtle edge cases. *gulp*
        branches = list(branches_nonunique)

        # Total number of trivially unique child hints subscripting this union.
        branches_len = len(branches)

        # ..................{ SEARCH                         }..................
        # While one or more child hints subscripting this union have yet to be
        # visited by this outer "while" loop...
        #
        # Note that this iteration exhibits O(n**2) time complexity. Although
        # non-ideal, this is also unavoidable. Thankfully, since most real-world
        # unions are subscripted by only a small number of child hints, this is
        # also mostly ignorable in practice.
        while branch_this_index < branches_len:
            # Child hint currently being visited by this outer "while" loop.
            branch_this = branches[branch_this_index]

            # ..................{ PEP ~ 484                  }..................
            # If this child hint is the PEP 484-compliant "typing.Any"
            # catch-all singleton...
            #
            # This logic reduces *ANY* union subscripted by "Any" to the 1-list
            # containing *ONLY* "Any". Semantically, *ALL* unions subscripted by
            # "Any" are effectively subscripted by only one subhint-unique child
            # hint: "Any" itself. However, it is the case that both:
            # * "Any" is a subhint of *ANY* type hint.
            # * *ANY* type hint is a subhint of "Any".
            #
            # Altogether, these observations imply that the logic below would
            # naively "break" on *EVERY* child hint, preventing *ANY* child hint
            # from being appended to the "branches_unique" list, which would
            # thus remain empty. This logic avoids that erroneous edge case.
            #
            # Note that we need *NOT* also explicitly test whether
            # "isinstance(branch_that, AnyTypeHint)", as "branch_this" will
            # eventually be "branch_that" and thus trigger this conditional,
            # thus correctly obliterating all previously accumulated results.
            if isinstance(branch_this, AnyTypeHint):
                # Reduce this list to the 1-list containing *ONLY* "Any", thus
                # obliterating *ALL* previously accumulated subhint-unique child
                # hints.
                branches_unique = [branch_this,]

                # Immediately halt this outer "while" loop.
                break
            # Else, this child hint is *NOT* the PEP 484-compliant "typing.Any"
            # catch-all singleton.
            #
            # ..................{ PEP ~ 586                  }..................
            # If...
            elif (
                # This child hint is a PEP 586-compliant literal hint *AND*...
                isinstance(branch_this, LiteralTypeHint) and
                # This literal hint is subscripted by two or more literal
                # objects (e.g., "typing.Literal[1, 2]")...
                len(branch_this.args) >= 2
            ):
            # Unpack (i.e., expand, explode) this single literal hint into two
            # or more type hint wrappers, each encapsulating one new literal
            # hint subscripted *ONLY* by a single literal object (e.g.,
            # "TypeHint(Literal[1])" and "TypeHint(Literal[2])" if this branch
            # is "TypeHint(Literal[1, 2])"). Doing so ensures that unions over
            # asymmetric partitions of literals (e.g., "Literal[1, 2] |
            # Literal[3]" and "Literal[1, 3] | Literal[2]") preserve
            # equality-hash consistency by both comparing equal and sharing the
            # same hashes: e.g.,
            #     >>> from beartype.door import TypeHint  # <-- boring
            #     >>> from typing import Literal  # <----- moar boring
            #
            #     # All possible literal partitions over the first three
            #     # positive integers.
            #     >>> part1 = Literal[1, 2] | Literal[3]
            #     >>> part2 = Literal[1] | Literal[2, 3]
            #     >>> part3 = Literal[1, 2, 3]
            #
            #     # Do these partitions all compare equal!?
            #     >>> TypeHint(part1) == TypeHint(part2) == TypeHint(part3)
            #     True  # <-- something beautiful just happened
            #
            #     # Do these partitions all share the same hashes!?!?
            #     >>> hash(TypeHint(part1)) == (
            #     ... hash(TypeHint(part2)) == (
            #     ... hash(TypeHint(part3))
            #     True  # <-- something something hallelujah
            #
            # Specifically...
                # Tuple of two or more type hint wrappers, each encapsulating a
                # new literal hint only subscripted by a single literal object.
                # Dismantled, this is:
                # * "branch_this", the type hint wrapper encapsulating the
                #   original PEP 586-compliant literal hint (e.g.,
                #   "TypeHint(Literal[1, 2])").
                # * "_union_args_unpacked_wrapped", a PEP 586-specific type hint
                #   wrapper encapsulating a PEP 604-compliant union of all
                #   literal hints only subscripted by single literal objects
                #   (e.g., "TypeHint(Literal[1] | Literal[2])").
                # * "_branches", the desired tuple (e.g.,
                #   "(Literal[1], Literal[2])").
                branch_this_literals_wrapped = (
                    branch_this._union_args_unpacked_wrapped._branches)
                # print(f'branches before PEP 586 unpack: {branches} [{branch_this_index}] @ {branches_len}')

                # List slice assignment efficiently replacing *IN THE CURRENTLY
                # ITERATED* branches (i.e., list of all non-unique child hints
                # subscripting this union) this literal hint subscripted by two
                # or more literal objects with the same number of new literal
                # hints, each subscripted only by one of those literal objects.
                # For example, if this type hint wrapper encapsulates the
                # low-level union hint "int | Literal[1, 2] | list[str]", this
                # list slice assignment effectively transforms that hint to
                # ""int | Literal[1] | Literal[2] | list[str]".
                branches[branch_this_index:branch_this_index + 1] = (
                    branch_this_literals_wrapped)

                # Trivially update the number of branches accordingly.
                branches_len = len(branches)
                # print(f'branches after PEP 586 unpack: {branches} [{branch_this_index}] @ {branches_len}')

                # Implicitly *REDO* this current iteration of this outer "while"
                # loop! Since the above logic expanded this old literal hint
                # subscripted by two or more literal objects into two or more
                # new literal hints subscripted by only one literal object each,
                # this redo of this iteration will enter the fallback logic
                # below rather than redoing the same literal expansion here. \o/
            # ..................{ FALLBACK                   }..................
            # Else, either:
            # * This child hint is not a PEP 586-compliant literal hint *OR*...
            # * This child hint is a PEP 586-compliant literal hint subscripted
            #   by only one literal object (e.g., "typing.Literal[1]"), in which
            #   case the unpacking performed above is clearly irrelevant.
            #
            # In either case...
            else:
                # print(f'Searching {branches} [{branch_this_index}] for duplicates...')

                # ..................{ DEDUPLICATE            }..................
                # 0-based index of the child hint subscripting this union
                # currently being visited by the inner "while" loop below.
                branch_that_index = 0

                # While one or more child hints subscripting this union have yet
                # to be visited by this inner "while" loop...
                while branch_that_index < branches_len:
                    # Child hint currently being visited by this inner "while"
                    # loop.
                    branch_that = branches[branch_that_index]

                    # If...
                    if (
                        # The outer child hint being visited is *NOT* the same
                        # as the inner child hint being visited *AND*...
                        #
                        # This is *NOT* simply a micro-optimization. Every type
                        # hint is necessarily a subhint of itself. Permitting
                        # this outer child hint to be compared as a subhint
                        # against itself would trigger the "break" statement
                        # below for *ALL* child hints, preventing *ANY* child
                        # hints from being appended to "branches_unique".
                        #
                        # The leading "branch_this_index != branch_that_index"
                        # test, however, *IS* simply a micro-optimization.
                        # Testing integers is faster than testing type hints.
                        # We test the former to short-circuit the latter.
                        #
                        # Ideally, *ONLY* this leading test would be required.
                        # The trailing "branch_this != branch_that" test is
                        # additionally required to support the edge case of the
                        # above PEP 586-compliant logic injecting new duplicate
                        # child hints (e.g., "Literal[2]") into this union.
                        # Generally speaking, unions *NEVER* contain duplicate
                        # child hints. Why? Because both PEP 484- and
                        # 604-compliant unions implicitly deduplicate duplicate
                        # child hints at union instantiation time: e.g.,
                        #     >>> int | int
                        #     <class 'int'>
                        branch_this_index != branch_that_index and
                        branch_this != branch_that and
                        # Only discard strict subhints. For example, list[Any]
                        # and list[int] are mutual subhints but unequal, so
                        # discarding both would leave this union empty.
                        branch_this.is_subhint(branch_that) and
                        not branch_that.is_subhint(branch_this)
                    ):
                        # Then this outer child hint is *NOT* subhint-unique. In
                        # this case, avoid appending this outer child hint to
                        # this list and instead silently continue to the next
                        # child hint.
                        # print(f'Ignoring {branch_this} [{branch_this_index}] duplicating...')
                        # print(f'{branch_that} [{branch_that_index}]!')
                        break
                    # Else, either:
                    # * The outer child hint being visited is the same as the
                    #   inner child hint being visited *OR*...
                    # * This outer child hint is *NOT* a subhint of this inner
                    #   child hint.
                    #
                    # In either case, this iteration has yielded insufficient
                    # data to decide this outer child hint is subhint-unique. In
                    # this case, proceed to the next inner child hint.

                    # Increment the 0-based index of the child hint subscripting
                    # this union currently being visited by this inner loop.
                    branch_that_index += 1
                # Else, the nested "for" loop above did *NOT* trigger the
                # "break" statement for this outer child hint, which must thus
                # be subhint-unique. Append this outer child hint to this list.
                else:
                    # Distinct low-level hints (e.g., typing.List[int] and
                    # list[int]) can still have equal wrappers. Keep only the
                    # first surviving wrapper so a singleton hashes as itself.
                    if branch_this not in branches_unique:
                        branches_unique.append(branch_this)  # type: ignore[arg-type]

                # ..................{ NEXT                   }..................
                # Increment the 0-based index of the child hint subscripting
                # this union currently being visited by this outer "while" loop.
                branch_this_index += 1

        # ..................{ RETURN                         }..................
        # Assert that this union is subscripted by at least one subhint-unique
        # child hint (as a crude sanity check). By definition, *ALL* unions
        # *MUST* satisfy this basic constraint.
        assert len(branches_unique) >= 1, (
            f'PEP 484 or 604 union type hint wrapper '
            f'{repr(self)} subscripted by no subhint-unique child type hints.'
        )

        # Return a tuple coerced from this list.
        return tuple(branches_unique)


    @property  # type: ignore
    @property_cached
    def _branches_unique_frozenset_or_hint_child(self) -> (
        Union[TypeHint, FrozenSetTypeHints]):
        '''
        Frozen set of all **subhint-unique branches** (i.e., high-level type
        hint wrappers encapsulating all low-level **subhint-unique child hints**
        (i.e., child hints that are *not* subhints of any other child hint)
        subscripting this union) of this type hint wrapper.

        This property returns a non-collection in the common edge case in which
        this union contains only one subhint-unique branch, as doing so both
        simplifies and optimizes downstream methods accessing this property.
        Critically, this implies that:

        * If this union is subscripted by the :pep:`484`-compliant
          :obj:`typing.Any` singleton, this property trivially returns
          :obj:`typing.Any` regardless of what other child hints subscript this
          union.
        * If this union is unsubscripted, this union is implicitly subscripted
          by :obj:`typing.Any` under :pep:`484` conventions. This property
          pretends this union was explicitly subscripted by :obj:`typing.Any` by
          trivially returning :obj:`typing.Any`.

        Returns
        -------
        Union[TypeHint, frozenset[TypeHint, ...]]
            Either:

            * If this union is subscripted by only a single subhint-unique child
              hint, that child hint. Doing so ensures that unions subscripted by
              two or more child hints only one of which is subhint-unique (e.g.,
              ``bool | int``) preserves equality-hash consistency with that
              subhint-unique child hint itself (e.g., ``int``) by ensuring that
              that union and child hint both compare equal to *and* share the
              same hash with one another.
            * If this union is subscripted by two or more subhint-unique child
              hints, the frozen set of those child hints.
        '''

        # Low-level hashable object encapsulated by this high-level wrapper to
        # be hashed below as the hash for this wrapper, defined as either...
        wrapper_hashable = (
            # If this union is subscripted by only a single subhint-unique child
            # hint, that hint. Doing so ensures that unions subscripted by two
            # or more child hints (only one of which is subhint-unique) and that
            # subhint-unique child hint itself (e.g., "bool | int" and "int"),
            # which compare equal, also share the same hash.
            self._branches_unique[0]
            if len(self._branches_unique) == 1 else
            # Else, this union is subscripted by two or more subhint-unique
            # child hints. In this case, the hashable frozenset coerced from
            # this unhashable list.
            #
            # Note that a frozenset rather than tuple is intentionally selected.
            # Whereas the latter erroneously treats the order of child hints
            # subscripting a union to be significant, the former correctly
            # ignores that order. Union membership is order-invariant. Sets, yo!
            frozenset(self._branches_unique)
        )

        # Return this hashable.
        return wrapper_hashable

    # ..................{ PRIVATE ~ factories                }..................
    def _make_hash(self) -> int:

        # Hash this union by the hashable collection of all subhint-unique
        # branches (i.e., child hints) subscripting this union.
        return hash(self._branches_unique_frozenset_or_hint_child)

    # ..................{ PRIVATE ~ testers                  }..................
    def _is_equal(self, other: TypeHint) -> bool:

        # Avoid circular import dependencies.
        from beartype.door._cls.doorsubbed import SubscriptedTypeHint
        from beartype.door._cls.doorunsubbed import UnsubscriptedTypeHint
        from beartype.door._cls.pep.pep484.doorpep484any import AnyTypeHint

        # If that other hint is the PEP 484-compliant "typing.Any" catch-all,
        # intentionally avoid performing the boolean syllogism below. Instead,
        # reduce to returning the equality of these two hints with the order
        # reversed. See our superclass method commentary for further details.
        if isinstance(other, AnyTypeHint):
            return other == self
        # Else, that other hint is *NOT* "typing.Any".
        #
        # If that other hint is also a union, again avoid performing the boolean
        # syllogism below. Instead, reduce to returning true if and only if
        # these two unions are subscripted by the same subhint-unique branches
        # (i.e., child hints). If the problematic "typing.Any" catch-all did
        # *NOT* exist, the optimal implementation would simply be the default
        # TypeHint._is_equal() implementation performed below as a fallback:
        #     return (
        #         self.is_subhint(other) and
        #         other.is_subhint(self)
        #     )
        #
        # That default implementation has the advantage of correctly comparing
        # *SEMANTIC* equality between a union and an arbitrary hint. Although
        # useful, that implementation also suffers a fatal flaw. Due to the
        # existence of "Any", guaranteeing consistency between union equality
        # (i.e., UnionTypeHint.__eq__() dunder method) and union hashability
        # (i.e., TypeHint.__hash__() dunder method) is effectively infeasible
        # under that default implementation. Why? Because, under that default
        # implementation,  the example unions "Any | int" and "str | int" would
        # compare equal while having unequal hashes, thus violating
        # equality-hash consistency.
        #
        # The only sane alternative is to compare subhint-unique child hints,
        # which is also unsurprisingly what the _make_hash() method defined below
        # underlying the sibling __hash__() dunder method does.
        elif isinstance(other, UnionTypeHint):
            return (
                self._branches_unique_frozenset_or_hint_child ==
                other._branches_unique_frozenset_or_hint_child
            )
        # Compare the representation used for hashing. Mutual subhint tests
        # alone can equate a multi-branch union with list or list[Any].
        elif isinstance(other, (SubscriptedTypeHint, UnsubscriptedTypeHint)):
            # Only a matching branch can survive as this single hint. Avoid
            # comparing unrelated branches whose subtyping may be undecidable.
            return (
                other in self._branches and
                self._branches_unique_frozenset_or_hint_child == other
            )
        # Else, that other hint is neither "Any" *NOR* a union.
        #
        # If this union is subscripted by "Any", intentionally avoid performing
        # the boolean syllogism below. Instead, reduce to returning the equality
        # of "Any" with that other hint (i.e., false unless that other hint is
        # also "Any"). See our superclass method commentary for further details.
        elif isinstance(
            self._branches_unique_frozenset_or_hint_child, AnyTypeHint):
            # print('Here!')
            return self._branches_unique_frozenset_or_hint_child == other
        # Else, this union is *NOT* subscripted by "Any".
        # print(f'_branches_unique: {self._branches_unique}')

        # Fallback to the boolean syllogism performed by our superclass method.
        return self.is_subhint(other) and other.is_subhint(self)


    def _is_subhint(self, other: TypeHint) -> bool:

        # If that other passed hint is itself a union...
        if isinstance(other, UnionTypeHint):
            # print(f'[parent] Comparing {self} <= {other}...')

            # For each subhint-unique child hint subscripting this union...
            #
            # Note that this iteration exhibits O(n**2) time complexity. While
            # non-ideal, this is also unavoidable. Thankfully, since most
            # real-world unions are subscripted by only a small number of child
            # hints, this is also mostly ignorable in practice.
            for this_branch in self._branches_unique:
                # For each other subhint-unique child hint subscripting that
                # other union...
                for that_branch in other._branches_unique:
                    # print(f'[child] Comparing {this_branch} <= {that_branch}...')

                    # If this child hint is a subhint of that other child
                    # hint, this child hint is a subhint of that other union as
                    # a whole. In this case, halt iterating the other child
                    # hints subscripting that other union and continue to the
                    # next child hint of this union.
                    if this_branch.is_subhint(that_branch):
                        break
                    # Else, this child hint is *NOT* a subhint of that other
                    # child hint, implying this union might *NOT* be a suhbint
                    # of that other union. Continue to the next other child
                    # hint subscripting that other union to decide.
                # If the inner "for" loop above did *NOT* break, then this child
                # hint is *NOT* a subhint of some other child subscripting that
                # other union, implying that this union *CANNOT* be a subhint of
                # that other union as a whole. In this case, return false.
                else:
                    return False
        # Else, that other hint is *NOT* a union. In this case...
        #
        # Note that this is a common edge case. Examples include:
        # * "TypeHint(Union[...]) <= TypeHint(Any)". Although "Any" is *NOT* a
        #   union, *ALL* unions are subhints of "Any".
        # * "TypeHint(Union[A, B]) <= TypeHint(Union[A])" where "A" is the
        #   superclass of "B". Since Python reduces "Union[A]" to just "A", this
        #   is exactly equivalent to the comparison "TypeHint(Union[A, B]) <=
        #   TypeHint(A)". Although "A" is *NOT* a union, this example clearly
        #   demonstrates that a union may be a subhint of a non-union that is
        #   *NOT* "Any" -- contrary to intuition. Examples include:
        #   * "TypeHint(Union[int, bool]) <= TypeHint(Union[int])".
        else:
            # For each child hint subscripting this union...
            for this_branch in self._branches:
                # If this child hint is *NOT* a subhint of that other hint,
                # this union *CANNOT* be a subhint of that other hint. In this
                # case, return false.
                if not this_branch.is_subhint(other):
                    return False
                # Else, this child hint is a subhint of that other hint,
                # implying this union *COULD* be a subhint of that other hint.
                # Continue to the next child hint to decide.

        # Return true as a fallback.
        return True


    def _is_subhint_branch(self, branch: TypeHint) -> bool:  # pragma: no cover
        raise NotImplementedError(
            'UnionTypeHint._is_subhint_branch() unsupported.')
