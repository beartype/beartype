#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Unit tests for :pep:`589`-compliant typed dictionary comparisons by the
:mod:`beartype.door` API.
'''

# ....................{ TESTS                              }....................
def test_door_typed_dict() -> None:
    '''
    Test structural subhinting, equality and hashing of typed dictionaries.
    '''

    from beartype.door import TypeHint, is_subhint
    from collections.abc import Hashable, Mapping
    from typing import Any, NotRequired, Required, TypedDict

    class Media(TypedDict):
        pass

    class Movie(Media):
        year: int

    class Titled(Media, total=False):
        title: str

    class Film(Movie, Titled):
        pass

    class Record(TypedDict):
        title: NotRequired[str]
        year: Required[int]

    class Partial(TypedDict, total=False):
        year: int

    class Flag(TypedDict):
        year: bool

    # Inherited keys retain the totality of the declaring class. Independent
    # declarations with the same fields are equivalent, regardless of order.
    assert is_subhint(Film, Movie)
    assert not is_subhint(Movie, Film)
    assert is_subhint(Film, Titled)
    assert is_subhint(Movie, Movie)
    assert TypeHint(Film) == TypeHint(Record)
    assert hash(TypeHint(Film)) == hash(TypeHint(Record))
    assert TypeHint(Movie) != TypeHint(dict)
    assert TypeHint(Movie) == TypeHint(Movie | Film)
    assert is_subhint(list[Film], list[Movie])
    assert is_subhint(Record, str | Film)
    assert not is_subhint(Movie | str, Film)

    # A mutable key can be written and a non-required key can be deleted.
    assert not is_subhint(Movie, Partial)
    assert not is_subhint(Partial, Movie)
    assert not is_subhint(Flag, Movie)
    assert not is_subhint(Movie, Flag)

    # The reverse checks must never pass a TypedDict to issubclass().
    assert is_subhint(Movie, dict)
    assert is_subhint(Movie, Mapping)
    assert is_subhint(Movie, Mapping[str, object])
    assert is_subhint(Movie, Mapping[object, object])
    assert is_subhint(Movie, Mapping[Hashable, object])
    assert is_subhint(Movie, Mapping[str | int, object])
    assert is_subhint(Movie, Mapping[str, int | object])
    assert is_subhint(Movie, Mapping[str, int | Any])
    assert not is_subhint(Movie, dict[str, object])
    assert not is_subhint(Movie, Mapping[int, object])
    assert not is_subhint(Movie, Mapping[str, int])
    assert not is_subhint(dict, Movie)
    assert not is_subhint(dict[str, int], Movie)
    assert not is_subhint(object, Movie)
    assert is_subhint(Movie, Any)
    assert is_subhint(Any, Movie)

    # Distinct mappings are not interchangeable in a writable field.
    for left, right in ((Mapping[str, int], Mapping[str, str]), (Movie, Film)):
        first = TypedDict('First', {'data': left})
        second = TypedDict('Second', {'data': right})
        assert TypeHint(first) != TypeHint(second)
        assert not is_subhint(first, second)
        assert not is_subhint(second, first)


def test_door_typed_dict_any() -> None:
    '''
    Test bidirectional compatibility of writable fields containing Any.
    '''

    from beartype.door import TypeHint, is_subhint
    from typing import Any, TypedDict

    for gradual, concrete in (
        (Any, int), (list[Any], list[int]), (int | Any, int)):
        left = TypedDict('Left', {'value': gradual})
        right = TypedDict('Right', {'value': concrete})
        assert is_subhint(left, right)
        assert is_subhint(right, left)
        assert TypeHint(left) != TypeHint(right)


def test_door_typed_dict_readonly() -> None:
    '''
    Test :pep:`705`-compliant read-only fields and nested qualifiers.
    '''

    from beartype.door import TypeHint, is_subhint
    from beartype._util.api.standard.utiltyping import (
        get_typing_attrs, import_typing_attr_or_none)
    from pytest import skip
    from typing import Annotated, Any, Literal, NotRequired, Required

    ReadOnly = import_typing_attr_or_none('ReadOnly')
    if ReadOnly is None:
        skip('ReadOnly unavailable.')

    for TypedDict in get_typing_attrs('TypedDict'):
        class Empty(TypedDict):
            pass

        class Mutable(TypedDict, total=False):
            value: Required[bool]

        class Readable(TypedDict):
            value: ReadOnly[int]

        class AnyValue(TypedDict):
            value: ReadOnly[Any]

        class Writable(TypedDict):
            value: int

        class OptionalValue(TypedDict):
            value: ReadOnly[NotRequired[int]]

        class AnnotatedValue(TypedDict):
            value: NotRequired[Annotated[ReadOnly[int], 'unit']]

        class Equivalent(TypedDict, total=False):
            value: ReadOnly[Annotated[int, 'unit']]

        class OptionalObject(TypedDict):
            value: NotRequired[ReadOnly[object]]

        class Unknown(TypedDict):
            value: list['UnknownValue']

        class RequiredObject(TypedDict):
            value: ReadOnly[object]

        assert is_subhint(Mutable, Readable)
        assert not is_subhint(Readable, Mutable)
        assert not is_subhint(Readable, Writable)
        assert TypeHint(AnyValue) != TypeHint(Readable)
        assert is_subhint(Mutable, OptionalValue)
        assert not is_subhint(OptionalValue, Readable)
        assert TypeHint(AnnotatedValue) == TypeHint(Equivalent)
        assert hash(TypeHint(AnnotatedValue)) == hash(TypeHint(Equivalent))

        # Undeclared keys of an open TypedDict can have arbitrary values.
        assert not is_subhint(Empty, OptionalValue)
        assert is_subhint(Empty, OptionalObject)
        assert TypeHint(Empty) == TypeHint(OptionalObject)
        assert hash(TypeHint(Empty)) == hash(TypeHint(OptionalObject))
        assert is_subhint(Unknown, OptionalObject)
        assert not is_subhint(Unknown, OptionalValue)

        for source, target in (
            (Mutable, ReadOnly[Readable]),
            (Empty, Empty),
            (Unknown, ReadOnly[OptionalObject]),
        ):
            assert is_subhint(
                TypedDict('Source', {'item': source}),
                TypedDict('Target', {'item': target}),
            )

        assert not is_subhint(Empty, RequiredObject)
        for value in (None, str | None, Literal[None]):
            record = TypedDict('Record', {'value': value})
            assert is_subhint(record, OptionalObject)
            assert is_subhint(record, RequiredObject)
            assert not is_subhint(record, OptionalValue)


def test_door_typed_dict_protocol() -> None:
    '''
    Test equivalent wrappers around non-runtime-checkable protocols.
    '''

    from beartype.door import TypeHint, is_subhint
    from beartype._util.api.standard.utiltyping import (
        import_typing_attr_or_none)
    from typing import Annotated, Any, List, Protocol, Tuple, TypedDict

    ReadOnly = import_typing_attr_or_none('ReadOnly')

    class Reader(Protocol):
        def read(self) -> str: ...

    for left, right in (
        (Reader, Reader),
        (list[Reader], List[Reader]),
        (tuple[Reader, int], Tuple[Reader, int]),
        (Annotated[Reader, []], Annotated[Reader, []]),
    ):
        first = TypedDict('First', {'data': left})
        second = TypedDict('Second', {'data': right})
        assert TypeHint(first) == TypeHint(second)
        assert is_subhint(first, second)
        assert is_subhint(second, first)
        if ReadOnly is not None:
            view = TypedDict('View', {'data': ReadOnly[right]})
            assert is_subhint(first, view)
            assert not is_subhint(view, first)

    concrete = TypedDict('Concrete', {'data': int})
    proto = TypedDict('Proto', {'data': Reader})
    assert not is_subhint(concrete, proto)
    assert TypeHint(concrete) != TypeHint(proto)
    if ReadOnly is not None:
        dynamic = TypedDict('Dynamic', {'data': Any})
        readonly_reader = TypedDict('ReadOnlyReader', {'data': ReadOnly[Reader]})
        assert is_subhint(dynamic, readonly_reader)
        assert not is_subhint(readonly_reader, dynamic)


def test_door_typed_dict_unsupported() -> None:
    '''
    Test that unresolved and unsupported hints never degrade to "object".
    '''

    from beartype.door import TypeHint, UnsubscriptedTypeHint, is_subhint
    from beartype._util.api.standard.utiltyping import get_typing_attrs
    from collections.abc import Mapping
    from typing import Annotated, Generic, Never, NewType, TypedDict, TypeVar

    class Open(TypedDict):
        value: object

    class Unresolved(TypedDict):
        value: 'UnknownValue'

    class Extra(Open):
        child: list['Unknown']

    class Bottom(TypedDict):
        value: Never

    Opaque = NewType('Opaque', Never)

    class Alias(TypedDict):
        value: Opaque

    T = TypeVar('T')

    class GenericRecord(TypedDict, Generic[T]):
        value: T

    for factory in get_typing_attrs('TypedDict'):
        assert isinstance(TypeHint(factory), UnsubscriptedTypeHint)

    assert is_subhint(Unresolved, Unresolved)
    assert not is_subhint(Unresolved, Open)
    assert not is_subhint(Open, Unresolved)
    assert TypeHint(Unresolved) != TypeHint(Open)
    assert TypeHint(Unresolved) in {TypeHint(Unresolved)}
    assert is_subhint(Extra, Open)
    assert not is_subhint(Bottom, Open)
    assert not is_subhint(Open, Bottom)
    assert not is_subhint(Open, Alias)
    assert not is_subhint(Open, Mapping[str, Never])
    assert not is_subhint(Open, Mapping[str, 'UnknownValue'])
    assert is_subhint(GenericRecord[int], GenericRecord[int])
    assert not is_subhint(GenericRecord[int], GenericRecord[str])
    assert not is_subhint(Open, GenericRecord)
    free = TypedDict('Free', {'value': list[T]})
    assert is_subhint(free, free)
    assert not is_subhint(free, TypedDict('Ints', {'value': list[int]}))

    # Unhashable metadata prevents the usual identity-based cache hit.
    first = GenericRecord[Annotated[int, []]]
    second = GenericRecord[Annotated[int, []]]
    assert is_subhint(first, second)
    assert TypeHint(first) == TypeHint(second)
    assert hash(TypeHint(first)) == hash(TypeHint(second))


def test_door_typed_dict_pep728() -> None:
    '''
    Test that :pep:`728` constraints are not silently discarded.
    '''

    import typing
    from beartype.door import is_subhint
    from pytest import importorskip, skip

    provider = typing
    if not hasattr(provider, 'NoExtraItems'):
        provider = importorskip('typing_extensions')
        if not hasattr(provider, 'NoExtraItems'):
            skip('PEP 728 unavailable.')
    TypedDict = provider.TypedDict

    class Open(TypedDict):
        pass

    class Closed(TypedDict, closed=True):
        pass

    class Strings(TypedDict, extra_items=str):
        pass

    class ClosedChild(Closed):
        pass

    class StringsChild(Strings):
        pass

    class StringsGrandchild(StringsChild):
        pass

    assert is_subhint(Closed, Closed)
    assert not is_subhint(Open, Closed)
    assert not is_subhint(Open, Strings)
    assert not is_subhint(Open, ClosedChild)
    assert not is_subhint(Open, StringsGrandchild)


def test_door_typed_dict_recursion() -> None:
    '''
    Test that recursive fields are handled locally and conservatively.
    '''

    from beartype.door import TypeHint, is_subhint
    from beartype._util.api.standard.utiltyping import (
        import_typing_attr_or_none)
    from pytest import skip
    from typing import TypedDict

    ReadOnly = import_typing_attr_or_none('ReadOnly')
    if ReadOnly is None:
        skip('ReadOnly unavailable.')

    class Named(TypedDict):
        name: str

    # Build two mutually recursive graphs without string annotations.
    nodes = [TypedDict('Node', {'children': object, 'name': str})
             for _ in range(3)]
    views = [TypedDict('View', {'children': object}) for _ in range(3)]
    for index in range(3):
        child = (index + 1) % 3
        nodes[index].__annotations__['children'] = ReadOnly[
            list[nodes[child]] | list[views[child]]]
        views[index].__annotations__['children'] = ReadOnly[
            list[views[child]] | list[Named]]

    links = TypeHint(list[nodes[1]] | list[views[1]])
    box = TypeHint(list[links.hint])
    for index in (0, 1, 2, 0):
        assert is_subhint(nodes[index], nodes[index])
        assert is_subhint(nodes[index], Named)
        assert not is_subhint(nodes[index], views[index])
        assert TypeHint(nodes[index]) != TypeHint(views[index])
        assert links in box


def test_door_typed_dict_recursive_metadata() -> None:
    '''
    Test that metadata cannot trigger a partial comparison of recursive hints.
    '''

    from beartype.door import TypeHint
    from typing import Annotated, TypedDict

    class Metadata:
        def __eq__(self, other: object) -> bool:
            return links in box

    class First(TypedDict):
        value: Annotated[int, Metadata()]
        child: object

    class Second(TypedDict):
        value: Annotated[int, Metadata()]
        child: object

    First.__annotations__['child'] = list[First]
    Second.__annotations__['child'] = list[Second]
    links = TypeHint(list[First] | list[Second])
    box = TypeHint(list[links.hint])
    assert TypeHint(First) != TypeHint(Second)
    assert links in box


def test_door_typed_dict_recursive_generic() -> None:
    '''
    Test recursive fields hidden in the bases of generic subclasses.
    '''

    from beartype.door import TypeHint, is_subhint
    from collections.abc import Callable
    from typing import Generic, TypedDict, TypeVar

    T = TypeVar('T')

    class Box(Generic[T]):
        pass

    for base, is_generic in ((list, False), (Box, False), (list, True)):
        class First(TypedDict):
            item: object

        class Second(TypedDict):
            item: object

        class Items(base[First]):
            pass

        class Leaf(Items):
            pass

        class Middle(Items, Generic[T]):
            pass

        # The reference to First only appears in an original base, even
        # when the subclass adds unrelated parameters of its own.
        child = Middle[int] if is_generic else Leaf
        links = child | base[Second]
        First.__annotations__['item'] = links
        Second.__annotations__['item'] = child | int
        assert not is_subhint(First, Second)
        assert TypeHint(First) != TypeHint(Second)
        assert TypeHint(links) in {TypeHint(links)}

    class Left(TypedDict):
        callback: object

    class Right(TypedDict):
        callback: object

    class Lefts(list[Left]):
        pass

    class MoreLefts(Lefts, Generic[T]):
        pass

    Left.__annotations__['callback'] = Callable[[list[Right]], None]
    Right.__annotations__['callback'] = Callable[[MoreLefts[int]], None]
    assert not is_subhint(Left, Right)


def test_door_typed_dict_matching_recursive_bases() -> None:
    '''
    Test matching recursive bases before any field metadata is compared.
    '''

    from beartype.door import TypeHint, is_subhint
    from beartype._util.api.standard.utiltyping import (
        import_typing_attr_or_none)
    from typing import Annotated, TypedDict

    class First(TypedDict):
        child: object

    class Children(list[First]):
        pass

    class Other(TypedDict):
        child: Children

    First.__annotations__['child'] = Children
    assert not is_subhint(First, Other)
    assert TypeHint(First) != TypeHint(Other)

    ReadOnly = import_typing_attr_or_none('ReadOnly')
    if ReadOnly is not None:
        view = TypedDict('View', {'child': ReadOnly[list[First]]})
        assert is_subhint(Other, view)
        assert not is_subhint(First, view)
        for target in (object, int | object):
            view = TypedDict('View', {'child': ReadOnly[target]})
            assert not is_subhint(First, view)

    calls = []

    class Metadata:
        def __eq__(self, other: object) -> bool:
            calls.append(other)
            return is_subhint(Records, list[Right])

    class Left(TypedDict):
        name: Annotated[str, Metadata()]
        child: object

    class Records(list[Left]):
        pass

    class Right(TypedDict):
        name: Annotated[str, Metadata()]
        child: Records

    Left.__annotations__['child'] = Records
    assert not is_subhint(Left, Right)
    assert not calls


def test_door_typed_dict_generic_bounds() -> None:
    '''
    Test hidden cycles through type variable bounds and constraints.
    '''

    from beartype.door import TypeHint, is_subhint
    from beartype._util.api.standard.utiltyping import (
        import_typing_attr_or_none)
    from collections.abc import Callable
    from typing import Annotated, Generic, TypedDict, TypeVar

    class First(TypedDict):
        x: object

    class Second(TypedDict):
        x: list[int | str]

    T = TypeVar('T', bound=First)

    class Rows(list[T]):
        pass

    class Wrapped(list[Rows | list[Second]]):
        pass

    First.__annotations__['x'] = Wrapped
    assert not is_subhint(First, Second)
    assert not is_subhint(First, Second)

    calls = []

    class Metadata:
        def __eq__(self, other: object) -> bool:
            calls.append(other)
            return True

    class Left(TypedDict):
        label: Annotated[int, Metadata()]
        x: object

    class Right(TypedDict):
        label: Annotated[int, Metadata()]
        x: list[int | str]

    U = TypeVar('U', Left, Right)

    class Choices(list[U]):
        pass

    Left.__annotations__['x'] = Choices | None
    assert TypeHint(Left) != TypeHint(Right)
    assert not calls

    ReadOnly = import_typing_attr_or_none('ReadOnly')
    if ReadOnly is not None:
        A = TypedDict('A', {'callback': object})
        B = TypedDict('B', {'callback': object})
        V = TypeVar('V', bound=A | B | int | str)

        class Box(Generic[V]):
            pass

        A.__annotations__['callback'] = ReadOnly[Callable[[Box | None], None]]
        B.__annotations__['callback'] = ReadOnly[Callable[[Box[int | str]], None]]
        assert not is_subhint(A, B)


def test_door_typed_dict_generic_values() -> None:
    '''
    Test ordinary generic values and non-generic classes with original bases.
    '''

    from beartype.door import TypeHint, is_subhint
    from beartype._util.api.standard.utiltyping import (
        import_typing_attr_or_none)
    from typing import (
        Any, Generic, IO, List, NamedTuple, NewType, NotRequired, TypedDict,
        TypeVar)

    class Point(NamedTuple):
        x: int

    class Numbers(list[int]):
        pass

    T = TypeVar('T')

    class Box(Generic[T]):
        pass

    class SubBox(Box[T]):
        pass

    class Items(list[T]):
        pass

    class Pairs(list[tuple[T, T]]):
        pass

    class Groups(dict[str, list[T]]):
        pass

    class Integers(Box[int]):
        pass

    class Both(Integers, Numbers):
        pass

    for hint in (IO | IO[str], Box | Box[int], Items | list[int],
                 Pairs[int] | list[tuple[int, int]]):
        first = TypedDict('First', {'item': hint})
        second = TypedDict('Second', {'item': hint})
        assert TypeHint(first) == TypeHint(second)
        assert is_subhint(first, second)

    for hint in (Point, IO, Box, Items):
        first = TypedDict('First', {'item': list[hint]})
        second = TypedDict('Second', {'item': List[hint]})
        assert TypeHint(first) == TypeHint(second)
        assert is_subhint(first, second)
        assert is_subhint(first, TypedDict('Dynamic', {'item': Any}))

    ReadOnly = import_typing_attr_or_none('ReadOnly')
    if ReadOnly is None:
        return

    any_object = TypedDict('AnyObject', {'item': ReadOnly[object]})
    any_union = TypedDict('AnyUnion', {'item': ReadOnly[int | object]})
    assert TypeHint(any_object) == TypeHint(any_union)
    optional = TypedDict('Optional', {'item': NotRequired[ReadOnly[object]]})
    assert TypeHint(optional) == TypeHint(TypedDict('Empty', {}))
    for hint, target in (
        (Point, tuple),
        (NewType('Alias', Numbers), Numbers),
        (IO, IO | None),
        (Box[int], Box),
        (SubBox, Box),
        (Items, list),
        (Pairs[int], list),
        (Groups[int], dict),
        (IO | IO[str], IO),
        (Pairs[int], list[tuple]),
        (Groups[int], dict[str, list]),
        (Both | list[str], object),
    ):
        record = TypedDict('Record', {'item': hint})
        view = TypedDict('View', {'item': ReadOnly[target]})
        assert is_subhint(record, view)
        assert is_subhint(record, any_object)
        assert is_subhint(record, any_union)
        assert is_subhint(record, optional)


def test_door_typed_dict_pep695_deferred() -> None:
    '''
    Test :pep:`695` generics without evaluating deferred type-parameter bounds.
    '''

    import sys
    from pytest import skip

    if sys.version_info < (3, 12):
        skip('PEP 695 requires Python 3.12+.')

    from beartype.door import TypeHint, is_subhint
    from beartype._util.api.standard.utiltyping import (
        import_typing_attr_or_none)
    from collections.abc import Callable, Mapping, Sequence
    from typing import Annotated, Any, List, NotRequired, Optional, TypedDict

    ReadOnly = import_typing_attr_or_none('ReadOnly')
    calls: list[bool] = []
    probe_calls: list[bool] = []

    def canary() -> type:
        calls.append(True)
        return int

    class Metadata:
        def __eq__(self, other: object) -> bool:
            probe_calls.append(True)
            return True

    namespace: dict[str, object] = {
        'Annotated': Annotated,
        'Any': Any,
        'Callable': Callable,
        'List': List,
        'Mapping': Mapping,
        'Metadata': Metadata,
        'NotRequired': NotRequired,
        'Optional': Optional,
        'ReadOnly': ReadOnly,
        'Sequence': Sequence,
        'TypeHint': TypeHint,
        'TypedDict': TypedDict,
        'canary': canary,
        'is_subhint': is_subhint,
    }
    exec(
        '''
class R[T: canary()](list[T]):
    pass

class Fwd[T: UndefinedForwardBound](list[T]):
    pass

class A1(TypedDict):
    x: object
class B1(TypedDict):
    x: list[int | str]
class Rows1[V: A1](list[V]):
    pass
class Wrap1(list[Rows1 | list[B1]]):
    pass
A1.__annotations__['x'] = Wrap1
assert not is_subhint(A1, B1)
assert not is_subhint(A1, B1)

class A2(TypedDict):
    m: Annotated[int, Metadata()]
    x: object
class B2(TypedDict):
    m: Annotated[int, Metadata()]
    x: list[int | str]
class Rows2[V: A2 | B2](list[V]):
    pass
A2.__annotations__['x'] = Optional[Rows2]
assert TypeHint(A2) != TypeHint(B2)
assert TypeHint(A2) != TypeHint(B2)
assert not is_subhint(A2, B2)

class WrapFwd(list[Fwd | list[str]]):
    pass
assert not is_subhint(
    TypedDict('WF1', {'x': WrapFwd}),
    TypedDict('WF2', {'x': list[int | bytes]}),
)
assert (
    TypeHint(TypedDict('OF1', {'x': Optional[Fwd]})) !=
    TypeHint(TypedDict('OF2', {'x': list[int]}))
)

# Equivalent aliases wrapping specialized PEP 695 generics compare equal
# without triggering bound evaluation.
for left, right in (
    (list[R], List[R]),
    (list[R[int]], List[R[int]]),
    (list[list[R[int]]], List[List[R[int]]]),
):
    first = TypedDict('First', {'x': left})
    second = TypedDict('Second', {'x': right})
    assert TypeHint(first) == TypeHint(second)
    assert is_subhint(first, second)
    assert is_subhint(second, first)

# A single Any parameter and an ellipsis can yield identical child wrappers.
unary = TypedDict('Unary', {'x': Callable[[Any], R[int]]})
variadic = TypedDict('Variadic', {'x': Callable[..., R[int]]})
assert TypeHint(unary) != TypeHint(variadic)

# Mapping targets never evaluate deferred bounds on unrelated branches.
plain = TypedDict('Plain', {'x': int})
assert not is_subhint(plain, Mapping[str, list[R[int]]])
assert is_subhint(plain, Mapping[str, list[R[int]] | object])
assert not is_subhint(plain, Mapping[list[R[int]], object])
assert not is_subhint(plain, Mapping[Sequence[R[int]], object])
assert not is_subhint(plain, Mapping[str, R.__type_params__[0]])

if ReadOnly is not None:
    class A3(TypedDict):
        x: object
    class B3(TypedDict):
        x: object
    class Box3[V: A3 | B3 | int | str]:
        pass
    A3.__annotations__['x'] = ReadOnly[Callable[[Optional[Box3]], None]]
    B3.__annotations__['x'] = ReadOnly[Callable[[Box3[int | str]], None]]
    assert not is_subhint(A3, B3)
    assert not is_subhint(A3, B3)

    class BoxFwd[V: UndefinedForwardBound]:
        pass
    assert not is_subhint(
        TypedDict('CF1', {'x': ReadOnly[Callable[[Optional[BoxFwd]], None]]}),
        TypedDict('CF2', {'x': ReadOnly[Callable[[BoxFwd[int]], None]]}),
    )

    # Unsupported and missing fields must not evaluate deferred bounds on the
    # target when testing optional read-only object acceptance.
    missing = TypedDict('Missing', {'x': 'UnknownType'})
    empty = TypedDict('Empty', {})
    opt_nested = TypedDict('OptNested', {'x': NotRequired[ReadOnly[list[R[int]]]]})
    opt_nested_obj = TypedDict(
        'OptNestedObj', {'x': NotRequired[ReadOnly[list[R[int]] | object]]})
    opt_unsub_obj = TypedDict(
        'OptUnsubObj', {'x': NotRequired[ReadOnly[R | object]]})
    assert not is_subhint(missing, opt_nested)
    assert not is_subhint(missing, opt_nested_obj)
    assert not is_subhint(empty, opt_nested_obj)
    assert TypeHint(empty) == TypeHint(opt_unsub_obj)
    assert is_subhint(missing, opt_unsub_obj)
    assert is_subhint(TypedDict('Nested', {'x': list[R[int]]}), opt_unsub_obj)

    # Read-only unsubscripted targets and direct specialized outer generics
    # succeed without evaluating deferred bounds.
    for left, target in (
        (R, list),
        (R[int], R),
        (R[int], R | None),
        (R[bool], list[int]),
        (list[R], list),
        (list[R], list | None),
        (list[R[int]], list),
        (list[R[int]], list | None),
        (R | list[int], list),
        (R | list[int], list | None),
        (list[R[int]], List[R[int]]),
    ):
        assert is_subhint(
            TypedDict('L', {'x': left}),
            TypedDict('RTarget', {'x': ReadOnly[target]}),
        ), (left, target)

    # A read-only target must accept every source branch. Comparisons
    # requiring generic substitution remain unsupported.
    for left, target in (
        (list[R[int]] | int, list),
        (list[R[int]], dict | None),
        (R, list[int]),
        (list[R[bool]], list[list[int]]),
    ):
        assert not is_subhint(
            TypedDict('L', {'x': left}),
            TypedDict('RTarget', {'x': ReadOnly[target]}),
        ), (left, target)
''',
        namespace,
    )
    assert not calls
    assert not probe_calls
