# -*- coding: utf-8 -*-

from __future__ import unicode_literals, absolute_import

import copy
from functools import partial
from types import FunctionType

from ..common import *
from ..exceptions import *
from ..undefined import Undefined
from ..transforms import get_import_context

from .base import BaseType, TypeMeta

__all__ = ['calculated', 'serializable', 'Serializable']


def serializable(arg=None, **kwargs):
    """A serializable is a way to define dynamic serializable fields that are
    derived from other fields.

    >>> from schematics.models import serializable
    >>> class Location(Model):
    ...     country_code = StringType()
    ...     @serializable
    ...     def country_name(self):
    ...         return {'us': 'United States'}[self.country_code]
    ...
    >>> location = Location({'country_code': 'us'})
    >>> location.serialize()
    {'country_name': 'United States', 'country_code': 'us'}
    >>>
    :param type:
        A custom subclass of `BaseType` for enforcing a certain type
        on serialization.
    :param serialized_name:
        The name of this field in the serialized output.
    """
    pass




class Serializable(object):

    def __init__(self, fget, type, fset=None):
        self.type = type
        self.fget = fget
        self.fset = fset

    def __getattr__(self, name):
        return getattr(self.type, name)

    def __get__(self, instance, cls):
        if instance is None:
            return self
        else:
            value = self.fget(instance)
            if value is Undefined:
                raise UndefinedValueError(instance, self.name)
            else:
                return value

    def __set__(self, instance, value):
        if self.fset is None:
            raise AttributeError("can't set attribute %s" % self.name)
        value = self.type.pre_setattr(value)
        self.fset(instance, value)



    def __deepcopy__(self, memo):
        return self.__class__(self.fget, type=copy.deepcopy(self.type), fset=self.fset)

    def __repr__(self):
        type_ = "%s(%s) instance" % (self.__class__.__name__, self._repr_info() or '')
        model = " on %s" % self.owner_model.__name__ if self.owner_model else ''
        field = " as '%s'" % self.name if self.name else ''
        return "<%s>" % (type_ + model + field)


if PY2:
    # Python 2 names cannot be unicode
    __all__ = [n.encode('ascii') for n in __all__]
