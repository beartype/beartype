#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Project-wide :mod:`contextlib` utility unit tests.

This submodule unit tests the public API of the private
:mod:`beartype._util.api.standard.utilcontextlib` submodule.
'''

# ....................{ IMPORTS                            }....................
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
# WARNING: To raise human-readable test errors, avoid importing from
# package-specific submodules at module scope.
#!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

# ....................{ TESTS ~ getter                     }....................
def test_get_contextlib_contextmanager_filename_basename() -> None:
    '''
    Test the pair of related sibling
    :func:`beartype._util.api.standard.utilcontextlib.get_contextlib_contextmanager_filename_basename`
    and
    :func:`beartype._util.api.standard.utilcontextlib.get_contextlib_asynccontextmanager_filename_basename`
    getters.
    '''

    # ....................{ IMPORTS                        }....................
    # Defer test-specific imports.
    from beartype._util.api.standard.utilcontextlib import (
        get_contextlib_contextmanager_filename_basename,
        get_contextlib_asynccontextmanager_filename_basename,
    )

    # ....................{ LOCALS                         }....................
    # Values returned by these getters.
    contextlib_contextmanager_filename_basename = (
        get_contextlib_contextmanager_filename_basename())
    contextlib_asynccontextmanager_filename_basename = (
        get_contextlib_asynccontextmanager_filename_basename())

    # Tuple of these values to be iterated below.
    contextmanagers_filename_basename = (
        contextlib_contextmanager_filename_basename,
        contextlib_asynccontextmanager_filename_basename,
    )

    # ....................{ ASSERTS                        }....................
    # Assert these getters returns 2-tuples of non-empty strings as expected.
    for contextmanager_filename_basename in contextmanagers_filename_basename:
        assert isinstance(contextmanager_filename_basename, tuple)
        assert len(contextmanager_filename_basename) == 2
        assert isinstance(contextmanager_filename_basename[0], str)
        assert isinstance(contextmanager_filename_basename[1], str)
        assert contextmanager_filename_basename[0]
        assert contextmanager_filename_basename[1]
