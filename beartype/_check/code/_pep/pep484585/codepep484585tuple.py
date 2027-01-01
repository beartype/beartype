#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Beartype :pep:`484`- or :pep:`585`-compliant **tuple type-checking code
factories** (i.e., low-level callables dynamically generating pure-Python code
snippets type-checking arbitrary objects against ``tuple[...]`` and
``typing.Tuple[...]`` type hints, which warrant special handling).

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ IMPORTS                            }....................
from beartype._check.cls.hint.sane.hintsane import HINT_SANE_IGNORABLE
from beartype._check.cls.hint.tree.hinttreecode import HintTreeCode
from beartype._data.check.code.datacodelen import LINE_RSTRIP_INDEX_AND
from beartype._data.check.code.pep.datacodepep484585 import (
    CODE_PEP484585_TUPLE_FIXED_EMPTY_format,
    CODE_PEP484585_TUPLE_FIXED_LEN_format,
    CODE_PEP484585_TUPLE_FIXED_NONEMPTY_CHILD_format,
    CODE_PEP484585_TUPLE_FIXED_NONEMPTY_PITH_CHILD_EXPR_format,
    CODE_PEP484585_TUPLE_FIXED_PREFIX,
    CODE_PEP484585_TUPLE_FIXED_SUFFIX,
)
from beartype._util.hint.pep.proposal.pep646.pep484585646tuple import (
    is_hint_pep484585646_tuple_empty)

# ....................{ FACTORIES                          }....................
def make_hint_pep484585_tuple_fixed_check_expr(hint_tree: HintTreeCode) -> None:
    '''
    Python code snippet type-checking the current pith against the
    passed :pep:`484`- or :pep:`585`-compliant **fixed-length tuple type hint**
    of the form ``tuple[{child_1}, ..., {child_N}]`` or
    ``typing.Tuple[{child_1}, ..., {child_N}]``.

    This factory is intentionally *not* memoized (e.g., by the
    :func:`.callable_cached` decorator), as the ``hint_tree`` parameter is
    **context-sensitive** (i.e., contextually depends on context unique to the
    code being generated for the currently decorated callable).

    Caveats
    -------
    Fixed-length tuple hints are fundamentally dissimilar from most. Notably, if
    this hint is a:

    * :pep:`484`-compliant :obj:`typing.Tuple`-based hint, this hint is
      guaranteed to contain one or more child hints. Moreover, if this hint
      contains exactly one child hint that is the empty tuple, this hint is the
      empty fixed-length form ``typing.Tuple[()]``.
    * :pep:`585`-compliant :class:`tuple`-based hint, this hint is *not*
      guaranteed to contain one or more child hints. If this hint contains *no*
      child hints, this hint is equivalent to the empty fixed-length
      :pep:`484`-compliant form ``typing.Tuple[()]``. Yes, :pep:`585` even
      managed to violate :pep:`484`-compliance. UUUURGH!

    While tuples are sequences, both the :obj:`typing.Tuple` *and*
    :class:`tuple` type hint factories violate the syntactic norms established
    for standard sequences by concurrently supporting two distinct syntaxes with
    equally distinct semantics:

    * ``typing.Tuple[{child}, ...]``, typing a tuple whose items all satisfy
      the ``{child}`` child hint. Note that the ``...`` substring here is a
      literal ellipses.
    * ``typing.Tuple[{child_1}, ..., {child_N}]``, typing a tuple whose:

      * First item satisfies the ``{child_1}`` child hint.
      * Last item satisfies the ``{child_N}`` child hint.

      Note that the ``...`` substring here is *not* a literal ellipses. Yeah.

    This is what happens when unreadable APIs are promoted.

    Parameters
    ----------
    hint_tree : HintTreeCode
        Stack of metadata describing all visitable hints previously discovered
        by this breadth-first search (BFS).
    '''
    assert isinstance(hint_tree, HintTreeCode), (
        f'{repr(hint_tree)} not "HintTreeCode" object.')
    # print(f'Visiting generic type {repr(hint_curr)}...')

    # ....................{ LOCALS                         }....................
    # Metadata encapsulating the currently visited PEP 484- or 604-compliant
    # fixed-length tuple type hint.
    hint_curr = hint_tree.hint_curr

    # ....................{ CHECK ~ prefix                 }....................
    # Initialize the code type-checking this pith against this tuple to the
    # substring prefixing all such code.
    hint_tree.func_curr_code = CODE_PEP484585_TUPLE_FIXED_PREFIX

    # ....................{ CHECK ~ body                   }....................
    # If this hint is the empty fixed-length tuple, generate and append code
    # type-checking the current pith to be the empty tuple. This edge case
    # constitutes a code smell.
    if is_hint_pep484585646_tuple_empty(hint_curr.hint_sane.hint):
        hint_tree.func_curr_code += (
            CODE_PEP484585_TUPLE_FIXED_EMPTY_format(
                pith_curr_var_name=hint_curr.pith_var_name))
    # Else, that ridiculous edge case does *NOT* apply. In this case...
    else:
        # Append code type-checking the length of this pith.
        hint_tree.func_curr_code += (
            CODE_PEP484585_TUPLE_FIXED_LEN_format(
                pith_curr_var_name=hint_curr.pith_var_name,
                hint_childs_len=hint_curr.hint_childs_len,
            ))

        #FIXME: Optimize by refactoring into a "while" loop.
        # For each possibly ignorable insane child hint of this parent tuple...
        for hint_child_index, hint_child in enumerate(hint_curr.hint_childs):
            # Unignorable sane child hint sanified from this possibly ignorable
            # insane child hint *OR* "None" otherwise (i.e., if this child hint
            # is ignorable).
            hint_child_sane = hint_tree.sanify_hint_child(hint_child)  # type: ignore[arg-type]
            # print(f'Sanified fixed tuple {hint_tree.hint_curr}...')
            # print(f'...child hint {hint_child} -> {hint_child_sane}!')

            # If this child hint is unignorable...
            if hint_child_sane is not HINT_SANE_IGNORABLE:
                # Python expression yielding the value of the currently indexed
                # item of this tuple to be type-checked against this child hint.
                pith_child_expr = (
                    CODE_PEP484585_TUPLE_FIXED_NONEMPTY_PITH_CHILD_EXPR_format(
                        pith_curr_var_name=hint_curr.pith_var_name,
                        pith_child_index=hint_child_index,
                    ))

                # Deeply type-check this child pith.
                hint_tree.func_curr_code += (
                    CODE_PEP484585_TUPLE_FIXED_NONEMPTY_CHILD_format(
                        # Placeholder string to be subsequently replaced by code
                        # type-checking this child pith against this hint.
                        hint_child_placeholder=(
                            hint_tree.enqueue_hint_child_sane(
                                hint_sane=hint_child_sane,
                                pith_expr=pith_child_expr,
                            )
                        ),
                    ))
            # Else, this child hint is ignorable.

    # ....................{ CHECK ~ suffix                 }....................
    # Munge this code to...
    hint_tree.func_curr_code = (
        # Strip the erroneous " and" suffix appended by the last child hint from
        # this code.
        f'{hint_tree.func_curr_code[:LINE_RSTRIP_INDEX_AND]}'
        # Suffix this code by the substring suffixing all such code.
        f'{CODE_PEP484585_TUPLE_FIXED_SUFFIX}'
    ).format(
        indent_curr=hint_tree.indent_curr,
        pith_curr_assign_expr=hint_tree.pith_curr_assign_expr,
    )
