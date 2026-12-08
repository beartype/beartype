#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
**Beartype.**

For :pep:`8` compliance, this namespace exposes a subset of the metadata
constants published by the :mod:`beartype.meta` submodule. These metadata
constants are commonly inspected (and thus expected) by external automation.
'''

# ....................{ TODO                               }....................
#FIXME: Consider significantly expanding the above module docstring, assuming
#Zensical presents this module in its generated frontmatter.

# ....................{ IMPORTS                            }....................
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
# CAUTION: Explicitly list *ALL* public attributes imported below in the
# "__all__" list global declared below to avoid linter complaints.
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
# CAUTION: To avoid polluting the public module namespace, external attributes
# should be locally imported at module scope *ONLY* under alternate private
# names (e.g., "from argparse import ArgumentParser as _ArgumentParser" rather
# than merely "from argparse import ArgumentParser").
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

# ....................{ IMPORTS ~ early                    }....................
# Note that the *ONLY* submodule safely importable from at this early time is
# the safe private "beartype._metaverse" submodule. All other modules and
# packages (including both standard Python modules and packages as well as the
# public "beartype.meta" submodule) should be assumed to be unsafe. See the
# private "beartype._metaverse" submodule for further commentary.
from beartype._metaverse import (
    VERSION as _VERSION,
    VERSION_PARTS as _VERSION_PARTS,
)

# ....................{ GLOBALS                            }....................
__version__ = _VERSION
'''
Human-readable package version as a ``.``-delimited string.

For :pep:`8` compliance, this specifier has the canonical name ``__version__``
rather than that of a typical global (e.g., ``VERSION_STR``).

Note that this is the canonical version specifier for this package. Indeed, the
top-level ``pyproject.toml`` file dynamically derives its own ``version`` string
from this string global.

See Also
--------
pyproject.toml
   The Hatch-specific ``[tool.hatch.version]`` subsection of the top-level
   ``pyproject.toml`` file, which parses its version from this string global.
'''


__version_info__ = _VERSION_PARTS
'''
Machine-readable package version as a tuple of integers.

For :pep:`8` compliance, this specifier has the canonical name
``__version_info__`` rather than that of a typical global (e.g.,
``VERSION_PARTS``).
'''

# ....................{ IMPORTS ~ late : beartype          }....................
# Import from the standard Python library *AFTER* initializing this submodule
# above but *BEFORE* importing from any further "beartype" subpackages or
# submodules below, thus validating the active Python interpreter to satisfy
# our requirements.

#FIXME: If this ever becomes too annoying to maintain, note that an LLM came up
#with a fascinating alternative that does *NOT* require any of this "sys" filter
#machinery. Instead, it hackily catches and ignores the weirdo
#"ImportCycleError" exception raised by the spurious "beartype.claw" failure.
#While clever, that approach looks kinda sus af, honestly. The approach taken
#below is definitely the "official" way to do this sort of thing, which probably
#makes it more robust against internal CPython refactoring. See also the
#aforementioned LLM PR for the hacky alternative:
#    https://github.com/beartype/beartype/pull/777/changes
def _init_pep810() -> None:
    '''
    Explicitly guard this package against the non-default ``"all"`` value for
    the :pep:`810`-compliant ``${PYTHON_LAZY_IMPORTS}`` environment variable.

    Note that this this guard *must* be instated *before* importing from any
    other :mod:`beartype`-specific subpackage or submodule below. Until this
    guard is instated, *all* other imports are considered harmful. After this
    guard is instated, *all* other imports are considered safe.

    :mod:`beartype` disapproves of shadow madness that wastes everyone's time.
    :mod:`beartype` understands that no one cares (or read this). Mayhap the
    :mod:`beartype` "doth protest too much" -- or mayhap humanity internalized
    so much shadow madness over so many centuries that we're all habitually numb
    to the daily increases in shadow madness now.

    PEP 810: "Because apparently we hate ourselves that much."

    See Also
    --------
    https://github.com/beartype/beartype/issues/776
        Issue resolved by this guard.
    '''

    # ....................{ VERSION                        }....................
    # Attempt to dynamically retrieve the PEP 810-compliant filter setter
    # function first introduced into the standard "sys" module by CPython 3.15.
    # Since this early-time _main() function *CANNOT* safely import from the
    # "beartype._util" subpackage (as evidenced by the "beartype._util"
    # submodule explicitly guarded against below), this circuity prevails! \o/
    import sys
    set_lazy_imports_filter = getattr(sys, 'set_lazy_imports_filter', None)

    # If this filter setter does *NOT* exist, the active Python interpreter
    # fails to support PEP 810 and thus targets Python <= 3.14. In this case,
    # silently reduce to a noop.
    if set_lazy_imports_filter is None:
        return
    # Else, this interpreter supports PEP 810 and thus targets Python >= 3.15.

    # ....................{ IMPORTS                        }....................
    # Defer PEP 810-specific imports until validating that this interpreter
    # supports PEP 810.
    from sys import get_lazy_imports_filter  # type: ignore[attr-defined,import-not-found]

    # ....................{ CONSTANTS                      }....................
    # Frozen set of all PEP 810-hostile submodules (i.e., submodules that do
    # *NOT* support implicit lazy module loading when the "beartype" package is
    # imported under the "PYTHON_LAZY_IMPORTS=all" environment variable).
    _BEARTYPE_PEP810_HOSTILE_TRG_MODULE_NAMES = frozenset((
        # ....................{ STANDARD                   }....................
        # Standard PEP 810-hostile submodules supplied with Python's standard
        # library.
        #
        # This set was constructed by LLMs, which also sucks, because I have
        # *NO* idea how LLMs uncovered this exact set and therefore also have
        # *NO* idea how I or anyone else can uncover this set in the future.
        # Actually, I do have a slim idea of how this set can be recovered... in
        # theory, anyway. Why? Because of how this set differs from the set of
        # beartype-specific PEP 810-hostile submodules listed below. When the
        # the "PYTHON_LAZY_IMPORTS=all" environment variable is set, if:
        # * Any of *THOSE* submodules are omitted, "beartype.claw" import hooks
        #   raise the standard "ImportCycleError" exception traceback.
        # * Any of *THESE* submodules are omitted, however, "beartype.claw"
        #   import hooks *INFINITELY LOOP*. Yeah. It's that bad. When that
        #   happens, manually terminating the active Python process (e.g., via
        #   <Ctrl-c>) *SHOULD* raise a standard "KeyboardInterrupt" exception
        #   whose traceback uncovers this set.
        #
        # See also this PR, which initially uncovered this set:
        #     https://github.com/beartype/beartype/pull/780

        #FIXME: Almost done. Now, we just need to:
        #* Unit test this up!
        #* Additionally implement the "ImportCycleError" protection from:
        #      https://github.com/beartype/beartype/issues/776
        #  Why? Because this madness is just *WAAAAAAAAAAAAAAY* too fragile.
        #  Implementing the additional protection at #776 gives us at least two
        #  layers of shielding against this gamma irradiation. What madness...
        #FIXME: Actually, this is nonsense. Right? Like, *SERIOUSLY*. This is
        #nonsense that could even blow up other packages, if we've incorrectly
        #implemented the filter chaining we perform below, which we might have.
        #The best is the only alternative: do what #776 originally suggested,
        #which is what we should've done originally. This whole
        #sys.get_lazy_imports_filter() API is nonsense and, frankly, does *NOT*
        #work at all for import hooks. It is what it is. Comment out *ALL* of
        #this logic, preserved for a future rainy day. Because rain *WILL* come.

        # The BeartypeSourceFileLoader.get_code() method defined by our private
        # "beartype.claw._importlib._clawimpfileloader" submodule monkey-patches
        # the standard importlib.util.cache_from_source() function with a
        # beartype-specific improvement that augments the currently imported
        # module with automated type-checking. "PYTHON_LAZY_IMPORTS=all" lazily
        # defers the resolution of the critical "from importlib.util import
        # cache_from_source as cache_from_source_original" import performed by
        # our private "beartype.claw._importlib.clawimpcache" until *AFTER* the
        # BeartypeSourceFileLoader.get_code() method monkey-patches that method.
        # That causes the reference to the cache_from_source_original() function
        # internally called by that monkey-patch to lazily resolve to that
        # monkey-patch instead, thus inducing infinite recursion.
        #
        # Truly, "PYTHON_LAZY_IMPORTS=all" is hell.
        'importlib.util',

        # ....................{ BEARTYPE                   }....................
        # Beartype-specific PEP 810-hostile submodules.
        #
        # This set was constructed by inspection of "ImportCycleError" exception
        # tracebacks raised by the "test_claw_extraprocess_executable_package()"
        # unit test, which sucked. Gotta be honest.
        'beartype.claw._clawtest',
        'beartype._data.shame.module.datashamemodclaw',
        'beartype._util.module.utilmodinitted',
    ))

    # ....................{ LOCALS                         }....................
    # Previous third-party lazy import callback filter if an external
    # third-party instated such a callback *OR* "None" otherwise (i.e., if *NO*
    # third-party instated such a callback).
    #
    # Note that the standard "sys" API for managing such filters is profoundly
    # deficient -- officially supporting only *ONE* such filter (rather than a
    # list of zero or more such filters). To prevent the filter instated below
    # from maliciously overriding this prior filter, we store this filter here
    # and then piggyback the filter we define below onto this filter.
    filter_external_lazy_imports = get_lazy_imports_filter()

    # ....................{ CLOSURES                       }....................
    def filter_beartype_lazy_imports(
        src_module_name: str,
        trg_module_name: str,
        trg_from_attr_names: tuple[str, ...] | None,
    ) -> bool:
        '''
        :pep:`810`-compliant **lazy import callback filter** (i.e., closure
        called by standard :mod:`importlib` machinery on *every* importation if
        some user globally enables lazy imports, returning :data:`True` only if
        this filter permits this importation to be lazily deferred).

        Parameters
        ----------
        src_module_name : str
            Fully-qualified name of the source module performing this import.
        trg_module_name : str
            Fully-qualified name of the target module being imported.
        trg_from_attr_names : tuple[str, ...] | None
            Either:

            * If this import is of the form ``from ... import ...``, a non-empty
              tuple of the unqualified basenames of all attributes being
              imported from that target module into that source module.
            * Else, :data:`None`.

        Returns
        -------
        bool
            Either:

            * If the target module being imported is :pep:`810`-hostile (i.e.,
              is in the ``_BEARTYPE_PEP810_HOSTILE_TRG_MODULE_NAMES`` frozen
              set accessible to this closure), :data:`False`.
            * Else, :data:`True`.
        '''
        # assert isinstance(src_module_name, str), (
        #     f'{repr(src_module_name)} not string.')
        assert isinstance(trg_module_name, str), (
            f'{repr(trg_module_name)} not string.')
        # assert (
        #     trg_from_attr_names is None or
        #     isinstance(trg_from_attr_names, tuple)
        # ), (f'{repr(trg_from_attr_names)} neither tuple nor None.')

        # If the fully-qualified name of the target module being imported is
        # PEP 810-hostile, force "importlib" machinery to import that module
        # eagerly rather than lazily.
        if trg_module_name in _BEARTYPE_PEP810_HOSTILE_TRG_MODULE_NAMES:
            # print(f'Ignoring PEP 810-hostile module import "{trg_module_name}"!')
            return False  # Import eagerly
        # Else, the fully-qualified name of the target module being imported is
        # possibly PEP 810-friendly (conditionally depending on whether an
        # external third-party previously instated a similar filter or not).
        # print(f'Accepting PEP 810-friendly lazy import "{trg_attr_name}"!')

        # Return either...
        return (
            # If *NO* external third-party previously instated a similar filter,
            # permit "importlib" machinery to import that module lazily;
            True
            if filter_external_lazy_imports is None else
            # Else, defer to this prior filter to avoid destroying that external
            # third-party. Thanks for nuffin', standard "sys" module. *sigh*
            #
            # Note that the names of these parameters are specific to that
            # third-party and thus effectively positional-only. Ergo, we
            # intentionally pass these parameters positionally. *moar sigh*
            filter_external_lazy_imports(
                src_module_name, trg_module_name, trg_from_attr_names)
        )

    # Instate our package-specific lazy import callback filter closure defined
    # above as Python's new global lazy import callback filter, silently
    # overriding any prior such filter instated by an external third-party.
    set_lazy_imports_filter(filter_beartype_lazy_imports)


# Explicitly guard this package against the non-default "all" value for
# the PEP 810-compliant "${PYTHON_LAZY_IMPORTS}" environment variable.
_init_pep810()

# Delete this private function to prevent accidental leakage to end users. Ugh!
del _init_pep810

# ....................{ IMPORTS ~ late : beartype          }....................
# Import from the "beartype" codebase *AFTER* both initializing this submodule
# *AND* explicitly guarding against the PEP 810-compliant
# "PYTHON_LAZY_IMPORTS=all" environment variable above, thus validating the
# active Python interpreter to yet again satisfy our requirements.

# Publicize the private @beartype._decor.beartype decorator as
# @beartype.beartype, preserving all implementation details as private.
from beartype._decor.decormain import (
    beartype as beartype,
)

# Publicize all top-level configuration attributes required to configure the
# @beartype.beartype decorator.
from beartype._conf.confmain import (
    BeartypeConf as BeartypeConf,
)
from beartype._conf.confenum import (
    BeartypeStrategy as BeartypeStrategy,
    BeartypeViolationVerbosity as BeartypeViolationVerbosity,
)
from beartype._conf.decorplace.confplaceenum import (
    BeartypeDecorPlace as BeartypeDecorPlace,
)
from beartype._util.kind.maplike.utilmapfrozen import (
    FrozenDict as FrozenDict,
)

# ....................{ GLOBALS ~ __all__                  }....................
__all__ = [
    'BeartypeConf',
    'BeartypeDecorPlace',
    'BeartypeStrategy',
    'BeartypeViolationVerbosity',
    'FrozenDict',
    'beartype',
    '__version__',
    '__version_info__',
]
'''
Special list global of the unqualified names of all public package attributes
explicitly exported by and thus safely importable from this package.

Caveats
-------
**This global is defined only for conformance with static type checkers,** a
necessary prerequisite for :pep:`561`-compliance. This global is *not* intended
to enable star imports of the form ``from beartype import *`` (now largely
considered a harmful anti-pattern by the Python community), although it
technically does the latter as well.

This global would ideally instead reference *only* a single package attribute
guaranteed *not* to exist (e.g., ``'STAR_IMPORTS_CONSIDERED_HARMFUL'``),
effectively disabling star imports. Since doing so induces spurious static
type-checking failures, we reluctantly embrace the standard approach. For
example, :mod:`mypy` emits an error resembling:

    error: Module 'beartype' does not explicitly export attribute 'beartype';
    implicit reexport disabled.
'''

# ....................{ DUNDERS                            }....................
def __getattr__(attr_name: str) -> object:
    '''
    Dynamically retrieve a deprecated attribute with the passed unqualified name
    from this submodule and emit a non-fatal deprecation warning on each such
    retrieval if this submodule defines this attribute *or* raise an exception
    otherwise.

    The Python interpreter implicitly calls this :pep:`562`-compliant module
    dunder function under Python >= 3.7 *after* failing to directly retrieve an
    explicit attribute with this name from this submodule. Since this dunder
    function is only called in the event of an error, neither space nor time
    efficiency are a concern here.

    Parameters
    ----------
    attr_name : str
        Unqualified name of the deprecated attribute to be retrieved.

    Returns
    -------
    object
        Value of this deprecated attribute.

    Warns
    -----
    DeprecationWarning
        If this attribute is deprecated.

    Raises
    ------
    AttributeError
        If this attribute is unrecognized and thus erroneous.
    '''

    # Isolate imports to avoid polluting the module namespace.
    from beartype._util.module.utilmoddeprecate import deprecate_module_attr

    # Package scope (i.e., dictionary mapping from the names to values of all
    # non-deprecated attributes defined by this package).
    attr_nondeprecated_name_to_value = globals()

    # If this deprecated attribute is the deprecated "beartype.abby" submodule,
    # forcibly import the non-deprecated "beartype.door" submodule aliased to
    # "beartype.abby" into this package scope. For efficiency, this package does
    # *NOT* unconditionally import and expose the "beartype.door" submodule
    # above. That submodule does *NOT* exist in the globals() dictionary
    # defaulted to above and *MUST* now be forcibly injected there.
    if attr_name == 'abby':
        from beartype import door
        attr_nondeprecated_name_to_value = {'door': door}
        attr_nondeprecated_name_to_value.update(globals())
    #FIXME: To support attribute-based deferred importation ala "lazy loading"
    #of heavyweight subpackages like "beartype.door" and "beartype.vale", it
    #looks like we'll need to manually add support here for that: e.g.,
    #    elif attr_name in {'cave', 'claw', 'door', 'vale',}:
    #        #FIXME: Dynamically import this attribute here... somehow. Certainly, if
    #        #such functionality does *NOT* exist, add it to the existing
    #        #"utilmodimport" submodule: e.g.,
    #        attr_value = import_module_attr(f'beartype.{attr_name}')
    #        attr_nondeprecated_name_to_value = {attr_name: attr_value}
    #FIXME: Revise docstring accordingly, please.
    #FIXME: Exhaustively test this, please. Because we'll never manage to keep
    #this in sync, we *ABSOLUTELY* should author a unit test that:
    #* Decides the set of all public subpackages of "beartype".
    #* Validates that each subpackage in this set is accessible as a
    #  "beartype.{subpackage_name}" attribute.

    # Else, this deprecated attribute is any other attribute.

    # Return the value of this deprecated attribute and emit a warning.
    return deprecate_module_attr(
        attr_deprecated_name=attr_name,
        attr_deprecated_name_to_nondeprecated_name={
            'BeartypeDecorationPosition': 'BeartypeDecorPlace',
            'BeartypeHintOverrides': 'FrozenDict',
            'abby': 'door',
        },
        attr_nondeprecated_name_to_value=attr_nondeprecated_name_to_value,
    )

# print('!!!!!!HERE!!!!!!')  # <-- don't ask
