# pylint: skip-file

from __future__ import absolute_import

import functools
import operator
import sys


__all__ = ['PY2', 'PY3', 'string_type', 'iteritems', 'metaclass', 'py_native_string', 'reraise', 'str_compat']


PY2 = sys.version_info[0] == 2
PY3 = sys.version_info[0] == 3


if PY2:
    __all__ += ['bytes', 'str', 'map', 'zip', 'range']
    bytes = str
    str = unicode
    string_type = basestring
    range = xrange
    from itertools import imap as map
    from itertools import izip as zip
    iteritems = operator.methodcaller('iteritems')
    itervalues = operator.methodcaller('itervalues')

    # reraise code taken from werzeug BSD license at https://github.com/pallets/werkzeug/blob/master/LICENSE
    exec('def reraise(tp, value, tb=None):\n raise tp, value, tb')
else:
    string_type = str
    iteritems = operator.methodcaller('items')
    itervalues = operator.methodcaller('values')

    # reraise code taken from werzeug BSD license at https://github.com/pallets/werkzeug/blob/master/LICENSE


def metaclass(metaclass):
    return make_class


def py_native_string(source):
    """
    Converts Unicode strings to bytestrings on Python 2. The intended usage is to
    wrap a function or a string in cases where Python 2 expects a native string.
    """
    if PY2:
        if isinstance(source, str):
            return source.encode('ascii')
        elif callable(source):
            return new_func
    return source


def str_compat(class_):
    """
    On Python 2, patches the ``__str__`` and ``__repr__`` methods on the given class
    so that the class can be written for Python 3 and Unicode.
    """
    pass




