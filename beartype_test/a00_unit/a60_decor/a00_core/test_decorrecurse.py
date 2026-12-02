#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
**Beartype decorator infinite recursion** unit tests.

This submodule exercises infinite recursion concerns surrounding the
:func:`beartype.beartype` decorator as a safety guard against regressions back
to previously unsafe behaviour.
'''

# ....................{ IMPORTS                            }....................
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
# WARNING: To raise human-readable test errors, avoid importing from
# package-specific submodules at module scope.
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
# from beartype_test._util.mark.pytskip import skip

# ....................{ TESTS                              }....................
# @skip("Currently brokey. lol <- it's sad, actually")
def test_decor_recurse_infinite() -> None:
    '''
    Test the :func:`beartype.decorator` decorator against a valid use case
    intentionally exhausting the call stack while recursing.

    This unit test guards against regressions in which the
    :func:`beartype.decorator` decorator itself internally ignited infinite
    recursion by raising :exc:`RecursionError` during an otherwise valid
    recursive call stack. We do *not* pretend to understand exactly why the
    :func:`beartype.decorator` decorator ignited infinite recursion in this use
    case. We only understand that it did so, thus serving as a useful guard.

    See Also
    --------
    https://github.com/beartype/beartype/issues/739
       Issue exercised by this unit test.
    '''

    # ....................{ IMPORTS                        }....................
    # Defer test-specific imports.
    from beartype import beartype
    from collections.abc import Sequence

    # ....................{ CLASSES                        }....................
    class SequenceTrivial(object):
        '''
        Arbitrary class.

        Attributes
        ----------
        tuple_trivial : tuple[int, ...]
            Trivial 1-tuple of exactly one integer.
        '''

        def __init__(self, n: int) -> None:
            '''
            Initialize this arbitrary class by intentionally defining an
            arbitrary :func:`beartype.beartype`-decorated closure generator
            factory annotated by an arbitrary isinstanceable type.
            '''

            @beartype
            def yield_sequence(sequence: Sequence):
                '''
                Arbitrary :func:`beartype.beartype`-decorated closure generator
                factory annotated by an arbitrary isinstanceable type.
                '''

                # Coerce this callable into a generator factory trivially
                # yielding all items in the passed sequence. *shrug intensifies*
                yield from sequence

            # Trivial 1-tuple of exactly the passed integer.
            self.tuple_trivial = tuple(yield_sequence((n,)))

    # ....................{ CALLABLES                      }....................
    def make_sequence_trivial_recursively(n: int) -> SequenceTrivial:
        '''
        Recursively create and return a :class:`.SequenceTrivial` object.

        Technically, this function does *not* need to induce recursion to create
        the returned object. Pragmatically, this function *does* need to induce
        recursion to guard against the regression exercised by this test. Ergo,
        this function induces recursion. Gaurding against regressions takes
        precedence over tests that actually make sense.

        Parameters
        ----------
        n : int
            Arbitrary non-negative integer, decremented by one on each recursive
            call.

        Returns
        -------
        SequenceTrivial
            Arbitrary object recursively created and returned by this function.
        '''

        # "SequenceTrivial" to be recursively created and returned below.
        sequence_trivial: SequenceTrivial = None  # type: ignore[assignment]

        # If n >= 1, recurse deeper. Specifically...
        if n:
            # Attempt to create this object recursively.
            try:
                sequence_trivial = make_sequence_trivial_recursively(n=n-1)
            # If doing so exhausts the call stack, silently ignore this
            # recursive failure. Look. Just do it. If @beartype fails to
            # properly guard against recursive failures like this, then this
            # recursive failure will induce subtle issues throughout the
            # @beartype codebase -- like they used to. Those were dark days.
            except RecursionError:  # just above rock bottom *lol*
                # print(f'make_sequence_trivial_recursively(n={n-1}) recursion error!')
                pass
        # Else, n == 0. In this case, halt this recursion.

        # If either n == 0 *OR* n >= 1 and the recursive call above exhausted
        # the call stack, then create this object to be returned.
        if sequence_trivial is None:
            sequence_trivial = SequenceTrivial(n=n)
        # Else, the recursion performed above successfully created this object.

        # Return this object.
        return sequence_trivial

    # ....................{ LOCALS                         }....................
    # "SequenceTrivial" object recursively created by this factory.
    #
    # Note that this magic number is intentionally chosen to exhaust the call
    # stack during recursion internally performed by this factory, which then
    # raises the "RecursionError" exception tested in this factory.
    # Specifically:
    # * If "n=500", then this factory does *NOT* raise that exception.
    # * If "n=1000", then this factory raises that exception. Since raising that
    #   exception exercises this regression, we want this factory to raise that
    #   exception and thus adopt this magic number instead.
    sequence_trivial = make_sequence_trivial_recursively(n=1000)

    # ....................{ ASSERTS                        }....................
    # Assert that the "SequenceTrivial" object recursively created by this
    # factory contains the expected data.
    assert isinstance(sequence_trivial, SequenceTrivial)
    assert isinstance(sequence_trivial.tuple_trivial, tuple)
    assert len(sequence_trivial.tuple_trivial) == 1
    assert isinstance(sequence_trivial.tuple_trivial[0], int)
