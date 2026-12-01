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
from beartype_test._util.mark.pytskip import skip

# ....................{ TESTS                              }....................
#FIXME: *HMM*. Broken under tox + Python >= 3.14, where this seemingly induces
#infinite recursion. Older Python versions seem fine. Everything's fine under
#pytest *WITHOUT* tox. What a weird-o issue, honestly. I sigh. *sigh*
@skip("Currently brokey. lol <- it's sad, actually")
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

            self.tuple_trivial = tuple(yield_sequence((n,)))

    # ....................{ CALLABLES                      }....................
    def make_sequence_trivial_recursively(n: int) -> SequenceTrivial:

        sequence_trivial = None

        if n:
            try:
                sequence_trivial = make_sequence_trivial_recursively(n=n-1)
            except RecursionError:  # just above rock bottom
                # print(f'make_sequence_trivial_recursively(n={n-1}) recursion error!')
                pass

        if sequence_trivial is None:
            sequence_trivial = SequenceTrivial(n=n)

        return sequence_trivial

    # ....................{ LOCALS                         }....................
    sequence_trivial = make_sequence_trivial_recursively(n=1000)

    # ....................{ ASSERTS                        }....................
    assert isinstance(sequence_trivial, SequenceTrivial)
    assert isinstance(sequence_trivial.tuple_trivial, tuple)
    assert len(sequence_trivial.tuple_trivial) == 1
    assert isinstance(sequence_trivial.tuple_trivial[0], int)
