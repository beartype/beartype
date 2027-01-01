#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Project-wide **PEP-agnostic type hint reduction** unit tests.

This submodule unit tests the public API of the private
:mod:`beartype._check.convert._reduce.redmain` submodule.
'''

# ....................{ IMPORTS                            }....................
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
# WARNING: To raise human-readable test errors, avoid importing from
# package-specific submodules at module scope.
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
from beartype_test._util.mark.pytmark import ignore_warnings

# ....................{ TESTS ~ reducers                   }....................
def test_reduce_hint(
    hints_reduction_meta: (
        'tuple[beartype_test.a00_unit.data.hint.cls.data_clshintreduce.HintReductionABC]')) -> None:
    '''
    Test the private
    :func:`beartype._check.convert._reduce.redmain.reduce_hint` reducer.

    Parameters
    ----------
    hints_reduction_meta : tuple[beartype_test.a00_unit.data.hint.cls.data_clshintreduce.HintReductionABC]
        Tuple of all PEP-agnostic type hint reduction metadata to be tested.
    '''

    # ..................{ IMPORTS                            }..................
    # Defer test-specific imports.
    from beartype._check.convert._reduce.redmain import reduce_hint
    from beartype._check.cls.call.calldatadecorfunc import new_decor_func
    from beartype_test.a00_unit.data.hint.cls.data_clshintreduce import (
        HintReductionInvalid,
        HintReductionValid,
    )
    from pytest import raises

    # ....................{ PASS                           }....................
    # For each reduction case...
    for hint_reduction_expect_meta in hints_reduction_meta:
        # With beartype decorator call metadata simulating the decoration of an
        # arbitrary method of a type under this type stack.
        with new_decor_func(
            conf=hint_reduction_expect_meta.conf,
            cls_stack=hint_reduction_expect_meta.cls_stack,
            # Arbitrary callable annotated by one or more arbitrary type hints,
            # passed purely to satisfy API constraints.
            func_wrappee=test_reduce_hint,
        ) as call_curr:
            # If this is case encapsulates a valid reduction...
            if isinstance(hint_reduction_expect_meta, HintReductionValid):
                # Sanified metadata encapsulating the reduction of this hint.
                hint_reduction_actual_sane = reduce_hint(
                    call_curr=call_curr,
                    conf=hint_reduction_expect_meta.conf,
                    hint=hint_reduction_expect_meta.hint_unreduced,
                )

                # Assert that this reduction produced the expected output hint.
                assert (
                    hint_reduction_actual_sane.hint ==
                    hint_reduction_expect_meta.hint_reduced
                )
            # Else, this case encapsulates an invalid reduction by elimination.
            else:
                # Assert this to be the case.
                assert isinstance(
                    hint_reduction_expect_meta, HintReductionInvalid)

                # Assert that this reducer raises the expected type of exception
                # when passed this input hint.
                #
                # Note that reducers intentionally raise cached exceptions for
                # efficiency. Ergo, we necessarily prefer the standard
                # pytest.raises() context manager over our non-standard
                # raises_uncached() context manager.
                with raises(hint_reduction_expect_meta.exception_type):
                    reduce_hint(
                        call_curr=call_curr,
                        conf=hint_reduction_expect_meta.conf,
                        hint=hint_reduction_expect_meta.hint_unreduced,
                    )

# ....................{ TESTS ~ raiser                     }....................
# Prevent pytest from capturing and displaying all expected non-fatal
# beartype-specific warnings emitted by this test. Urgh!
@ignore_warnings(DeprecationWarning)
def test_reduce_hint_ignorable(hints_piths_pep_meta, hints_ignorable) -> None:
    '''
    Test the private
    :func:`beartype._check.convert._reduce.redmain.reduce_hint` reducer with
    respect to ignorable hints.

    Parameters
    ----------
    hints_piths_pep_meta : tuple[beartype_test.a00_unit.data.hint.cls.pith.data_clshintpith.HintPepMetadata]
        Tuple of type hint metadata describing sample type hints exercising edge
        cases in the :mod:`beartype` codebase.
    hints_ignorable : frozenset
        Frozen set of ignorable PEP-agnostic type hints.
    '''

    # Defer test-specific imports.
    from beartype._check.cls.hint.sane.hintsane import HINT_SANE_IGNORABLE
    from beartype_test._util.hint.pythintreduce import (
        reduce_hint_call_external)
    from beartype_test.a00_unit.data.hint.data_hint import (
        HINTS_NONPEP_UNIGNORABLE)

    # Assert this tester accepts ignorable type hints.
    for hint_ignorable in hints_ignorable:
        assert reduce_hint_call_external(hint_ignorable) is (
            HINT_SANE_IGNORABLE)

    # Assert this tester rejects unignorable PEP-noncompliant type hints.
    for hint_unignorable in HINTS_NONPEP_UNIGNORABLE:
        assert reduce_hint_call_external(hint_unignorable) is not (
            HINT_SANE_IGNORABLE)

    # Assert this tester:
    # * Accepts unignorable PEP-compliant type hints.
    # * Rejects ignorable PEP-compliant type hints.
    for hint_pep_meta in hints_piths_pep_meta:
        # True only if this hint reduces to the ignorable "Any" singleton.
        is_hint_ignorable = (
            reduce_hint_call_external(hint_pep_meta.hint) is
            HINT_SANE_IGNORABLE
        )

        # Assert this hint is either ignorable or unignorable as expected.
        assert hint_pep_meta.is_ignorable == is_hint_ignorable
