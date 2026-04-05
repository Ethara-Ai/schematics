
import warnings
import functools

from collections import OrderedDict

from .compat import iteritems
from .types.serializable import Serializable
from . import transforms


class SchematicsDeprecationWarning(DeprecationWarning):
    pass




class SchemaCompatibilityMixin(object):
    """Compatibility layer for previous deprecated Schematics Model API."""

    @property
    @deprecated
    def __name__(self):
        return self.name







class class_property(property):
    def __get__(self, instance, type=None):
        if instance is None:
            return super(class_property, self).__get__(type, type)
        return super(class_property, self).__get__(instance, type)


class ModelCompatibilityMixin(object):
    """Compatibility layer for previous deprecated Schematics Model API."""










class BaseErrorV1Mixin(object):

    @property
    @deprecated
    def messages(self):
        """ an alias for errors, provided for compatibility with V1. """
        pass


def patch_models():
    global models_Model
    from . import schema
    from . import models
    models_Model = models.Model
    class Model(ModelCompatibilityMixin, models.Model):
        __doc__ = models.Model.__doc__
    models.Model = Model
    models.ModelOptions = schema.SchemaOptions  # deprecated alias


def patch_schema():
    global schema_Schema
    from . import schema
    schema_Schema = schema.Schema
    class Schema(SchemaCompatibilityMixin, schema.Schema):
        __doc__ = schema.Schema.__doc__
    schema.Schema = Schema


def patch_exceptions():
    from . import exceptions
    exceptions.BaseError.messages = BaseErrorV1Mixin.messages
    exceptions.ModelConversionError = exceptions.DataError  # v1
    exceptions.ModelValidationError = exceptions.DataError  # v1
    exceptions.StopValidation = exceptions.StopValidationError  # v1


def patch_all():
    patch_schema()
    patch_models()
    patch_exceptions()
