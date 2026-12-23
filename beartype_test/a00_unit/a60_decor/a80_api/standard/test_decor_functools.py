#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Beartype decorator :mod:`functools`-specific unit tests.

This submodule unit tests the :func:`beartype.beartype` decorator with respect
the standard :mod:`functools` module.
'''

# ....................{ IMPORTS                            }....................
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
# WARNING: To raise human-readable test errors, avoid importing from
# package-specific submodules at module scope.
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

# ....................{ TESTS                              }....................
def test_decor_functools_partial() -> None:
    '''
    Type-check the arguments actually passed by :class:`functools.partial`
    to the decorated function, including keyword overrides.
    '''
    from beartype import beartype
    from beartype.roar import (
        BeartypeCallHintParamViolation,
        BeartypeCallHintReturnViolation,
    )
    from functools import partial
    from pytest import raises

    # The decorator order from issue #373. A float would otherwise be
    # silently accepted by the addition below.
    @beartype
    @partial(partial, b=2)
    def add(a: int, b: int = 2) -> int:
        return a + b

    assert add(1) == 3
    assert add(1, b=4) == 5
    with raises(BeartypeCallHintParamViolation):
        add(1.5)
    with raises(BeartypeCallHintParamViolation):
        add(1, b=2.5)

    def collect(first: int, /, *values: int, last: int) -> tuple:
        return first, values, last

    # An invalid bound keyword is harmless if replaced before the call.
    checked = beartype(partial(partial(collect, 1), 2, last='bad'))
    assert checked(3, last=4) == (1, (2, 3), 4)
    with raises(BeartypeCallHintParamViolation):
        checked(3)
    with raises(BeartypeCallHintParamViolation):
        checked('bad', last=4)
    with raises(BeartypeCallHintParamViolation):
        beartype(partial(collect, 'bad'))(last=4)
    with raises(TypeError):
        checked(last=4, unexpected=1)

    def misannotated(value: int) -> str:
        return value  # type: ignore[return-value]

    with raises(BeartypeCallHintReturnViolation):
        beartype(partial(misannotated, 42))()


def test_decor_functools_partial_metadata() -> None:
    '''Preserve the reduced signature and caller-defined attributes.'''
    from beartype import beartype
    from functools import partial, update_wrapper
    from inspect import signature

    def add(a: int, b: int) -> int:
        return a + b

    # Decorating a partial must not change how subsequent partials bind it.
    original = partial(add, 1)
    bound_args = partial(original, 2).args
    checked = beartype(original)
    assert partial(original, 2).args == partial(checked, 2).args == bound_args

    original.description = 'Add one.'
    checked = beartype(original)
    assert isinstance(checked, partial)
    assert original.func is add
    assert checked.description == original.description
    assert signature(checked) == signature(original)
    assert beartype(checked) is checked

    # A partial with attributes can remain nested inside another partial.
    nested = partial(original, b=3)
    checked_nested = beartype(nested)
    assert checked_nested() == 4
    assert signature(checked_nested) == signature(nested)

    wrapped = update_wrapper(partial(add, b=2), add)
    assert beartype(wrapped).__wrapped__ is add


def test_decor_functools_partial_method() -> None:
    '''Preserve the receiver and coroutine behaviour of a bound method.'''
    from asyncio import run
    from beartype import beartype
    from beartype.roar import BeartypeCallHintParamViolation
    from functools import partial
    from inspect import iscoroutinefunction, signature
    from pytest import raises

    class Adder:
        offset = 1

        async def add(self, a: int, b: int) -> int:
            return self.offset + a + b

    original = partial(Adder().add, 2)
    checked = beartype(original)
    assert iscoroutinefunction(checked)
    assert signature(checked) == signature(original)
    assert run(checked(3)) == 6
    with raises(BeartypeCallHintParamViolation):
        run(checked(3.5))


def test_decor_functools_partial_conf() -> None:
    '''Configure one partial without affecting others of the same function.'''
    from beartype import BeartypeConf, BeartypeStrategy, beartype
    from beartype.roar import BeartypeCallHintParamViolation
    from functools import partial
    from pytest import raises, warns
    from typing import no_type_check

    def echo(value: int):
        return value

    unchecked = no_type_check(partial(echo, 'bad'))
    assert beartype(unchecked) is unchecked

    disabled = partial(echo, 'bad')
    assert beartype(conf=BeartypeConf(
        strategy=BeartypeStrategy.O0))(disabled) is disabled
    assert beartype(disabled)() == 'bad'
    with raises(BeartypeCallHintParamViolation):
        beartype(partial(echo, 'bad'))()

    checked = beartype(conf=BeartypeConf(
        violation_param_type=UserWarning))(partial(echo))
    with warns(UserWarning):
        assert checked('bad') == 'bad'


def test_decor_functools_partial_noop() -> None:
    '''Leave unannotated functions, builtins and classes alone.'''
    from beartype import beartype
    from functools import partial

    def untyped(a, b=2):
        return a + b

    class Target:
        def __init__(self, value: int) -> None:
            self.value = value

    init = Target.__init__
    for original in (partial(untyped, b=2), partial(len), partial(Target)):
        assert beartype(original) is original
    assert Target.__init__ is init


def test_decor_functools_partial_subclass() -> None:
    '''A partial subclass can define its own calling convention.'''
    from beartype import beartype
    from beartype.roar import BeartypeCallHintParamViolation
    from functools import partial
    from pytest import raises

    class CustomPartial(partial):
        def __call__(self, value: str) -> str:
            return value

    checked = beartype(CustomPartial(int))
    assert checked('bear') == 'bear'
    with raises(BeartypeCallHintParamViolation):
        checked(42)


def test_decor_functools_lru_cache() -> None:
    '''
    Test the :func:`beartype.beartype` decorator on
    :func:`functools.lru_cache`-based **memoized callables** (i.e., pure-Python
    callables decorated by that standard decorator, which then creates and
    returns low-level C-based callable objects memoizing those callables).
    '''

    # ....................{ IMPORTS                        }....................
    # Defer test-specific imports.
    from beartype import beartype
    from beartype.roar import (
        BeartypeCallHintParamViolation,
        # BeartypeDecorWrappeeException,
    )
    from functools import lru_cache
    from pytest import raises

    # ....................{ IDEAL                          }....................
    @lru_cache(maxsize=3)
    @beartype
    def increment_int_goodly(n: int) -> int:
        '''
        Arbitrary :func:`functools.lru_cache`-memoized callable decorated by
        :func:`beartype.beartype` in the ideal order.
        '''

        return n + 1


    # Assert that the ideal memoized callable when passed a valid parameter
    # returns the expected return.
    assert increment_int_goodly(42) == 43

    # Assert that the ideal memoized callable when passed an invalid parameter
    # raises the expected exception.
    with raises(BeartypeCallHintParamViolation):
        increment_int_goodly('The lone couch of his everlasting sleep:—')

    # ....................{ NON-IDEAL                      }....................
    @beartype
    @lru_cache(maxsize=3)
    def increment_int_badly(n: int) -> int:
        '''
        Arbitrary :func:`functools.lru_cache`-memoized callable decorated by
        :func:`beartype.beartype` in a non-ideal order.
        '''

        return n + 1

    # Assert that the non-ideal memoized callable when passed a valid parameter
    # returns the expected value.
    assert increment_int_badly(24) == 25

    # Assert that the non-ideal memoized callable when passed an invalid
    # parameter raises the expected exception.
    with raises(BeartypeCallHintParamViolation):
        increment_int_badly('Gentle, and brave, and generous,—no lorn bard')

    # ....................{ CLASSES                        }....................
    @beartype
    class IntIncrementer(object):
        '''
        Arbitrary :func:`beartype.beartype`-decorated class defining various
        :func:`functools.lru_cache`-memoized methods exercising edge cases.
        '''

        # ....................{ NON-IDEAL ~ static         }....................
        @staticmethod
        @lru_cache(maxsize=3)
        def increment_int_badly_statically(n: int) -> int:
            '''
            Arbitrary :func:`functools.lru_cache`-memoized static method
            implicitly decorated by :func:`beartype.beartype` in a non-ideal
            order.

            This static method exercises an edge cases, as:

            #. The :func:`.lru_cache` decorator creates and returns a
               **pseudo-callable object** (i.e., object callable only due to the
               type of that object defining the ``__call__()`` dunder method)
               rather than a pure-Python function.
            #. The builtin :class:`staticmethod` type then creates and returns a
               C-based descriptor object calling that pseudo-callable object.
            #. The :func:`beartype.beartype` decorator then:

               #. Unwraps that C-based descriptor object to access that
                  pseudo-callable object.
               #. Recreates that C-based descriptor object to instead wrap a
                  dynamically generated type-checking wrapper function calling
                  that pseudo-callable object.

            In short, madness.
            '''

            return n + 1

    # Assert that the non-ideal memoized callable when passed a valid parameter
    # returns the expected value.
    assert IntIncrementer.increment_int_badly_statically(42) == 43

    # Assert that the non-ideal memoized callable when passed an invalid
    # parameter raises the expected exception.
    with raises(BeartypeCallHintParamViolation):
        IntIncrementer.increment_int_badly_statically(
            'As if the ebbing air had but one wave;')
