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
def test_decor_functools_lru_cache() -> None:
    '''
    Test the :func:`beartype.beartype` decorator on
    :func:`functools.lru_cache`-decorated **memoized callables** (i.e.,
    pure-Python callables decorated by that standard decorator, which then
    creates and returns low-level C-based callable objects memoizing those
    callables).
    '''

    # ....................{ IMPORTS                        }....................
    # Defer test-specific imports.
    from beartype import beartype
    from beartype.roar import BeartypeCallHintParamViolation
    from beartype_test._util.error.pyterrraise import raises_uncached
    from functools import lru_cache

    # ....................{ CALLABLES                      }....................
    @lru_cache(maxsize=3)
    @beartype
    def increment_int_goodly(n: int) -> int:
        '''
        Arbitrary :func:`functools.lru_cache`-memoized callable decorated by
        :func:`beartype.beartype` in the ideal order.
        '''

        return n + 1


    @beartype
    @lru_cache(maxsize=3)
    def increment_int_badly(n: int) -> int:
        '''
        Arbitrary :func:`functools.lru_cache`-memoized callable decorated by
        :func:`beartype.beartype` in a non-ideal order.
        '''

        return n + 1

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

            This static method exercises subtle edge cases, including:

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

    # ....................{ LOCALS                         }....................
    # Tuple of *ALL* memoized callables defined above.
    INCREMENT_INT_CALLABLES = (
        increment_int_goodly,
        increment_int_badly,
        IntIncrementer.increment_int_badly_statically,
    )

    # ....................{ ASSERTS                        }....................
    # For each memoized callable defined above...
    for increment_int_callable in INCREMENT_INT_CALLABLES:
        # Assert that this memoized callable when passed a valid parameter
        # returns the expected return.
        assert increment_int_callable(42) == 43

        # Assert that this memoized callable when passed an invalid parameter
        # raises the expected exception.
        with raises_uncached(BeartypeCallHintParamViolation):
            increment_int_callable('The lone couch of his everlasting sleep:—')


def test_decor_functools_partial() -> None:
    '''
    Test the :func:`beartype.beartype` decorator on
    :func:`functools.partial`-decorated **partial callables** (i.e.,
    pure-Python callables decorated by that standard decorator, which then
    creates and returns low-level callable objects partializing those
    callables).
    '''

    # ....................{ IMPORTS                        }....................
    # Defer test-specific imports.
    from beartype import beartype
    from beartype.roar import BeartypeCallHintParamViolation
    from beartype_test._util.error.pyterrraise import raises_uncached
    from functools import partial

    # ....................{ CALLABLES                      }....................
    # Note that this *EXTREMELY* aberrant calling convention of passing the
    # partial() function as the first parameter to the @partial decorator is a
    # peculiar oddity unique to usage of that function as a decorator, which was
    # *NEVER* intended to be used as a decorator and thus requires massaging.
    # Yes, users actually do this. No, it's unclear why users actually do this.
    # They just do. That's all that matters. Users want chaos? Users get chaos!
    @partial(partial, b=1)
    @beartype
    def add_ints_goodly(a: int, b: int) -> int:
        '''
        Arbitrary :func:`functools.partial`-partialized callable decorated by
        :func:`beartype.beartype` in a non-ideal order.
        '''

        return a + b


    @beartype
    @partial(partial, b=1)
    def add_ints_badly(a: int, b: int) -> int:
        '''
        Arbitrary :func:`functools.partial`-partialized callable decorated by
        :func:`beartype.beartype` in a non-ideal order.
        '''

        return a + b

    # ....................{ LOCALS                         }....................
    # Tuple of *ALL* partialized callables defined above.
    ADD_INTS_CALLABLES = (add_ints_goodly, add_ints_badly)

    # ....................{ ASSERTS                        }....................
    # For each partialized callable defined above...
    for add_ints_callable in ADD_INTS_CALLABLES:
        # ....................{ PASS                       }....................
        # Assert that this partialized callable when passed a valid positional
        # parameter returns the expected return.
        assert add_ints_callable(42) == 43

        # Assert that this partialized callable when passed both a valid
        # positional parameter *AND* non-default keyword parameter returns the
        # expected return.
        assert add_ints_callable(42, b=2) == 44

        # ....................{ FAIL                       }....................
        # Assert that this partialized callable when passed an invalid
        # positional parameter raises the expected exception.
        with raises_uncached(BeartypeCallHintParamViolation):
            add_ints_callable('Upon the sides of Latmos was outspread')

        # Assert that this partialized callable when passed both a valid
        # positional parameter *AND* non-default keyword parameter raises the
        # expected exception.
        with raises_uncached(BeartypeCallHintParamViolation):
            add_ints_callable(42, b='A mighty forest; for the moist earth fed')
