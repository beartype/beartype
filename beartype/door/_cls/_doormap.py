#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Beartype **Decidedly Object-Oriented Runtime-checking (DOOR) getters** (i.e.,
low-level callables introspecting metadata pertaining to high-level
:class:`beartype.door.TypeHint` wrappers).

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ IMPORTS                            }....................
from beartype.door._cls.doorabc import TypeHint
from beartype.door._cls.nonpep.doornonpepclass import ClassTypeHint
from beartype.door._cls.pep.doorpep484604union import UnionTypeHint
from beartype.door._cls.pep.doorpep586 import LiteralTypeHint
from beartype.door._cls.pep.doorpep589 import TypedDictTypeHint
from beartype.door._cls.pep.doorpep593 import AnnotatedTypeHint
from beartype.door._cls.pep.pep484.doorpep484any import AnyTypeHint
from beartype.door._cls.pep.pep484.doorpep484newtype import NewTypeTypeHint
from beartype.door._cls.pep.pep484.doorpep484none import NoneTypeHint
from beartype.door._cls.pep.pep484.doorpep484typevar import TypeVarTypeHint
from beartype.door._cls.doorsubbed import SubscriptedTypeHint
from beartype.door._cls.doorunsubbed import UnsubscriptedTypeHint
from beartype.door._cls.pep.pep484585.doorpep484585callable import (
    CallableTypeHint)
from beartype.door._cls.pep.pep484585.doorpep484585generic import (
    GenericTypeHint)
from beartype.door._cls.pep.pep484585.doorpep484585tuple import (
    TupleFixedTypeHint,
    TupleVariableTypeHint,
)
from beartype.roar import (
    BeartypeDoorNonpepException,
    # BeartypeDoorPepUnsupportedException,
)
from beartype._cave._cavefast import NoneType
from beartype._data.typing.datatypingport import Hint
from beartype._data.hint.sign.datahintsigncls import HintSign
from beartype._data.hint.sign.datahintsigns import (
    HintSignAnnotated,
    HintSignAny,
    HintSignCallable,
    HintSignLiteral,
    HintSignNewType,
    HintSignNone,
    HintSignPep484585GenericSubbed,
    HintSignPep484585GenericUnsubbed,
    HintSignTuple,
    HintSignPep484585TupleFixed,
    HintSignTypedDict,
    HintSignTypeVar,
)
from beartype._util.kind.maplike.utilmapfrozen import FrozenDict
from beartype._util.hint.pep.proposal.pep589 import is_hint_pep589
from beartype._util.hint.pep.utilpepget import (
    get_hint_pep_childs,
    get_hint_pep_origin_type_or_none,
)
from beartype._util.hint.pep.utilpepsign import get_hint_pep_sign_or_none
from beartype._util.hint.pep.utilpeptest import is_hint_pep_typing

# ....................{ GETTERS                            }....................
def get_typehint_subclass(hint: Hint) -> type[TypeHint]:
    '''
    Concrete :class:`TypeHint` subclass handling the passed low-level unwrapped
    PEP-compliant type hint if any *or* raise an exception otherwise.

    Parameters
    ----------
    hint : Hint
        Low-level type hint to be inspected.

    Returns
    -------
    type[TypeHint]
        Concrete subclass of the abstract :mod:`TypeHint` superclass handling
        this hint.

    Raises
    ------
    beartype.roar.BeartypeDoorNonpepException
        If this API does *not* currently support the passed hint.
    beartype.roar.BeartypeDecorHintPepSignException
        If the passed hint is *not* actually a PEP-compliant type hint.
    '''

    # ................{ REDUCTION                              }................
    # Reduce this hint to a more amenable form suitable for mapping to a
    # concrete "TypeHint" subclass if desired.
    #
    # Note that this reduction intentionally ignores the entire
    # "beartype._check.convert" subpackage. Although submodules of that
    # subpackage do perform various coercions, reductions, and sanitizations of
    # low-level PEP-compliant type hints, they do so only for the express
    # purpose of dynamic code generation. That subpackage is *NOT*
    # general-purpose and is, in fact, harmful in this context. Why? Because
    # that subpackage erodes the semantic meaning from numerous type hints that
    # this subpackage necessarily preserves.

    #FIXME: Although *NO* reductions are currently necessary, they certainly
    #could be at some future date. Let's preserve this subsection until then.

    # ..................{ LOCALS                             }..................
    # Sign uniquely identifying this hint if any *OR* "None" otherwise (i.e., if
    # this hint is either a valid PEP-noncompliant class, an invalid
    # PEP-noncompliant object *NEVER* likely to be supported by beartype, *OR* a
    # valid PEP-compliant hint currently unsupported by beartype).
    hint_sign = get_hint_pep_sign_or_none(hint)

    # Concrete "TypeHint" subclass to be returned.
    wrapper_subclass: type[TypeHint] = None  # type: ignore[assignment]

    # ..................{ SIGN                               }..................
    # If this hint is uniquely identified by a sign and is thus PEP-compliant...
    if hint_sign is not None:
        #FIXME: [SPEED] As a negligible optimization, globalize the
        #_HINT_SIGN_TO_TYPEHINT_SUBTYPE.get() method to avoid repeated lookups here.

        # Concrete "TypeHint" subclass superficially handling *ALL* hints
        # identified by this sign if any *OR* "None" otherwise (i.e., if *NO*
        # such subclass has been authored yet).
        wrapper_subclass = _HINT_SIGN_TO_TYPEHINT_SUBTYPE.get(hint_sign)  # type: ignore[assignment]
        # print(f'Mapping hint {hint} sign {hint_sign} to subclass {wrapper_subclass}...')

        # The unsubscripted "typing_extensions.TypedDict" factory also
        # bears this sign, but only actual typed dictionaries define fields.
        if wrapper_subclass is TypedDictTypeHint and not isinstance(hint, type):
            return UnsubscriptedTypeHint
        # Generic typed dictionaries bear a generic sign. Their origin is
        # still an invalid second argument to issubclass().
        elif wrapper_subclass is GenericTypeHint and is_hint_pep589(
            get_hint_pep_origin_type_or_none(hint, is_self_fallback=True)):
            return TypedDictTypeHint

        # If...
        if (
            # This hint is superficially handled by a catch-all subscripted
            # "TypeHint" subclass despite possibly being unsubscripted *AND*...
            wrapper_subclass in TYPEHINT_SUBTYPES_SUBSCRIPTED_CATCHALL and
            # This hint is unsubscripted...
            not get_hint_pep_childs(hint)
        ):
            # print('Here!')
            # This hint is more accurately handled by the catch-all
            # "UnsubscriptedTypeHint" subclass, which handles *ALL*
            # unsubscripted hints *NOT* handled by finer-grained subclasses.
            wrapper_subclass = UnsubscriptedTypeHint
        # Else, either this hint is not superficially handled by such a
        # catch-all or this hint is subscripted.
    # Else, this hint is *NOT* uniquely identified by a sign and is thus
    # PEP-noncompliant.

    # ..................{ TYPE                               }..................
    # If *NO* "TypeHint" subclass handling this hint has been authored yet, this
    # hint is either PEP-noncompliant *OR* PEP-compliant but currently
    # unsupported by the "TypeHint" API. In either case...
    if wrapper_subclass is None:
        # If this hint is a type...
        if isinstance(hint, type):
            # "TypeHint" subclass handling this type if any *OR* the catch-all
            # "ClassTypeHint" subclass, which handles *ALL* PEP-noncompliant
            # isinstanceable types *NOT* handled by finer-grained subclasses.
            wrapper_subclass = _HINT_TYPE_TO_TYPEHINT_SUBTYPE.get(
                hint, ClassTypeHint)
        # Else, this hint is *NOT* a type.
        #
        # If this hint is *NOT* published by the standard "typing" submodule,
        # this hint is *NOT* guaranteed to be a PEP-compliant hint currently
        # unsupported by beartype (e.g., "typing.TypedDict" instance). Since
        # this implies this hint to be a PEP-noncompliant object authored by
        # some third-party package unlikely to ever be supported by a concrete
        # "TypeHint" subclass implemented by us, raise an exception.
        elif not is_hint_pep_typing(hint):
            raise BeartypeDoorNonpepException(
                f'PEP-noncompliant type hint {repr(hint)} '
                f'currently unsupported by "beartype.door.TypeHint".'
            )
        # Else, this hint is published by the standard "typing" submodule and
        # thus guaranteed to be a PEP-compliant hint merely currently
        # unsupported by beartype (e.g., "typing.TypedDict" instance). In this
        # case, prefer the concrete "TypeHint" subclass handling all such hints.
        else:
            wrapper_subclass = UnsubscriptedTypeHint
        # print(f'[type fallback] hint: {repr(hint)}; sign: {repr(hint_sign)}; wrapper: {repr(wrapper_subclass)}')
    # Else, a "TypeHint" subclass handling this hint has been authored. Preserve
    # that subclass as is.

    # ..................{ RETURN                             }..................
    # Return this subclass.
    # print(f'Mapped hint {hint} sign {hint_sign} to subclass {wrapper_subclass}!')
    return wrapper_subclass

# ....................{ PRIVATE ~ globals : dict           }....................
# Further initialized below by the _init() function and thus intentionally *NOT*
# defined here to be a "FrozenDict".
_HINT_SIGN_TO_TYPEHINT_SUBTYPE: dict[HintSign, type[TypeHint]] = {
    # ....................{ PEP ~ 484                      }....................
    HintSignAny:                      AnyTypeHint,
    HintSignNewType:                  NewTypeTypeHint,
    HintSignNone:                     NoneTypeHint,
    HintSignTypeVar:                  TypeVarTypeHint,

    # ....................{ PEP ~ (484|585)                }....................
    HintSignCallable:                 CallableTypeHint,
    HintSignPep484585GenericSubbed:   GenericTypeHint,
    HintSignPep484585GenericUnsubbed: GenericTypeHint,
    HintSignPep484585TupleFixed:      TupleFixedTypeHint,
    HintSignTuple:                    TupleVariableTypeHint,

    # ....................{ PEP ~ 586                      }....................
    HintSignLiteral:                  LiteralTypeHint,

    # ....................{ PEP ~ 589                      }....................
    HintSignTypedDict:                TypedDictTypeHint,

    # ....................{ PEP ~ 593                      }....................
    HintSignAnnotated:                AnnotatedTypeHint,
}
'''
Dictionary mapping from each sign uniquely identifying PEP-compliant type hints
to the :class:`.TypeHint` subclass handling those hints.
'''


_HINT_TYPE_TO_TYPEHINT_SUBTYPE: FrozenDict[type, TypeHint] = FrozenDict({
    # ....................{ PEP ~ 484                      }....................
    # PEP 484 mandates that the type of the "None" singleton and that singleton
    # be equated as semantically equivalent.
    NoneType: NoneTypeHint,
})
'''
Dictionary mapping from each type uniquely identifying PEP-compliant type hints
to the :class:`.TypeHint` subclass handling those hints.
'''

# ....................{ PRIVATE ~ globals : set            }....................
TYPEHINT_SUBTYPES_SUBSCRIPTED_CATCHALL = frozenset((
    SubscriptedTypeHint,
    TupleVariableTypeHint,
))
'''
Frozen set of all **catch-all subscripted type hint subclasses** (i.e., concrete
:class:`.TypeHint` subclasses superficially assigned by the
:data:`._HINT_SIGN_TO_TYPEHINT_SUBTYPE` dictionary to *all* hints uniquely
identified by various signs, regardless of whether those hints are actually
subscripted or not).
'''

# ....................{ PRIVATE ~ initializers             }....................
def _init() -> None:
    '''
    Initialize this submodule.
    '''

    # ....................{ IMPORTS                        }....................
    # Isolate function-specific imports.
    from beartype._data.hint.sign.datahintsignmap import (
        HINT_SIGN_ORIGIN_ISINSTANCEABLE_TO_ARGS_LEN_RANGE)
    from beartype._data.hint.sign.datahintsignset import HINT_SIGNS_UNION

    # ....................{ INITIALIZE                     }....................
    # Fully initialize the "_HINT_SIGN_TO_TYPEHINT_SUBTYPE" global dictionary.
    #
    # For each sign in the dictionary mapping from signs uniquely identifying
    # type hint factories originating from isinstanceable types to the fixed
    # number of child type hints subscripting those factories...
    for hint_sign in HINT_SIGN_ORIGIN_ISINSTANCEABLE_TO_ARGS_LEN_RANGE.keys():
        # If this sign has *NOT* already been mapped to an existing "TypeHint"
        # subclass, map this sign to the catch-all "SubscriptedTypeHint"
        # subclass.
        if hint_sign not in _HINT_SIGN_TO_TYPEHINT_SUBTYPE:
            _HINT_SIGN_TO_TYPEHINT_SUBTYPE[hint_sign] = SubscriptedTypeHint
        # Else, this sign has already been mapped to an existing "TypeHint"
        # subclass. Preserve this mapping as is.

    # For each sign uniquely identifying a union, map this sign to the
    # union-specific "TypeHint" subclass.
    for hint_sign in HINT_SIGNS_UNION:
        _HINT_SIGN_TO_TYPEHINT_SUBTYPE[hint_sign] = UnionTypeHint

    # ....................{ MONKEY-PATCH                   }....................
    # Logic intentionally performed last *AFTER* initializing this dictionary
    # above. This logic typically monkey-patches items of this dictionary, yo!

    # For each concrete "TypeHint" subclass registered with this dictionary...
    for typehint_cls in _HINT_SIGN_TO_TYPEHINT_SUBTYPE.values():
        # If the unqualified basename of this subclass is prefixed by an
        # underscore, this subclass is private rather than public. In this case,
        # silently ignore this private subclass and continue to the next.
        if typehint_cls.__name__.startswith('_'):
            continue
        # Else, this subclass is public.

        # Sanitize the fully-qualified module name of this public subclass from
        # the private submodule declaring this subclass (e.g.,
        # "beartype.door._cls.pep.doorpep484604union.UnionTypeHint") to the public
        # "beartype.door" subpackage to both improve the readability of
        # exceptions and discourage users from violating privacy encapsulation.
        typehint_cls.__module__ = 'beartype.door'

# ....................{ MAIN                               }....................
# Initialize this submodule.
_init()
