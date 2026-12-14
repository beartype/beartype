#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
:mod:`beartype.cave`-specific **abstract base classes (ABCs).**
'''

# ....................{ TODO                               }....................
#FIXME: *WOAH.* What is this ancient crufty madness!? None of this ad-hoc custom
#logic has any relevance in the modern PEP-standardized "typing" ecosystem
#*WHATSOEVER*. However clever, the non-standard "BoolType" protocol is only
#leveraged *ONCE* in the entire codebase: by the equally non-standard
#"beartype.cave.BoolOrNumberTypes" tuple. This is obsolete insanity.
#
#Publicly deprecate *ALL* of this ridiculousness whenever time permits by:
#* Defining a new __getattr__() dunder method in the "beartype.cave.__init__"
#  submodule which then deprecates the following non-standard attributes:
#  * "BoolOrNumberTypes".
#  * "ScalarTypes".

# ....................{ IMPORTS                            }....................
from beartype.typing import Protocol

# ....................{ SUPERCLASSES                       }....................
class BoolType(Protocol):
    '''
    :pep:`544`-compliant **boolean protocol** matching *any* object defining the
    ``__bool__()`` dunder method and thus reducible in boolean contexts like
    ``if`` conditionals to either :data:`True` or :data:`False`.

    This type matches:

    * **Builtin booleans** (i.e., instances of the standard :class:`bool` class
      implemented in low-level C).
    * **NumPy booleans** (i.e., instances of the :class:`numpy.bool_` class
      implemented in low-level C and Fortran) if :mod:`numpy` is importable.

    Usage
    -----
    Non-standard boolean types like NumPy booleans are typically *not*
    interoperable with the standard standard :class:`bool` type. In particular,
    it is typically *not* the case, for any variable ``my_bool`` of
    non-standard boolean type and truthy value, that either ``my_bool is True``
    or ``my_bool == True`` yield the desired results. Rather, such variables
    should *always* be coerced into the standard :class:`bool` type before
    being compared -- either:

    * Implicitly (e.g., ``if my_bool: pass``).
    * Explicitly (e.g., ``if bool(my_bool): pass``).

    Caveats
    -------
    **There exists no abstract base class governing booleans in Python.**
    Although various Python Enhancement Proposals (PEPs) were authored on the
    subject, all were rejected as of this writing. Instead, this type trivially
    implements an ad-hoc abstract base class (ABC) detecting objects satisfying
    the boolean protocol via structural subtyping. Although no actual
    real-world classes subclass this :mod:`beartype`-specific ABC, the
    detection implemented by this ABC suffices to match *all* boolean types.

    See Also
    --------
    :class:`beartype.cave.ContainerType`
        Further details on structural subtyping.
    '''

    def __bool__(self) -> bool: ...
