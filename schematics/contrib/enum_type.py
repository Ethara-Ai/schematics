"""Type supporting native Python3 enum. It depends either on Py3.4+ or e.g. enum34.
"""
from __future__ import unicode_literals, absolute_import

try:
    from enum import Enum
except ImportError:
    pass

from ..exceptions import ConversionError
from ..translator import _
from ..types import BaseType
from ..compat import string_type


class EnumType(BaseType):
    """A field type allowing to use native enums as values.
    Restricts values to enum members and (optionally) enum values.
    `use_values` - if set to True allows do assign enumerated values to the field.

    >>> import enum
    >>> class E(enum.Enum):
    ...    A = 1
    ...    B = 2
    >>> from schematics import Model
    >>> class AModel(Model):
    ...    foo = EnumType(E)
    >>> a = AModel()
    >>> a.foo = E.A
    >>> a.foo.value == 1
    """
    MESSAGES = {
        'convert': _("Couldn't interpret '{0}' as member of {1}."),
    }

    def __init__(self, enum, use_values=False, **kwargs):
        """
        :param enum: Enum class to which restrict values assigned to the field.
        :param use_values: If true, also values of the enum (right-hand side) can be assigned here.
        Other args are passed to superclass.
        """
        self._enum_class = enum
        self._use_values = use_values
        super(EnumType, self).__init__(**kwargs)




