#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Project-wide :pep:`695`-compliant **type hint test data.**
'''

# ....................{ FIXTURES                           }....................
def hints_pep695_meta() -> 'list[HintPepMetadata]':
    '''
    List of :pep:`695`-compliant **type hint metadata** (i.e.,
    :class:`beartype_test.a00_unit.data.hint.cls.pith.data_clshintpith.HintPepMetadata`
    instances describing test-specific :pep:`695`-compliant sample type hints
    with metadata generically leveraged by various PEP-agnostic unit tests).
    '''

    # ..................{ IMPORTS                            }..................
    # Defer fixture-specific imports.
    from beartype._util.py.utilpyversion import IS_PYTHON_AT_LEAST_3_12

    # List of all PEP-specific type hint metadata to be returned.
    hints_piths_pep_meta = []

    # If the active Python interpreter targets Python < 3.12, this interpreter
    # fails to support PEP 695. In this case, return the empty list.
    if not IS_PYTHON_AT_LEAST_3_12:
        return hints_piths_pep_meta
    # Else, the active Python interpreter targets Python >= 3.12 and thus
    # supports PEP 695.

    # ..................{ IMPORTS ~ version                  }..................
    # Defer version-specific imports.
    from beartype import (
        BeartypeConf,
        FrozenDict,
    )
    from beartype._data.hint.sign.datahintsigns import (
        HintSignPep695TypeAliasSubscripted,
        HintSignPep695TypeAliasUnsubscripted,
    )
    from beartype_test.a00_unit.data.data_type import (
        Class,
        Subclass,
        OtherClass,
        OtherSubclass,
    )
    from beartype_test.a00_unit.data.pep.data_pep3119 import (
        Pep3119NonIsinstanceableMetaclass)
    from beartype_test.a00_unit.data.pep.pep695.data_pep695hint import (
        AliasSimple,
        AliasPep484604,
        AliasPep484604Depth1,
        AliasPep484604Depth1T,
        AliasPep484604Recursive1T,
        AliasPep484604Recursive2T,
        AliasPep484604RecursiveTopT,
        AliasPep585DictST,
        AliasPep585IterableTContainerT,
        AliasPep585IterableTupleSTContainerTupleST,
        AliasPep585ListT,
        AliasPep585RecursiveTopT,
        AliasPep585TupleFixedST,
        AliasPep585TypeT,
        AliasPep593,
        AliasRecursiveIdentityT,
        Pep585IterableTContainerT,
        Pep585IterableTupleSTContainerTupleST,
    )
    from beartype_test.a00_unit.data.hint.cls.pith.data_clshint import (
        HintPepMetadata)
    from beartype_test.a00_unit.data.hint.cls.pith.data_clspith import (
        PithSatisfiedMetadata,
        PithUnsatisfiedMetadata,
    )
    from typing import Any

    # ..................{ LISTS                              }..................
    # Add PEP 695-specific test type hints to this list.
    hints_piths_pep_meta.extend((
        # ................{ NON-PEP                            }................
        # Unsubscripted non-generic type alias aliasing a standard type hint
        # containing *NO* syntax or semantics unique to PEP 695-compliant type
        # aliases (e.g., *NO* forward references, recursion, or type variables).
        HintPepMetadata(
            hint=AliasSimple,
            pep_sign=HintSignPep695TypeAliasUnsubscripted,
            is_type_typing=True,
            is_typing=False,
            piths_meta=(
                # Integer constant.
                PithSatisfiedMetadata(0xFACE0FFF),
                # List of string items.
                PithSatisfiedMetadata([
                    'His inmost sense suspended in its web',
                    'Of many-coloured woof and shifting hues.',
                ]),
                # Floating-point constant.
                PithUnsatisfiedMetadata(
                    pith=70700.00707,
                    # Match that the exception message raised for this object
                    # declares the types *NOT* satisfied by this object.
                    exception_str_match_regexes=(
                        r'\blist\b',
                        r'\bint\b',
                    ),
                    # Match that the exception message raised for this object
                    # does *NOT* contain a newline or bullet delimiter.
                    exception_str_not_match_regexes=(
                        r'\n',
                        r'\*',
                    ),
                ),
            ),
        ),

        # ................{ PEP (484|604)                      }................
        # Unsubscripted type alias aliasing a PEP 484- and 604-compliant union.
        HintPepMetadata(
            hint=AliasPep484604,
            pep_sign=HintSignPep695TypeAliasUnsubscripted,
            is_type_typing=True,
            # PEP 695-compliant parametrized type aliases are parametrized by
            # type variables implicitly instantiated only "on the fly" by Python
            # itself. These variables are *NOT* explicitly defined and thus
            # *NOT* safely accessible here outside of these aliases.
            is_typeargs=True,
            is_typing=False,
            piths_meta=(
                # Dictionary mapping from arbitrary objects all of the same type
                # to yet more arbitrary objects all of the same type.
                PithSatisfiedMetadata({
                    'When on the threshold': 'of the green recess',
                    "The wanderer's footsteps fell,": 'he knew that death',
                }),
                # Frozen set of arbitrary objects all of the same type.
                PithSatisfiedMetadata(frozenset((
                    b'Nor ever more offer at thy dark shrine',
                    b'The unheeded tribute of a broken heart.',
                ))),
                # List of arbitrary objects all of the same type.
                PithSatisfiedMetadata([
                    'Knowledge and truth and virtue were her theme,',
                    'And lofty hopes of divine liberty,',
                ]),
                # Set of arbitrary objects all of the same type.
                PithSatisfiedMetadata({
                    b'Thoughts the most dear to him, and poesy,',
                    b'Herself a poet. Soon the solemn mood',
                }),
                # Integer constant.
                PithUnsatisfiedMetadata(
                    pith=0xFACECAFE,
                    # Match that the exception message raised for this object
                    # declares the types *NOT* satisfied by this object.
                    exception_str_match_regexes=(
                        r'\bdict\b',
                        r'\bfloat\b',
                        r'\bfrozenset\b',
                        r'\blist\b',
                        r'\bset\b',
                    ),
                    # Match that the exception message raised for this object
                    # does *NOT* contain a newline or bullet delimiter.
                    exception_str_not_match_regexes=(
                        r'\n',
                        r'\*',
                    ),
                ),
            ),
        ),

        # Subscripted type alias aliasing a PEP 484- and 604-compliant union.
        HintPepMetadata(
            hint=AliasPep484604[str],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # Floating-point constant.
                PithSatisfiedMetadata(70.319),
                # Dictionary mapping from arbitrary objects all of the same
                # valid type to yet more arbitrary objects all of that type.
                PithSatisfiedMetadata({
                    'When on the threshold': 'of the green recess',
                    "The wanderer's footsteps fell,": 'he knew that death',
                }),
                # Frozen set of arbitrary objects all of the same valid type.
                PithSatisfiedMetadata(frozenset((
                    'Nor ever more offer at thy dark shrine',
                    'The unheeded tribute of a broken heart.',
                ))),
                # List of arbitrary objects all of the same valid type.
                PithSatisfiedMetadata([
                    'Knowledge and truth and virtue were her theme,',
                    'And lofty hopes of divine liberty,',
                ]),
                # Set of arbitrary objects all of the same valid type.
                PithSatisfiedMetadata({
                    'Thoughts the most dear to him, and poesy,',
                    'Herself a poet. Soon the solemn mood',
                }),
                # Dictionary mapping from arbitrary objects all of the same
                # invalid type to yet more arbitrary objects all of that type.
                PithUnsatisfiedMetadata({
                    b'Was on him.': b'Yet a little, ere it fled,',
                    b'id he resign': b'his high and holy soul',
                }),
                # Frozen set of arbitrary objects all of the same invalid type.
                PithUnsatisfiedMetadata(frozenset((
                    b'To images of the majestic past,',
                    b'That paused within his passive being now,',
                ))),
                # List of arbitrary objects all of the same invalid type.
                PithUnsatisfiedMetadata([
                    b'Like winds that bear sweet music, when they breathe',
                    b'Through some dim latticed chamber. He did place',
                ]),
                # Set of arbitrary objects all of the same invalid type.
                PithUnsatisfiedMetadata({
                    b'His pale lean hand upon the rugged trunk',
                    b'Of the old pine. Upon an ivied stone',
                }),
                # Integer constant.
                PithUnsatisfiedMetadata(
                    pith=0xFACECAFE,
                    # Match that the exception message raised for this object
                    # declares the types *NOT* satisfied by this object.
                    exception_str_match_regexes=(
                        r'\bdict\b',
                        r'\bfloat\b',
                        r'\bfrozenset\b',
                        r'\blist\b',
                        r'\bset\b',
                    ),
                    # Match that the exception message raised for this object
                    # does *NOT* contain a newline or bullet delimiter.
                    exception_str_not_match_regexes=(
                        r'\n',
                        r'\*',
                    ),
                ),
            ),
        ),

        # Subscripted generic type alias testing type variable mappings across
        # PEP 484- and 604-compliant union hints configured by a hint override
        # recursively mapping a child hint of this union to yet another union of
        # that child hint and another hint, exercising a subtle edge case.
        HintPepMetadata(
            hint=AliasPep484604[complex],
            conf=BeartypeConf(hint_overrides=FrozenDict({float: int | float})),
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # Integer constant.
                PithSatisfiedMetadata(0xBEEFCAFE),
                # Floating-point constant.
                PithSatisfiedMetadata(70.319),
                # Complex constant.
                PithUnsatisfiedMetadata(
                    pith=27 + 4j,
                    # Match that the exception message raised for this object
                    # declares the types *NOT* satisfied by this object as well
                    # as a newline and bullet delimiter.
                    exception_str_match_regexes=(
                        r'\bdict\b',
                        r'\bfloat\b',
                        r'\bfrozenset\b',
                        r'\blist\b',
                        r'\bset\b',
                        r'\n',
                        r'\*',
                    ),
                ),
            ),
        ),

        # ................{ PEP (484|604) ~ depth : unparam    }................
        # Unsubscripted type alias aliasing a PEP 604-compliant union deeply
        # nesting a PEP 484-compliant union deeply nesting a non-union hint.
        HintPepMetadata(
            hint=AliasPep484604Depth1,
            pep_sign=HintSignPep695TypeAliasUnsubscripted,
            is_type_typing=True,
            is_typing=False,
            piths_meta=(
                # String constant.
                PithSatisfiedMetadata(
                    'Of influence benign on planets pale,'),
                # Integer constant.
                PithSatisfiedMetadata(0xDEAFCAFE),
                # Floating-point constant.
                PithSatisfiedMetadata(85.94701),
                # Byte string constant.
                PithUnsatisfiedMetadata(
                    pith=b'Of admonitions to the winds and seas',
                    # Match that the exception message raised for this object
                    # declares the types *NOT* satisfied by this object.
                    exception_str_match_regexes=(
                        r'\bstr\b',
                        r'\bint\b',
                        r'\bfloat\b',
                    ),
                ),
            ),
        ),

        # ................{ PEP (484|604) ~ depth : param      }................
        # Unsubscripted type alias aliasing a PEP 604-compliant union deeply
        # nesting a PEP 484-compliant union deeply nesting a non-union hint, all
        # parametrized by a single type variable.
        HintPepMetadata(
            hint=AliasPep484604Depth1T,
            pep_sign=HintSignPep695TypeAliasUnsubscripted,
            is_type_typing=True,
            # PEP 695-compliant parametrized type aliases are parametrized by
            # type variables implicitly instantiated only "on the fly" by Python
            # itself. These variables are *NOT* explicitly defined and thus
            # *NOT* safely accessible here outside of these aliases.
            is_typeargs=True,
            is_typing=False,
            # This unsubscripted alias transitively aliases an ignorable type
            # variable and is thus itself ignorable.
            is_ignorable=True,
        ),

        # Subscripted type alias aliasing a PEP 604-compliant union deeply
        # nesting a PEP 484-compliant union deeply nesting a non-union hint, all
        # parametrized by a single type variable.
        HintPepMetadata(
            hint=AliasPep484604Depth1T[int],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # String constant.
                PithSatisfiedMetadata(
                    "Of peaceful sway above man's harvesting,"),
                # Integer constant.
                PithSatisfiedMetadata(0xBEEFDEAF),
                # Floating-point constant.
                PithSatisfiedMetadata(1.074958),
                # Byte string constant.
                PithUnsatisfiedMetadata(
                    pith=b'And all those acts which Deity supreme',
                    # Match that the exception message raised for this object
                    # declares the types *NOT* satisfied by this object.
                    exception_str_match_regexes=(
                        r'\bstr\b',
                        r'\bint\b',
                        r'\bfloat\b',
                    ),
                ),
            ),
        ),

        # ................{ PEP 585 ~ generic : T              }................
        # Unsubscripted type alias aliasing a PEP 604-compliant union over a
        # type variable, a PEP 585-compliant generic subscripted by that same
        # type variable, and "None".
        HintPepMetadata(
            hint=AliasPep585IterableTContainerT,
            pep_sign=HintSignPep695TypeAliasUnsubscripted,
            is_type_typing=True,
            # PEP 695-compliant parametrized type aliases are parametrized by
            # type variables implicitly instantiated only "on the fly" by Python
            # itself. These variables are *NOT* explicitly defined and thus
            # *NOT* safely accessible here outside of these aliases.
            is_typeargs=True,
            is_typing=False,
            # This unsubscripted type alias is ignorable as follows:
            # * The type variable "T" parametrizing this alias maps to *NO*
            #   concrete hint.
            # * Unmapped type variables are semantically meaningless and thus
            #   ignorable.
            # * A union over one or more ignorable child hints is ignorable.
            is_ignorable=True,
            piths_meta=(
                # Instance of this generic containing one or more items.
                PithSatisfiedMetadata(Pep585IterableTContainerT((
                    'So came these words and went;', 'the while in tears',))),
                # String constant.
                PithSatisfiedMetadata(
                    "She touch'd her fair large forehead to the ground,"),
            ),
        ),

        # Subscripted type alias aliasing a PEP 604-compliant union over a type
        # variable, a PEP 585-compliant generic subscripted by that same type
        # variable, and "None".
        HintPepMetadata(
            hint=AliasPep585IterableTContainerT[str],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # Generic container whose items satisfy this child hint.
                PithSatisfiedMetadata(Pep585IterableTContainerT((
                    'Just where her falling hair', 'might be outspread',))),
                # String constant.
                PithSatisfiedMetadata(
                    'Her silver seasons four upon the night,'),
                # "None" singleton.
                PithSatisfiedMetadata(None),
                # Generic container whose items violate this child hint.
                PithUnsatisfiedMetadata(Pep585IterableTContainerT((
                    b'A soft and silken mat', b"for Saturn's feet.",))),
                # Byte string constant.
                PithUnsatisfiedMetadata(
                    b"One moon, with alteration slow, had shed"),
            ),
        ),

        # ................{ PEP 585 ~ generic : S, T           }................
        # Unsubscripted type alias aliasing a PEP 585-compliant generic
        # parametrized by two type variables.
        HintPepMetadata(
            hint=AliasPep585IterableTupleSTContainerTupleST,
            pep_sign=HintSignPep695TypeAliasUnsubscripted,
            is_type_typing=True,
            # PEP 695-compliant parametrized type aliases are parametrized by
            # type variables implicitly instantiated only "on the fly" by Python
            # itself. These variables are *NOT* explicitly defined and thus
            # *NOT* safely accessible here outside of these aliases.
            is_typeargs=True,
            is_typing=False,
            piths_meta=(
                # Instance of this generic containing one or more items.
                PithSatisfiedMetadata(Pep585IterableTupleSTContainerTupleST((
                    ('How beautiful,', b'if sorrow had not made',),
                    ('Sorrow more beautiful than', b"Beauty's self.",),
                ))),
                # String constant.
                PithUnsatisfiedMetadata(
                    'There was a listening fear in her regard,'),
            ),
        ),

        # Subscripted type alias aliasing a PEP 585-compliant generic.
        HintPepMetadata(
            hint=AliasPep585IterableTupleSTContainerTupleST[str, bytes],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # Generic container whose items satisfy this child hint.
                PithSatisfiedMetadata(Pep585IterableTupleSTContainerTupleST((
                    ('As if calamity', b'had but begun;',),
                    ('As if the vanward clouds', b'of evil days;',),
                ))),
                # Generic container whose items violate this child hint.
                PithUnsatisfiedMetadata(Pep585IterableTupleSTContainerTupleST((
                    (b'Had spent their malice,', 'and the sullen rear',),
                    (b'Was with its stored thunder', 'labouring up.',),
                ))),
                # Byte string constant.
                PithUnsatisfiedMetadata(
                    b"One hand she press'd upon that aching spot"),
            ),
        ),

        # ................{ PEP 585 ~ list                     }................
        # Subscripted type alias aliasing this same type alias subscripted three
        # layers deep terminating in a subscription of this same type alias by
        # a different arbitrary child type hint.
        HintPepMetadata(
            hint=AliasPep585ListT[AliasPep585ListT[AliasPep585ListT[str]]],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # List of list of list of strings.
                PithSatisfiedMetadata([[[
                    'A lamb strayed far a-down', 'those inmost glens,']]]),
                # List of list of list of integers.
                PithUnsatisfiedMetadata([[[77,]]]),
                # String constant.
                PithUnsatisfiedMetadata(
                    "Where no man went; and if from shepherd’s keep"),
            ),
        ),

        # ................{ PEP 585 ~ mapping                  }................
        # Unsubscripted type alias aliasing a PEP 585-compliant dictionary
        # parametrized by the same type parameters parametrizing this alias.
        HintPepMetadata(
            hint=AliasPep585DictST,
            pep_sign=HintSignPep695TypeAliasUnsubscripted,
            is_type_typing=True,
            # PEP 695-compliant parametrized type aliases are parametrized by
            # type variables implicitly instantiated only "on the fly" by Python
            # itself. These variables are *NOT* explicitly defined and thus
            # *NOT* safely accessible here outside of these aliases.
            is_typeargs=True,
            is_typing=False,
            piths_meta=(
                # Dictionary of key-value pairs of arbitrary types.
                PithSatisfiedMetadata({
                    'Would come in these like accents;': b'O how frail',}),
                # String constant.
                PithUnsatisfiedMetadata(
                    'To that large utterance of the early Gods!'),
            ),
        ),

        # Subscripted type alias aliasing a PEP 585-compliant dictionary of
        # ignorable key-value pairs.
        HintPepMetadata(
            hint=AliasPep585DictST[object, object],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # Dictionary mapping arbitrary hashables to arbitrary objects.
                PithSatisfiedMetadata({
                    '"Saturn, look up!': b'though wherefore, poor old King?',}),
                # String constant.
                PithUnsatisfiedMetadata(
                    'I have no comfort for thee, no not one'),
            ),
        ),

        # Subscripted type alias aliasing a PEP 585-compliant dictionary of
        # ignorable keys and unignorable values.
        HintPepMetadata(
            hint=AliasPep585DictST[object, str],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # Dictionary mapping arbitrary hashables to strings.
                PithSatisfiedMetadata({
                    0xFADEFEED: 'I cannot say, "O wherefore sleepest thou?"',}),
                # String constant.
                PithUnsatisfiedMetadata(
                    'For heaven is parted from thee, and the earth'),
                # Dictionary mapping arbitrary hashables to bytestrings.
                PithUnsatisfiedMetadata({
                    'Knows thee not,': b'thus afflicted, for a God;',}),
            ),
        ),

        # Subscripted type alias aliasing a PEP 585-compliant dictionary of
        # unignorable keys and ignorable values.
        HintPepMetadata(
            hint=AliasPep585DictST[str, object],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # Dictionary mapping strings to arbitrary objects.
                PithSatisfiedMetadata({
                    'And ocean too,': b'with all its solemn noise,',}),
                # String constant.
                PithUnsatisfiedMetadata(
                    "Has from thy sceptre pass'd; and all the air"),
                # Dictionary mapping bytestrings to arbitrary objects.
                PithUnsatisfiedMetadata({
                    b'Of Parthian kings': 'scatter to every wind',}),
            ),
        ),

        # Subscripted type alias aliasing a PEP 585-compliant dictionary of
        # unignorable key-value pairs.
        HintPepMetadata(
            hint=AliasPep585DictST[int, str],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # Dictionary mapping integers to strings.
                PithSatisfiedMetadata({
                    1: 'Is emptied of thine hoary majesty.',}),
                # String constant.
                PithUnsatisfiedMetadata(
                    'Thy thunder, conscious of the new command,'),
                # Dictionary mapping strings to strings.
                PithUnsatisfiedMetadata({
                    "Rumbles reluctant o'er our fallen house;": 48,}),
            ),
        ),

        # Subscripted type alias aliasing a PEP 585-compliant dictionary of
        # unignorable keys and values subscripted by this same alias.
        HintPepMetadata(
            hint=AliasPep585DictST[str, AliasPep585DictST[int, str]],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # Dictionary mapping strings to dictionaries mapping integers to
                # strings.
                PithSatisfiedMetadata({
                    'To overbear and crumble this to nought?': {
                        2: 'Where is another chaos? Where?',},}),
                # Dictionary mapping strings to dictionaries mapping integers to
                # bytestrings.
                PithUnsatisfiedMetadata({
                    'That word found way unto Olympus,': {
                        3: b'and made quake',},}),
            ),
        ),

        # ................{ PEP 585 ~ tuple : fixed            }................
        # Unsubscripted type alias aliasing a PEP 585-compliant fixed-length
        # tuple type hint.
        HintPepMetadata(
            hint=AliasPep585TupleFixedST,
            pep_sign=HintSignPep695TypeAliasUnsubscripted,
            is_type_typing=True,
            # PEP 695-compliant parametrized type aliases are parametrized by
            # type variables implicitly instantiated only "on the fly" by Python
            # itself. These variables are *NOT* explicitly defined and thus
            # *NOT* safely accessible here outside of these aliases.
            is_typeargs=True,
            is_typing=False,
            piths_meta=(
                # 2-tuple of items of arbitrary types.
                PithSatisfiedMetadata((
                    'Where beats the human heart,', 'as if just there,',)),
                # Empty tuple.
                PithUnsatisfiedMetadata(()),
                # 1-tuple of items of arbitrary types.
                PithUnsatisfiedMetadata((
                    'Though an immortal, she felt cruel pain:',)),
                # String constant.
                PithUnsatisfiedMetadata(
                    "The other upon Saturn's bended neck"),
            ),
        ),

        # Subscripted type alias aliasing a PEP 585-compliant fixed-length
        # tuple type hint.
        HintPepMetadata(
            hint=AliasPep585TupleFixedST[str, bytes],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # 2-tuple of items whose types satisfy these child hints.
                PithSatisfiedMetadata((
                    'She laid,', b'and to the level of his ear,',)),
                # 2-tuple of items whose types violate these child hints.
                PithUnsatisfiedMetadata((
                    'Leaning with parted lips,', 'some words she spake',)),
                # Empty tuple.
                PithUnsatisfiedMetadata(()),
                # 3-tuple of items of arbitrary types.
                PithUnsatisfiedMetadata((
                    'In solemn tenour', 'and deep', 'organ tone:',)),
                # Byte string constant.
                PithUnsatisfiedMetadata(
                    b"Some mourning words, which in our feeble tongue"),
            ),
        ),

        # Subscripted type alias aliasing a PEP 585-compliant fixed-length
        # tuple type hint subscripted by this same alias.
        HintPepMetadata(
            hint=AliasPep585TupleFixedST[
                AliasPep585TupleFixedST[str, bytes], int],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # 2-tuple of a 2-tuple of a string and bytestring and an
                # integer.
                PithSatisfiedMetadata((
                    ('The rebel three.', b'Thea was startled up,'), 4,)),
                # 2-tuple of a 2-tuple of two bytestrings and an integer.
                PithUnsatisfiedMetadata((
                    (b'And in her bearing', b'was a sort of hope,'), 5,)),
            ),
        ),

        # ................{ PEP 585 ~ subclass                 }................
        # Unsubscripted type alias aliasing a PEP 585-compliant arbitrary type.
        HintPepMetadata(
            hint=AliasPep585TypeT,
            pep_sign=HintSignPep695TypeAliasUnsubscripted,
            is_type_typing=True,
            # PEP 695-compliant parametrized type aliases are parametrized by
            # type variables implicitly instantiated only "on the fly" by Python
            # itself. These variables are *NOT* explicitly defined and thus
            # *NOT* safely accessible here outside of these aliases.
            is_typeargs=True,
            is_typing=False,
            piths_meta=(
                # Arbitrary type.
                PithSatisfiedMetadata(complex),
                # String constant.
                PithUnsatisfiedMetadata(
                    'Why should I ope thy melancholy eyes?'),
            ),
        ),

        # Any type, semantically equivalent under PEP 484 to the unsubscripted
        # "Type" singleton.
        HintPepMetadata(
            hint=AliasPep585TypeT[Any],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # Arbitrary class.
                PithSatisfiedMetadata(bool),
                # String constant.
                PithUnsatisfiedMetadata(
                    'Saturn, sleep on! while at thy feet I weep."'),
            ),
        ),

        # "type" superclass.
        HintPepMetadata(
            hint=AliasPep585TypeT[type],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # Arbitrary metaclass.
                PithSatisfiedMetadata(Pep3119NonIsinstanceableMetaclass),
                # Arbitrary class.
                PithUnsatisfiedMetadata(int),
                # String constant.
                PithUnsatisfiedMetadata(
                    'As when, upon a tranced summer-night,'),
            ),
        ),

        # Specific class.
        HintPepMetadata(
            hint=AliasPep585TypeT[Class],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # Subclass of this class.
                PithSatisfiedMetadata(Subclass),
                # String constant.
                PithUnsatisfiedMetadata(
                    "Those green-rob'd senators of mighty woods,"),
                # Non-subclass of this class.
                PithUnsatisfiedMetadata(bytes),
            ),
        ),

        # Two or more specific classes.
        HintPepMetadata(
            hint=AliasPep585TypeT[Class | OtherClass],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # Arbitrary subclass of one class subscripting this hint.
                PithSatisfiedMetadata(Subclass),
                # Arbitrary subclass of another class subscripting this hint.
                PithSatisfiedMetadata(OtherSubclass),
                # String constant.
                PithUnsatisfiedMetadata(
                    'Tall oaks, branch-charmed by the earnest stars,'),
                # Non-subclass of any classes subscripting this hint.
                PithUnsatisfiedMetadata(frozenset),
            ),
        ),

        # ................{ PEP 593                            }................
        # Unsubscripted type alias aliasing a PEP 593-compliant metahint.
        #
        # Note that:
        # * The child hint annotated by this metahint is "T | bytes".
        # * The type variable "T" in this child hint maps to *NO* concrete hint.
        # * Unmapped type variables are semantically meaningless and thus
        #   ignorable.
        # * A union over one or more ignorable child hints is itself ignorable.
        # * Ergo, the child hint annotated by this metahint is ignorable.
        # * However, the beartype validator validating this metahint is still
        #   unignorable. This validator validates that the current pith
        #   evaluates to true (i.e., is non-empty and non-zero), as defined by
        #   the following lambda tester:
        #       Is[lambda obj: bool(obj)]
        HintPepMetadata(
            hint=AliasPep593,
            pep_sign=HintSignPep695TypeAliasUnsubscripted,
            is_type_typing=True,
            # PEP 695-compliant parametrized type aliases are parametrized by
            # type variables implicitly instantiated only "on the fly" by Python
            # itself. These variables are *NOT* explicitly defined and thus
            # *NOT* safely accessible here outside of these aliases.
            is_typeargs=True,
            is_typing=False,
            piths_meta=(
                # Non-empty byte string.
                PithSatisfiedMetadata(
                    b"And thy sharp lightning in unpractis'd hands"),
                # Non-empty string constant.
                PithSatisfiedMetadata(
                    'Scorches and burns our once serene domain.'),
                # Empty byte string.
                PithUnsatisfiedMetadata(b''),
                # Empty string.
                PithUnsatisfiedMetadata(''),
            ),
        ),

        # Subscripted type alias aliasing a PEP 593-compliant metahint
        # annotating an ignorable child hint.
        HintPepMetadata(
            hint=AliasPep593[object],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # Non-empty byte string.
                PithSatisfiedMetadata(
                    b'O aching time! O moments big as years!'),
                # Non-empty string constant.
                PithSatisfiedMetadata(
                    'All as ye pass swell out the monstrous truth,'),
                # Empty byte string.
                PithUnsatisfiedMetadata(b''),
                # Empty string.
                PithUnsatisfiedMetadata(''),
            ),
        ),

        # Subscripted type alias aliasing a PEP 593-compliant metahint
        # annotating an unignorable child hint.
        HintPepMetadata(
            hint=AliasPep593[int],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # Non-zero integer.
                PithSatisfiedMetadata(0xFADEFACE),
                # Non-empty byte string.
                PithSatisfiedMetadata(
                    b'And press it so upon our weary griefs'),
                # Zero.
                PithUnsatisfiedMetadata(0),
                # Empty byte string.
                PithUnsatisfiedMetadata(b''),
                # String constant.
                PithUnsatisfiedMetadata(
                    'That unbelief has not a space to breathe.'),
            ),
        ),

        # ................{ RECURSIVE                          }................
        # Unsubscripted type alias recursively aliasing *ONLY* itself.
        HintPepMetadata(
            hint=AliasRecursiveIdentityT,
            pep_sign=HintSignPep695TypeAliasUnsubscripted,
            is_type_typing=True,
            # PEP 695-compliant parametrized type aliases are parametrized by
            # type variables implicitly instantiated only "on the fly" by Python
            # itself. These variables are *NOT* explicitly defined and thus
            # *NOT* safely accessible here outside of these aliases.
            is_typeargs=True,
            is_typing=False,
            # This unsubscripted type alias is ignorable as follows:
            # * The type variable "T" parametrizing this alias maps to *NO*
            #   concrete hint.
            # * Unmapped type variables are semantically meaningless and thus
            #   ignorable.
            # * A union over one or more ignorable child hints is ignorable.
            is_ignorable=True,
        ),

        # Subscripted type alias recursively aliasing *ONLY* itself, subscripted
        # by any arbitrary type.
        HintPepMetadata(
            hint=AliasRecursiveIdentityT[str],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            # This subscripted type alias is ignorable as follows:
            # * The type variable "T" parametrizing this alias maps to some
            #   concrete hint.
            # * This concrete hint is *NEVER* expanded in this alias.
            # * Unexpanded concrete hints are semantically meaningless and thus
            #   ignorable.
            # * A union over one or more ignorable child hints is ignorable.
            is_ignorable=True,
        ),

        # ................{ RECURSIVE ~ pep 585                }................
        # Subscripted type alias aliasing a PEP 585-compliant type hint
        # subscripted by another type alias itself aliasing a PEP 604-compliant
        # union over this same alias, inducing recursion by an indirect chain of
        # aliases.
        HintPepMetadata(
            hint=AliasPep585RecursiveTopT[str],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # List of set of string constants.
                PithSatisfiedMetadata([{
                    '#Over the hills', 'at every nightfall went',}]),
                # List of set of byte string constants.
                PithUnsatisfiedMetadata([{
                    b'Among the shepherds,' b"'twas believed ever,",}]),
                # List of list of set of string constants.
                PithSatisfiedMetadata([[{
                    'Never again saw', 'he the happy pens',}]]),
                # List of list of set of byte string constants.
                PithUnsatisfiedMetadata([[{
                    b'Whither his brethren,', b'bleating with content.',}]]),
                # List of list of list of set of string constants.
                PithSatisfiedMetadata([[[{
                    "Into o'er-hanging boughs,", 'and precious fruits.',}]]]),
                # List of list of list of set of byte string constants.
                #
                # Technically, this data structure violates this hint and
                # should thus be rejected rather than accepted. Pragmatically,
                # the type-checking code dynamically generated for recursive
                # type hints (which this is) bottoms out to deeply type-checking
                # *ONLY* a finite depth of nested containers: in this case, two.
                # Nested containers at deeper depths are quietly ignored. Doing
                # so induces false negatives like this (which is non-ideal) but
                # generates performant type-checking code (which is ideal).
                # Currently, performance supersedes false negatives. *shrugs*
                PithSatisfiedMetadata([[[{
                    b'And it had gloomy shades,', b'sequestered deep,',}]]]),
            ),
        ),

        # ................{ RECURSIVE ~ pep (484|604) : 1      }................
        # Unsubscripted type alias aliasing a PEP 604-compliant union over a
        # type variable and itself recursively.
        HintPepMetadata(
            hint=AliasPep484604Recursive1T,
            pep_sign=HintSignPep695TypeAliasUnsubscripted,
            is_type_typing=True,
            # PEP 695-compliant parametrized type aliases are parametrized by
            # type variables implicitly instantiated only "on the fly" by Python
            # itself. These variables are *NOT* explicitly defined and thus
            # *NOT* safely accessible here outside of these aliases.
            is_typeargs=True,
            is_typing=False,
            # This unsubscripted type alias is ignorable as follows:
            # * The type variable "T" parametrizing this alias maps to *NO*
            #   concrete hint.
            # * Unmapped type variables are semantically meaningless and thus
            #   ignorable.
            # * A union over one or more ignorable child hints is ignorable.
            is_ignorable=True,
        ),

        # Subscripted type alias aliasing a PEP 604-compliant union over a
        # type variable and itself recursively.
        HintPepMetadata(
            hint=AliasPep484604Recursive1T[str],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # String constant.
                PithSatisfiedMetadata(
                    'A heaven he lost erewhile: it must—it must'),
                # Byte string constant.
                PithUnsatisfiedMetadata(
                    b'Be of ripe progress--Saturn must be King.'),
            ),
        ),

        # ................{ RECURSIVE ~ pep (484|604) : 2      }................
        # Unsubscripted type alias aliasing a PEP 604-compliant union over a
        # type variable, a generic type hint recursively subscripted by this
        # same alias, and this alias itself recursively.
        HintPepMetadata(
            hint=AliasPep484604Recursive2T,
            pep_sign=HintSignPep695TypeAliasUnsubscripted,
            is_type_typing=True,
            # PEP 695-compliant parametrized type aliases are parametrized by
            # type variables implicitly instantiated only "on the fly" by Python
            # itself. These variables are *NOT* explicitly defined and thus
            # *NOT* safely accessible here outside of these aliases.
            is_typeargs=True,
            is_typing=False,
            # This unsubscripted type alias is ignorable as follows:
            # * The type variable "T" parametrizing this alias maps to *NO*
            #   concrete hint.
            # * Unmapped type variables are semantically meaningless and thus
            #   ignorable.
            # * A union over one or more ignorable child hints is ignorable.
            is_ignorable=True,
        ),

        # Subscripted type alias aliasing a PEP 604-compliant union over a
        # type variable, a generic type hint recursively subscripted by this
        # same alias, and this alias itself recursively.
        HintPepMetadata(
            hint=AliasPep484604Recursive2T[str],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # String constant.
                PithSatisfiedMetadata(
                    'Yes, there must be a golden victory;'),
                # List of string constants.
                PithSatisfiedMetadata(
                    ['There must be Gods thrown down, and trumpets blown',]),
                # Byte string constant.
                PithUnsatisfiedMetadata(
                    b'Of triumph calm, and hymns of festival'),
                # List of byte string constants.
                PithUnsatisfiedMetadata(
                    [b'Upon the gold clouds metropolitan,']),
            ),
        ),

        # ................{ RECURSIVE ~ pep (484|604) : chain  }................
        # Unsubscripted type alias aliasing a PEP 604-compliant union over one
        # or more arbitrary types *AND* another type alias itself aliasing a
        # PEP 604-compliant union over this same alias, inducing recursion by an
        # indirect chain of aliases.
        HintPepMetadata(
            hint=AliasPep484604RecursiveTopT,
            pep_sign=HintSignPep695TypeAliasUnsubscripted,
            is_type_typing=True,
            # PEP 695-compliant parametrized type aliases are parametrized by
            # type variables implicitly instantiated only "on the fly" by Python
            # itself. These variables are *NOT* explicitly defined and thus
            # *NOT* safely accessible here outside of these aliases.
            is_typeargs=True,
            is_typing=False,
            piths_meta=(
                # Byte string constant.
                PithSatisfiedMetadata(
                    b'Voices of soft proclaim, and silver stir'),
                # Integer constant.
                PithSatisfiedMetadata(
                    len('Of strings in hollow shells; and there shall be')),
                # Set of byte string constants.
                PithSatisfiedMetadata(
                    {b'Beautiful things made new, for the surprise',}),
                # Dictionary mapping integer constants to sets of booleans.
                PithSatisfiedMetadata({
                    len('Of the sky-children; I will give command:'): {True,},
                }),
                # List of set of byte string constants.
                PithSatisfiedMetadata(
                    [{b'Thea! Thea! Thea! where is Saturn?"',},]),
                # String constant.
                PithUnsatisfiedMetadata(
                    'This passion lifted him upon his feet,'),
                # Set of string constants.
                PithUnsatisfiedMetadata(
                    {'And made his hands to struggle in the air,',}),
                # Dictionary mapping string constants to sets of booleans.
                PithUnsatisfiedMetadata({
                    'His Druid locks to shake and ooze with sweat,': {False,},
                }),
                # List of set of string constants.
                PithUnsatisfiedMetadata(
                    [{'His eyes to fever out, his voice to cease.',},]),
            ),
        ),

        # Subscripted type alias aliasing a PEP 604-compliant union over one or
        # more arbitrary types *AND* another type alias itself aliasing a PEP
        # 604-compliant union over this same alias, inducing recursion by an
        # indirect chain of aliases.
        HintPepMetadata(
            hint=AliasPep484604RecursiveTopT[str],
            pep_sign=HintSignPep695TypeAliasSubscripted,
            is_pep585_builtin_subbed=True,
            piths_meta=(
                # Byte string constant.
                PithSatisfiedMetadata(
                    b"He stood, and heard not Thea's sobbing deep;"),
                # Integer constant.
                PithSatisfiedMetadata(
                    len("A little time, and then again he snatch'd")),
                # Set of integer constants.
                PithSatisfiedMetadata(
                    {len('Utterance thus.—"But cannot I create?'),}),
                # Dictionary mapping integer to string constants.
                PithSatisfiedMetadata({
                    42: 'Cannot I form? Cannot I fashion forth'}),
                # List of set of integer constants.
                PithSatisfiedMetadata(
                    [{len('Another world, another universe,'),},]),
                # Complex constant.
                PithUnsatisfiedMetadata(72+90j),
                # Set of complex constants.
                PithUnsatisfiedMetadata({58+41j,}),
                # Dictionary mapping complex constants to sets of booleans.
                PithUnsatisfiedMetadata({66+27j: {False,},}),
                # List of set of complex constants.
                PithUnsatisfiedMetadata([{31+78j},]),
            ),
        ),
    ))

    # ..................{ RETURN                             }..................
    # Return this list of all PEP-specific type hint metadata.
    return hints_piths_pep_meta
