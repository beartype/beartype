#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
**Decidedly Object-Oriented Runtime-checking (DOOR) new-type type hint classes**
(i.e., :class:`beartype.door.TypeHint` subclasses implementing support
for :pep:`484`-compliant :attr:`typing.NewType` type hints).

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ IMPORTS                            }....................
from beartype.door._cls.doorabc import TypeHint
from beartype.door._cls.doorunsubbed import UnsubscriptedTypeHint
from beartype.door._cls.pep.doorpep484604union import UnionTypeHint
from beartype.door._cls.pep.doorpep593 import AnnotatedTypeHint
from beartype.door._cls.pep.pep484.doorpep484any import AnyTypeHint
from beartype._data.typing.datatypingport import Hint
from typing import TYPE_CHECKING

# ....................{ SUBCLASSES                         }....................
class NewTypeTypeHint(UnsubscriptedTypeHint):
    '''
    **New-type type hint wrapper** (i.e., high-level object encapsulating a
    low-level :pep:`484`-compliant :attr:`typing.NewType` type hint).

    Attributes
    ----------
    _supertype_wrapper : TypeHint
        :class:`TypeHint` instance wrapping the immediate supertype encapsulated
        by this :attr:`typing.NewType` type hint (i.e., ``hint.__supertype__``).
    '''

    # ..................{ CLASS VARIABLES                    }..................
    __slots__ = (
        '_supertype_wrapper',
    )

    # Squelch false negatives from static type checkers.
    if TYPE_CHECKING:
        _supertype_wrapper: TypeHint

    # ..................{ INITIALIZERS                       }..................
    def __init__(self, hint: Hint) -> None:

        # Initialize the superclass with all passed parameters.
        super().__init__(hint)

        # Wrapper encapsulating the immediate supertype of this new type hint,
        # which may be another nested "NewType", a non-subclassable builtin
        # class (e.g., "bool", "range"), or a non-class PEP-compliant type hint
        # (e.g., "list[int]", "int | str").
        self._supertype_wrapper = TypeHint(hint.__supertype__)  # pyright: ignore

    # ..................{ PRIVATE ~ properties               }..................
    @property
    def _is_args_ignorable(self) -> bool:

        # Unconditionally return false. Although unsubscripted, a "NewType"
        # defines a distinct nominal subtype rather than an unsubscripted origin
        # class; returning false prevents other "TypeHint" subclasses (e.g.,
        # "UnsubscriptedTypeHint", "SubscriptedTypeHint") from treating
        # arbitrary types as subhints of this "NewType" via its default
        # "object" origin type.
        return False

    # ..................{ PRIVATE ~ testers                  }..................
    def _is_equal(self, other: TypeHint) -> bool:

        # If that other hint is a union, this new type is equal to that union
        # only if that union collapses to a single subhint-unique branch equal
        # to this new type (e.g., "UserId | AdminId == UserId"), preserving
        # equality-hash consistency with "UnionTypeHint._make_hash()".
        if isinstance(other, UnionTypeHint):
            return other._branches_unique_frozenset_or_hint_child == self

        # Else, this new type is equal only to itself (avoiding false equality
        # with "Annotated[Any, ...]" when this new type wraps "Any").
        return self._hint is other._hint


    def _is_subhint(self, other: TypeHint) -> bool:

        # If this new type is a subhint of any branch of that other hint (e.g.,
        # identical "NewType", transitive "NewType" supertype, "Any", or a
        # single branch matched by our supertype), return true.
        if super()._is_subhint(other):
            return True

        # If that other hint is a union (e.g., "int | str") and our immediate
        # supertype is not an "Any"-equivalent catch-all, defer to our
        # supertype against the union as a whole. This handles cases where the
        # supertype is a subhint of the union without being a subhint of any
        # single branch (e.g., "NewType('IntOrStr', int | str) <= int | str",
        # "NewType('LitTwo', Literal[1, 2]) <= Literal[1] | Literal[2]").
        if (
            isinstance(other, UnionTypeHint) and
            not _is_typehint_any(self._supertype_wrapper)
        ):
            return self._supertype_wrapper.is_subhint(other)

        # Else, this new type is not a subhint of that other hint.
        return False


    def _is_subhint_branch(self, branch: TypeHint) -> bool:

        # If this new type is identical to that branch, return true.
        if self._hint is branch._hint:
            return True

        # If that branch is another new type, this new type is a subhint of that
        # branch only if its supertype is a subhint of that branch without
        # relying on an "Any"-equivalent catch-all (which would otherwise make
        # distinct "NewType(..., Any)" hints mutual subhints).
        if isinstance(branch, NewTypeTypeHint):
            return (
                not _is_typehint_any(self._supertype_wrapper) and
                self._supertype_wrapper.is_subhint(branch)
            )

        # Else, delegate to our immediate supertype wrapper (e.g.,
        # "NewType('NewBool', bool) <= int",
        # "NewType('IntList', list[int]) <= Sequence[int]").
        return self._supertype_wrapper.is_subhint(branch)

# ....................{ PRIVATE ~ testers                  }....................
def _is_typehint_any(wrapper: TypeHint) -> bool:
    '''
    :data:`True` only if the passed :class:`TypeHint` wrapper behaves as an
    :obj:`typing.Any` catch-all (i.e., :class:`.AnyTypeHint`, an
    :class:`.AnnotatedTypeHint` wrapping one, or a :class:`.UnionTypeHint`
    that is unsubscripted or contains one).
    '''

    if isinstance(wrapper, AnyTypeHint):
        return True
    if isinstance(wrapper, AnnotatedTypeHint):
        return _is_typehint_any(wrapper._metahint_wrapper)
    if isinstance(wrapper, UnionTypeHint):
        return (
            not wrapper._branches or
            any(_is_typehint_any(branch) for branch in wrapper._branches)
        )
    return False
