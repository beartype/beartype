#!/usr/bin/env python3
# --------------------( LICENSE                            )--------------------
# Copyright (c) 2014-2026 Beartype authors.
# See "LICENSE" for further details.

'''
Project-wide **shell** (i.e., external low-level command-line environment
encapsulating the active Python interpreter as a parent process of this
interpreter) utilities.

This private submodule is *not* intended for importation by downstream callers.
'''

# ....................{ IMPORTS                            }....................
from beartype._data.typing.datatyping import DictStrToAny
from os import environ

# ....................{ GETTERS                            }....................
get_shell_var_value_or_none = environ.get
'''
String value of the shell environment variable with the passed name if the
parent shell defines this variable *or* :data:`None` otherwise (i.e., if the
parent shell does *not* define this variable).

Caveats
-------
**This getter is a human-readable alias of the comparable**
:func:`os.getenv` **function and** :meth:`os.environ.get` **method.** This
getter exists only for disambiguity and clarity. This getter is *not* an alias
of the :meth:`os.environ.__getitem__` dunder method, which raises a
:exc:`KeyError` exception rather than returns :data:`None` if the parent shell
fails to define this variable.

See Also
--------
https://stackoverflow.com/a/41626355/2809027
    StackOverflow answer strongly inspiring this alias.
'''

# ....................{ PERMUTE                            }....................
#FIXME: Unit test us up, please. *sigh*
def permute_shell_vars(**kwargs) -> DictStrToAny:
    '''
    New dictionary mapping from the names to values of all existing shell
    environment variables exported to the active Python interpreter, safely
    permuted to additionally merge the names to values of all passed shell
    environment variables into the returned dictionary *without* unsafely
    modifying the global dictionary of these environment variables.

    Parameters
    ----------
    All passed keyword parameters are merged into the returned dictionary such
    that, for the name and value of each passed keyword parameter:

    * If that name is that of an existing environment variable, the passed value
      silently overrides the prior value of that environment variable.
    * Else, a new environment variable with that name and value is set.

    Returns
    -------
    dict[str, Any]
        New shell environment permuted from the passed variables.
    '''

    # One-liner of hopes and dreams!
    permuted_shell_vars = dict(environ, **kwargs)
    # permuted_shell_vars = environ.copy()
    # permuted_shell_vars.update(kwargs)
    # print(f'permuted_shell_vars: {permuted_shell_vars}')
    # print(f'kwargs: {kwargs}')
    return permuted_shell_vars
