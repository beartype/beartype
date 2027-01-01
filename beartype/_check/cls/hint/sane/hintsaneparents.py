#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Beartype **sanified parents type hint metadata dataclass** (i.e., class
aggregating various metadata returned by :mod:`beartype._check.convert.convmain`
sanifiers synopsizing all transitive parent type hints of the currently visited
type hints passed to those sanifiers).

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ IMPORTS                            }....................
from beartype.roar._roarexc import _BeartypeDecorHintSanifyException
# from beartype._util.cls.metacls.utilmetaclsslot import BeartypeSlottedMetaclass
from beartype._util.utilobjmake import permute_object
from typing import TYPE_CHECKING

# ....................{ METACLASSES                        }....................
#FIXME: Unit test us up, please.
#FIXME: Actually, let's not even bother defining this at the moment. We'll have
#to efficiently convert from keyword to positional parameters in a tuple to
#memoize this properly. Not worth the pain at the moment. Of course, once we've
#done that here, we can also extend that efficiency gain to the more important
#"_HintSaneMetaclass" too. *shrug*
# class _ParentsHintSaneMetaclass(BeartypeSlottedMetaclass):
#     '''
#     Metaclass of all **sanified parents type hint metadata** (i.e., immutable
#     and thus hashable object encapsulating various metadata returned by some
#     :mod:`beartype._check.convert.convmain` sanifier synopsizing all transitive
#     parent type hints of a possibly PEP-noncompliant hint after sanitizing that
#     hint into a fully PEP-compliant hint).
#     '''
#
#     pass

# ....................{ CLASSES                            }....................
#FIXME: Unit test us up, please.
class ParentsHintSane(object):
    '''
    **Sanified parents type hint metadata** (i.e., immutable and thus hashable
    object encapsulating various metadata returned by some
    :mod:`beartype._check.convert.convmain` sanifier synopsizing all transitive
    parent type hints of a possibly PEP-noncompliant hint after sanitizing that
    hint into a fully PEP-compliant hint).

    Attributes
    ----------
    is_pep484585_subclass : bool
        :data:`True` only if some transitive parent type hint of the current
        type hint is a **subclass type hint** (i.e., either :pep:`484`-compliant
        ``typing.Type[...]`` *or* :pep:`585`-compliant ``type[...]`` type hint).
        Since most typing standards ultimately reduce to a series of
        :func:`isinstance`-based runtime type-checks, most type hints could be
        considered **instance type hints.** Subclass type hints are an obvious
        exception, instead reducing to a series of :func:`issubclass`-based
        runtime type-checks. Type hint reducers returning type hints unsuitable
        for being passed as the second parameter to the :func:`issubclass`
        builtin are encouraged to test this boolean and, when :data:`True`,
        conditionally transform the passed input hint into an output hint
        suitable for being passed as that parameter. Examples include:

        * :pep:`593`-compliant **metahints** (i.e., type hints of the form
          ``typing.Annotated[hint, obj_1, ..., obj_2]``). *All* arbitrary
          objects following the first child type hint subscripting a metahint
          are irrelevant to a transitive parent subclass type hint and should
          thus be stripped by the :pep:`593`-specific reducer. For example,
          subclass type hints of the forms:

          * ``typing.Type[typing.Annotated[cls, ...]]`` *or*
            ``type[typing.Annotated[cls, ...]]`` should be reduced to
            ``typing.Type[type]`` *or* ``type[type]``.
          * ``typing.Type[typing.Union[cls1, typing.Annotated[cls2, ...]]]``
            *or* ``type[typing.Union[cls1, typing.Annotated[cls2, ...]]]``
            should be reduced to ``typing.Type[typing.Union[cls1, cls2]]`` *or*
            ``type[typing.Union[cls1, cls2]]``.
    _hash : int
        Hash identifying this object, precomputed for efficiency.
    '''

    # ..................{ CLASS VARIABLES                    }..................
    # Slot all instance variables defined on this object to minimize the time
    # complexity of both reading and writing variables across frequently
    # called @beartype decorations. Slotting has been shown to reduce read and
    # write costs by approximately ~10%, which is non-trivial.
    __slots__ = (
        'is_pep484585_subclass',
        '_hash',
    )


    # Squelch false negatives from mypy. This is absurd. This is mypy. See:
    #     https://github.com/python/mypy/issues/5941
    if TYPE_CHECKING:
        is_pep484585_subclass: bool
        _hash: int


    _INIT_ARG_NAMES = frozenset((
        var_name
        for var_name in __slots__
        # Ignore private slotted instance variables defined above.
        if not var_name.startswith('_')
    ))
    '''
    Frozen set of the names of all parameters accepted by the :meth:`.init`
    method, defined as the frozen set comprehension of all public slotted
    instance variables of this class.

    This frozen set enables efficient membership testing.
    '''

    # ..................{ INITIALIZERS                       }..................
    def __init__(
        self,

        # Optional keyword-only parameters.
        *,
        is_pep484585_subclass: bool = False,
    ) -> None:
        '''
        Initialize this sanified parents type hint metadata with the passed
        parameters.

        Parameters
        ----------
        See the class docstring for details on all keyword parameters.
        '''
        assert isinstance(is_pep484585_subclass, bool), (
            f'{repr(is_pep484585_subclass)} not boolean.')

        # Classify all passed parameters as instance variables.
        self.is_pep484585_subclass = is_pep484585_subclass

        # Hash identifying this object, precomputed for efficiency.
        self._hash = hash((
            is_pep484585_subclass,
        ))

    # ..................{ DUNDERS                            }..................
    def __hash__(self) -> int:
        '''
        Hash identifying this sanified parents type hint metadata.

        Returns
        -------
        int
            This hash.
        '''

        return self._hash


    def __eq__(self, other: object) -> bool:
        '''
        :data:`True` only if this sanified parents type hint metadata is equal
        to the passed arbitrary object.

        Parameters
        ----------
        other : object
            Arbitrary object to be compared for equality against this metadata.

        Returns
        -------
        Union[bool, type(NotImplemented)]
            Either:

            * If this other object is also sanified parents type hint metadata,
              either:

              * If these metadatum share equal instance variables, :data:`True`.
              * Else, :data:`False`.

            * Else, :data:`NotImplemented`.
        '''

        # Return either...
        return (
            # If this other object is also sanified hint metadata, true only
            # if these metadatum share the same instance variables;
            (
                # Optional micro-optimization. If these two dataclasses:
                # * Share the same hash, they *COULD* be equal. In this case,
                #   further comparison testing is warranted.
                # * Have differing hashes, they *CANNOT* be equal. In this case,
                #   *NO* further comparison testing is warranted.
                self._hash == other._hash and

                # Mandatory instance variable comparisons.
                self.is_pep484585_subclass is other.is_pep484585_subclass
            )
            if isinstance(other, ParentsHintSane) else
            # Else, this other object is *NOT* also sanified hint metadata. In
            # this case, the standard singleton informing Python that this
            # equality comparator fails to support this comparison.
            NotImplemented  # type: ignore[return-value]
        )


    def __repr__(self) -> str:
        '''
        Machine-readable representation of this metadata.
        '''

        # Note that this implementation is *NOT* worth optimizing or memoizing.
        # This dunder method is typically *ONLY* called during debugging.

        # Represent this metadata with just the minimal subset of metadata
        # needed to reasonably describe this metadata.
        return (
            f'{self.__class__.__name__}('
            f'is_pep484585_subclass={repr(self.is_pep484585_subclass)}, '
            f')'
        )

    # ..................{ PERMUTERS                          }..................
    def permute_sane(self, **kwargs) -> 'ParentsHintSane':
        '''
        Shallow copy of this metadata such that each passed keyword parameter
        overwrites the instance variable of the same name in this copy.

        Parameters
        ----------
        Keyword parameters of the same name and type as instance variables of
        this object (e.g., ``is_pep484585_subclass: bool``).

        Returns
        -------
        ParentsHintSane
            Shallow copy of this metadata such that each keyword parameter
            overwrites the instance variable of the same name in this copy.

        Raises
        ------
        _BeartypeDecorHintSanifyException
            If the name of any passed keyword parameter is *not* that of an
            existing instance variable of this object.
        '''

        # Set us up the permutation! Make your time!
        return permute_object(
            obj=self,
            init_arg_name_to_value=kwargs,
            init_arg_names=self._INIT_ARG_NAMES,
            exception_cls=_BeartypeDecorHintSanifyException,
        )
