#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Beartype decorator :pep:`484`- and :pep:`585`-compliant **subclass type hint**
unit tests.

This submodule unit tests the :func:`beartype.beartype` decorator and
:func:`beartype.door.is_bearable` tester against :pep:`484`-compliant
``typing.Type[...]`` and :pep:`585`-compliant ``type[...]`` hints subscripted by
generic and unsubscripted standard-library alias child hints.
'''

# ....................{ TESTS                              }....................
from pytest import mark


@mark.filterwarnings(
    'ignore::beartype.roar.BeartypeDecorHintPep585DeprecationWarning'
)
def test_decor_pep484585_subclass_generic_alias() -> None:
    '''
    Test :func:`beartype.beartype` and :func:`beartype.door.is_bearable`
    against ``type[...]`` and ``typing.Type[...]`` hints subscripted by
    :pep:`484` unsubscripted aliases (e.g., ``typing.List``), :pep:`585`
    subscripted aliases (e.g., ``list[int]``), and unions thereof.
    '''
    from collections.abc import Sequence
    from typing import (
        Dict,
        List,
        Literal,
        Type,
        Union,
    )
    from pytest import raises
    from beartype import beartype
    from beartype.door import is_bearable
    from beartype.roar import (
        BeartypeCallHintParamViolation,
        BeartypeDecorHintPep3119Exception,
    )

    class CustomList(list):
        pass

    class CustomDict(dict):
        pass

    cases = (
        (Type[List], CustomList, dict),
        (type[List], list, str),
        (Type[Dict], CustomDict, list),
        (type[list[int]], CustomList, dict),
        (Type[list[int]], list, int),
        (type[dict[str, int]], CustomDict, list),
        (type[Sequence[int]], list, int),
        (type[Union[list[int], dict[str, int]]], CustomDict, set),
        (type[list[int] | dict[str, int]], CustomList, set),
    )

    for hint, valid_cls, invalid_cls in cases:
        assert is_bearable(valid_cls, hint) is True
        assert is_bearable(invalid_cls, hint) is False

        @beartype
        def accept_subclass(cls: hint) -> type:
            return cls

        assert accept_subclass(valid_cls) is valid_cls

        with raises(BeartypeCallHintParamViolation):
            accept_subclass(invalid_cls)

    # Non-issubclassable child hints without an isinstanceable origin type
    # must continue raising BeartypeDecorHintPep3119Exception.
    with raises(BeartypeDecorHintPep3119Exception):
        @beartype
        def reject_literal_subclass(cls: type[Literal['nope']]) -> type:
            return cls
