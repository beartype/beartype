#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Beartype **Decidedly Object-Oriented Runtime-checking (DOOR) typed dictionary
classes** (i.e., :class:`beartype.door.TypeHint` subclasses implementing support
for :pep:`589`-compliant typed dictionaries).

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ IMPORTS                            }....................
from beartype.door._cls.doorabc import TypeHint
from beartype.door._cls.doorunsubbed import UnsubscriptedTypeHint
from beartype.roar import BeartypeException
from beartype._data.hint.sign.datahintsigns import (
    HintSignAnnotated,
    HintSignNotRequired,
    HintSignReadOnly,
    HintSignRequired,
    HintSignTypedDict,
)
from beartype._data.hint.sign.datahintsignset import HINT_SIGNS_UNION
from beartype._data.typing.datatypingport import Hint
from beartype._util.api.standard.utiltyping import get_typing_attrs
from beartype._util.cache.func.utilcacheproperty import (
    get_property_var_name,
    property_cached,
)
from beartype._util.hint.pep.proposal.pep484585.generic.pep484585gentest import (
    is_hint_pep484585_generic_user)
from beartype._util.hint.pep.proposal.pep589 import is_hint_pep589
from beartype._util.hint.pep.proposal.pep593 import get_hint_pep593_metadata
from beartype._util.hint.pep.proposal.pep749.pep649749annotate import (
    get_hintable_pep649749_annotations)
from beartype._util.hint.pep.utilpepget import (
    get_hint_pep_childs,
    get_hint_pep_origin_type_or_none,
    get_hint_pep_typeargs_packed,
)
from beartype._util.hint.pep.utilpepsign import get_hint_pep_sign_or_none
from collections.abc import Mapping
from contextlib import suppress
from typing import Annotated, Any, NamedTuple, TypeVar

# ....................{ PRIVATE ~ classes                  }....................
class _TypedDictField(NamedTuple):
    '''
    Value hint and effective qualifiers of one typed dictionary field.
    '''

    value: TypeHint
    is_required: bool
    is_readonly: bool
    references: tuple[Hint, ...] = ()
    is_deferred: bool = False
    is_subscripted: bool = False

    def is_equal(self, other: '_TypedDictField') -> bool:
        return (self.is_required == other.is_required and
                self.is_readonly == other.is_readonly and
                (self.value is other.value or self.value == other.value))


    def is_subhint(
        self, other: '_TypedDictField', is_unsubscripted: bool = False,
    ) -> bool:
        '''
        True only if this field permits all operations allowed by that field.
        '''

        # Required keys must remain present. Writing and deleting a key
        # additionally require mutability and identical presence guarantees.
        if other.is_required and not self.is_required:
            return False
        if not other.is_readonly and (
            self.is_readonly or self.is_required != other.is_required):
            return False

        if self.value is other.value:
            return True
        try:
            # Every field value, including None, can be read as an object.
            if other.is_readonly:
                if _accepts_type(object, other.value):
                    return True
                if is_unsubscripted:
                    # Compare each branch against an unsubscripted target
                    # without triggering union branch deduplication.
                    return (
                        bool(self.value._branches) and
                        all(
                            any(left <= right for right in other.value._branches)
                            for left in self.value._branches))
                return self.value <= other.value
            # Writes require compatibility in both directions, including
            # "Any" nested in otherwise invariant values.
            return self.value <= other.value and other.value <= self.value
        except TypeError:
            # Non-runtime-checkable protocols prohibit subclass checks even
            # inside equivalent hints (e.g., list[P] and typing.List[P]).
            return False if is_unsubscripted else self.value == other.value


    def is_recursive(self, parent: 'TypedDictTypeHint') -> bool:
        '''
        True if this field could lead back to its declaring typed dictionary.
        '''

        # Follow references by identity. Even hashing a value wrapper could
        # start comparing branches of a union and cache a partial result.
        pending = list(self.references)
        seen = set()
        while pending:
            hint = pending.pop()
            if hint is parent.hint:
                return True
            if id(hint) in seen:
                continue
            seen.add(id(hint))
            child = TypeHint(hint)
            if isinstance(child, TypedDictTypeHint) and child._fields:
                for field in child._fields.values():
                    if field:
                        pending.extend(field.references)
        return False


# ....................{ SUBCLASSES                         }....................
class TypedDictTypeHint(TypeHint):
    '''
    **Typed dictionary wrapper** comparing open :pep:`589`-compliant typed
    dictionaries by their fields, including :pep:`655`-compliant required and
    non-required fields and :pep:`705`-compliant read-only fields.

    Structural comparisons requiring generic substitution, evaluation of
    free parameters or deferred :pep:`695` bounds, :pep:`728`-specific
    constraints, recursive fields or resolution of forward references are
    unsupported. Nested or unsubstituted :pep:`695` generic fields are
    therefore kept opaque except for identical hints, equivalent aliases, and
    read-only unsubscripted targets, conservatively returning :data:`False`
    for other distinct declarations.
    '''

    __slots__ = (get_property_var_name('_fields'),)

    # ..................{ PRIVATE ~ properties               }..................
    @property
    def _is_args_ignorable(self) -> bool:
        # Even an empty typed dictionary imposes constraints beyond "dict".
        return False


    @property  # type: ignore
    @property_cached
    def _fields(self) -> dict[str, _TypedDictField | None] | None:
        '''
        Fields of this typed dictionary or :data:`None` if unsupported. A
        field mapped to :data:`None` has an unsupported value hint.
        '''

        # Neither generic substitutions nor PEP 728 constraints can safely be
        # ignored when comparing the declared fields of two typed dictionaries.
        if self._hint_sign is not HintSignTypedDict or not _is_open(self._hint):
            return None

        # "__total__" applies only to fields declared by this class. Inherited
        # fields keep their original requiredness. Preserve forward references
        # to avoid evaluating arbitrary strings during comparison or hashing.
        try:
            annotations = get_hintable_pep649749_annotations(self._hint)
        except BeartypeException:
            return None

        required_keys = self._hint.__required_keys__
        return {
            name: _make_field(hint, name in required_keys)
            for name, hint in annotations.items()
        }

    # ..................{ PRIVATE ~ factories                }..................
    def _make_origin_type(self) -> type:
        # Typed dictionaries instantiate plain dictionaries. TypedDict classes
        # themselves prohibit subclass checks.
        return dict


    def _make_hash(self) -> int:
        fields = self._fields
        if fields is None:
            # A generic alias can contain unhashable Annotated metadata.
            return hash(get_hint_pep_origin_type_or_none(
                self._hint, is_self_fallback=True))

        # Hash the shared shape, independent of declaration order. Optional
        # read-only fields can be equivalent to undeclared keys. Hashing field
        # values would also recurse on self-referential typed dictionaries.
        return hash(frozenset(
            name for name, field in fields.items()
            if field is None or field.is_required or not field.is_readonly))

    # ..................{ PRIVATE ~ testers                  }..................
    def _is_equal(self, other: TypeHint) -> bool:
        if isinstance(other, TypedDictTypeHint):
            # A read-only "Any" field can subhint a concrete field and vice
            # versa. Their value wrappers still compare unequal.
            return self._compare_fields(other, is_equal=True)
        return super()._is_equal(other)


    def _is_subhint_branch(self, branch: TypeHint) -> bool:
        if isinstance(branch, TypedDictTypeHint):
            return self._compare_fields(branch, is_equal=False)

        # Open typed dictionaries can contain arbitrary additional values.
        # Check key and value targets without evaluating deferred bounds on
        # unrelated branches.
        if branch._origin_type is Mapping and branch._args:
            if any(
                getattr(param, '__infer_variance__', False)
                for param in getattr(branch._hint, '__parameters__', ())
            ):
                return False
            try:
                if (not _is_field_hint_supported(branch) or
                    len(branch._args_wrapped_tuple) != 2):
                    return False
                key, value = branch._args_wrapped_tuple
                return (_accepts_type(str, key) and
                        _accepts_type(object, value))
            except (TypeError, BeartypeException):
                return False
        return super()._is_subhint_branch(branch)


    def _compare_fields(
        self, branch: 'TypedDictTypeHint', is_equal: bool) -> bool:
        '''
        Compare fields for either equality or the subhint relation.
        '''

        if self._hint is branch._hint:
            return True

        # Equal generic aliases with unhashable arguments (e.g., Annotated
        # metadata) can be distinct objects. No substitution is needed here.
        if not isinstance(self._hint, type):
            with suppress(Exception):
                return bool(self._hint == branch._hint)
            return False

        fields = self._fields
        other_fields = branch._fields
        if fields is None or other_fields is None:
            return False

        try:
            # An open TypedDict implicitly allows optional, read-only extra
            # items of type "object".
            extra = _TypedDictField(TypeHint(object), False, True)
            names = other_fields | fields if is_equal else other_fields
            # Check every relevant field before comparing values. Even
            # Annotated metadata may compare or hash these dictionaries.
            pairs = []
            for name in names:
                field = fields.get(name, extra)
                other = other_fields.get(name, extra)
                if other is None or other.is_recursive(branch):
                    return False
                if field is None or field.is_recursive(self):
                    # Even an unknown value can satisfy an optional, read-only
                    # "object" field, just like an undeclared extra item.
                    if (is_equal or
                        (other.is_deferred and other.is_subscripted) or
                        not extra.is_subhint(other)):
                        return False
                    continue
                # A deferred bound may be needed even for equality or
                # inside a nested alias. Keep such parameters opaque.
                use_unsubscripted = False
                if (field.value is not other.value and
                    (field.is_deferred or other.is_deferred) and
                    (field.is_subscripted or other.is_subscripted)):
                    if _is_same_alias(field.value, other.value):
                        field = field._replace(value=other.value)
                    elif not is_equal and other.is_readonly:
                        if (not (other.is_deferred and other.is_subscripted) and
                            _accepts_type(object, other.value)):
                            field = field._replace(value=TypeHint(object))
                        elif (other.is_subscripted or any(
                            b._hint_sign is HintSignAnnotated
                            for b in other.value._branches)):
                            return False
                        else:
                            use_unsubscripted = True
                    else:
                        return False
                pairs.append((field, other, use_unsubscripted))

            return all(
                field.is_equal(other)
                if is_equal else
                field.is_subhint(other, use_unsubscripted)
                for field, other, use_unsubscripted in pairs)
        except (TypeError, BeartypeException):
            # Some value hints (e.g., non-runtime-checkable protocols)
            # prohibit subclass checks even between ordinary classes.
            return False

# ....................{ PRIVATE ~ factories                }....................
def _make_field(hint: Hint, is_required: bool) -> _TypedDictField | None:
    '''
    Normalize arbitrarily nested field qualifiers, preserving PEP 593 metadata.
    '''

    is_readonly = False
    has_requiredness = False
    metadata: tuple = ()
    while True:
        sign = get_hint_pep_sign_or_none(hint)
        if sign is HintSignReadOnly:
            if is_readonly:
                return None
            is_readonly = True
        elif sign is HintSignRequired or sign is HintSignNotRequired:
            if has_requiredness:
                return None
            has_requiredness = True
            is_required = sign is HintSignRequired
        elif sign is HintSignAnnotated:
            metadata = get_hint_pep593_metadata(hint) + metadata
        else:
            break
        children = get_hint_pep_childs(hint)
        if len(children) != 1:
            return None
        hint, = children

    # Wrapping an explicit free variable could evaluate a deferred bound.
    if isinstance(hint, TypeVar) or (
        not isinstance(hint, type) and bool(getattr(hint, '__parameters__', ()))):
        return None

    try:
        if metadata:
            hint = Annotated[hint, *metadata]  # pyright: ignore
        value = TypeHint(hint)
        if _is_field_hint_supported(value):
            return _describe_field(value, is_required, is_readonly)
    except (TypeError, BeartypeException):
        # Unresolved strings cannot be wrapped by TypeHint.
        pass
    return None


def _describe_field(
    value: TypeHint, is_required: bool, is_readonly: bool,
) -> _TypedDictField:
    '''
    Collect typed dictionary references and generic dependencies once.
    '''

    references = []
    is_deferred = is_subscripted = False
    pending = [value.hint]
    seen = set()
    while pending:
        hint = pending.pop()
        if id(hint) in seen:
            continue
        seen.add(id(hint))

        if is_hint_pep589(hint):
            references.append(hint)
            continue
        if isinstance(hint, TypeVar):
            # PEP 695 parameters infer variance. Reading their bounds can
            # execute arbitrary expressions, even on a different class.
            if getattr(hint, '__infer_variance__', False):
                is_deferred = True
            else:
                pending.extend(hint.__constraints__)
                if hint.__bound__ is not None:
                    pending.append(hint.__bound__)
            continue

        args = get_hint_pep_childs(hint)
        if args:
            pending.extend(args)
            sign = get_hint_pep_sign_or_none(hint)
            if sign not in HINT_SIGNS_UNION and sign is not HintSignAnnotated:
                is_subscripted = True
        if not is_hint_pep484585_generic_user(hint):
            continue

        # A concrete base can be hidden behind unrelated parameters. Visit
        # each class's own bases. Only direct bindings on the outer generic
        # are safe to skip as checking a nested alias can validate its bound.
        origin = get_hint_pep_origin_type_or_none(hint, is_self_fallback=True)
        if origin is None:
            continue
        bound = (get_hint_pep_typeargs_packed(origin)[:len(args)]
                 if hint is value.hint else ())
        for cls in origin.__mro__:
            for base in vars(cls).get('__orig_bases__', ()):
                for arg in get_hint_pep_childs(base):
                    if not any(arg is param for param in bound):
                        pending.append(arg)

    return _TypedDictField(
        value, is_required, is_readonly, tuple(references),
        is_deferred, is_subscripted)


def _accepts_type(cls: type, value: TypeHint) -> bool:
    '''
    Equivalent to ``TypeHint(cls) <= value`` without evaluating
    ``_is_args_ignorable`` on branches whose origin cannot accept ``cls``.
    '''

    for branch in value._branches:
        if branch._hint is Any:
            return True
        if isinstance(branch._origin_type, type):
            with suppress(TypeError):
                if issubclass(cls, branch._origin_type):
                    # Non-empty child arguments (e.g., Sequence[R[int]]) could
                    # trigger deferred bound validation inside
                    # _is_args_ignorable.
                    if (branch._hint_sign is not HintSignAnnotated and
                        branch._args_wrapped_tuple and
                        _describe_field(branch, False, True).is_deferred):
                        continue
                    if branch._is_args_ignorable:
                        return True
    return False


def _is_same_alias(left: TypeHint, right: TypeHint) -> bool:
    '''
    Recognize equivalent aliases (e.g., ``list[R[int]]`` and
    ``typing.List[R[int]]``) by wrapper identity without comparing or hashing
    deferred child wrappers.
    '''

    if left is right:
        return True
    if (left._hint_sign is HintSignAnnotated or
        type(left) is not type(right) or
        left._hint_sign is not right._hint_sign or
        left._origin_type is not right._origin_type or
        len(left._args) != len(right._args)):
        return False
    if left._args and (left._args[0] is ...) != (right._args[0] is ...):
        return False
    left_args = left._args_wrapped_tuple
    right_args = right._args_wrapped_tuple
    return (
        bool(left_args) and
        len(left_args) == len(right_args) and
        all(_is_same_alias(a, b) for a, b in zip(left_args, right_args)))


def _is_field_hint_supported(value: TypeHint) -> bool:
    '''
    Return false for unsupported hints nested in this field's value hint.
    '''

    # DOOR falls back to "object" for unsupported typing constructs, including
    # ForwardRef. Treating them as object would allow unsafe writes.
    if (isinstance(value, UnsubscriptedTypeHint) and
        value._origin_type is object and value.hint is not object):
        return False
    return all(
        _is_field_hint_supported(child) for child in value._args_wrapped_tuple)


def _is_open(hint: type) -> bool:
    '''
    True only if neither this typed dictionary nor a parent constrains extra
    items. Some typing_extensions versions only record the local PEP 728
    keywords on each subclass.
    '''

    pending = [hint]
    seen = set()
    while pending:
        cls = pending.pop()
        if cls in seen:
            continue
        seen.add(cls)
        if getattr(cls, '__closed__', False):
            return False
        if hasattr(cls, '__extra_items__'):
            # Older versions of typing_extensions used None for this sentinel.
            sentinels = get_typing_attrs('NoExtraItems') or (None,)
            if not any(
                cls.__extra_items__ is sentinel for sentinel in sentinels):
                return False
        pending.extend(
            base for base in getattr(cls, '__orig_bases__', ())
            if is_hint_pep589(base))
    return True
