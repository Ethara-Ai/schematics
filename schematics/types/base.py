# -*- coding: utf-8 -*-

from __future__ import unicode_literals, absolute_import


import copy
import datetime
import decimal
import itertools
import numbers
import random
import re
import string
import uuid
from collections import OrderedDict

from ..common import *
from ..exceptions import *
from ..translator import _
from ..undefined import Undefined
from ..util import listify
from ..validate import prepare_validator, get_validation_context

try:
    import typing
except ImportError:
    pass

try:
    from collections.abc import Iterable  # PY3
except ImportError:
    from collections import Iterable  # PY2


__all__ = [
    'BaseType', 'UUIDType', 'StringType', 'MultilingualStringType',
    'NumberType', 'IntType', 'LongType', 'FloatType', 'DecimalType',
    'HashType', 'MD5Type', 'SHA1Type', 'BooleanType', 'GeoPointType',
    'DateType', 'DateTimeType', 'UTCDateTimeType', 'TimestampType',
    'TimedeltaType']








_alphanumeric = string.ascii_letters + string.digits




_last_position_hint = -1
_next_position_hint = itertools.count()


class TypeMeta(type):

    """
    Meta class for BaseType. Merges `MESSAGES` dict and accumulates
    validator methods.
    """

    def __new__(mcs, name, bases, attrs):
        messages = {}
        validators = OrderedDict()

        for base in reversed(bases):
            if hasattr(base, 'MESSAGES'):
                messages.update(base.MESSAGES)

            if hasattr(base, "_validators"):
                validators.update(base._validators)

        if 'MESSAGES' in attrs:
            messages.update(attrs['MESSAGES'])

        attrs['MESSAGES'] = messages

        for attr_name, attr in attrs.items():
            if attr_name.startswith("validate_"):
                validators[attr_name] = 1
                attrs[attr_name] = prepare_validator(attr, 3)

        attrs["_validators"] = validators

        return type.__new__(mcs, name, bases, attrs)


@metaclass(TypeMeta)
class BaseType(object):

    """A base class for Types in a Schematics model. Instances of this
    class may be added to subclasses of ``Model`` to define a model schema.

    Validators that need to access variables on the instance
    can be defined be implementing methods whose names start with ``validate_``
    and accept one parameter (in addition to ``self``)

    :param required:
        Invalidate field when value is None or is not supplied. Default:
        False.
    :param default:
        When no data is provided default to this value. May be a callable.
        Default: None.
    :param serialized_name:
        The name of this field defaults to the class attribute used in the
        model. However if the field has another name in foreign data set this
        argument. Serialized data will use this value for the key name too.
    :param deserialize_from:
        A name or list of named fields for which foreign data sets are
        searched to provide a value for the given field.  This only effects
        inbound data.
    :param choices:
        A list of valid choices. This is the last step of the validator
        chain.
    :param validators:
        A list of callables. Each callable receives the value after it has been
        converted into a rich python type. Default: []
    :param serialize_when_none:
        Dictates if the field should appear in the serialized data even if the
        value is None. Default: None.
    :param messages:
        Override the error messages with a dict. You can also do this by
        subclassing the Type and defining a `MESSAGES` dict attribute on the
        class. A metaclass will merge all the `MESSAGES` and override the
        resulting dict with instance level `messages` and assign to
        `self.messages`.
    :param metadata:
        Dictionary for storing custom metadata associated with the field.
        To encourage compatibility with external tools, we suggest these keys
        for common metadata:
        - *label* : Brief human-readable label
        - *description* : Explanation of the purpose of the field. Used for
          help, tooltips, documentation, etc.
        - *example* : A concrete example of the field usage.
    """

    primitive_type = None
    native_type = None

    MESSAGES = {
        'required': _("This field is required."),
        'choices': _("Value ({0}) must be one of {1}."),
    }

    EXPORT_METHODS = {
        NATIVE: 'to_native',
        PRIMITIVE: 'to_primitive',
    }

    def __init__(self, required=False, default=Undefined, serialized_name=None,
                 choices=None, validators=None, deserialize_from=None,
                 export_level=None, serialize_when_none=None,
                 messages=None, metadata=None):
        super(BaseType, self).__init__()

        self.required = required
        self._default = default
        self.serialized_name = serialized_name
        if choices and (isinstance(choices, string_type) or not isinstance(choices, Iterable)):
            raise TypeError('"choices" must be a non-string Iterable')
        self.choices = choices
        self.deserialize_from = listify(deserialize_from)

        self.validators = [getattr(self, validator_name) for validator_name in self._validators]
        if validators:
            self.validators += (prepare_validator(func, 2) for func in validators)

        self._set_export_level(export_level, serialize_when_none)

        self.messages = dict(self.MESSAGES, **(messages or {}))
        self.metadata = metadata or {}
        self._position_hint = next(_next_position_hint)  # For ordering of fields

        self.name = None
        self.owner_model = None
        self.parent_field = None
        self.typeclass = self.__class__
        self.is_compound = False

        self.export_mapping = dict(
            (format, getattr(self, fname)) for format, fname in self.EXPORT_METHODS.items())

    def __repr__(self):
        type_ = "%s(%s) instance" % (self.__class__.__name__, self._repr_info() or '')
        model = " on %s" % self.owner_model.__name__ if self.owner_model else ''
        field = " as '%s'" % self.name if self.name else ''
        return "<%s>" % (type_ + model + field)


    def __call__(self, value, context=None):
        return self.convert(value, context)

    def __deepcopy__(self, memo):
        return copy.copy(self)


    def _setup(self, field_name, owner_model):
        """Perform late-stage setup tasks that are run after the containing model
        has been created.
        """
        pass









    def to_primitive(self, value, context=None):
        """Convert internal data to a value safe to serialize.
        """
        pass

    def to_native(self, value, context=None):
        """
        Convert untrusted data to a richer Python construct.
        """
        pass

    def validate(self, value, context=None):
        """
        Validate the field and return a converted value or raise a
        ``ValidationError`` with a list of errors raised by the validation
        chain. Stop the validation process from continuing through the
        validators by raising ``StopValidationError`` instead of ``ValidationError``.

        """
        pass





class UUIDType(BaseType):

    """A field that stores a valid UUID value.
    """

    primitive_type = str
    native_type = uuid.UUID

    MESSAGES = {
        'convert': _("Couldn't interpret '{0}' value as UUID."),
    }

    def __init__(self, **kwargs):
        # type: (...) -> uuid.UUID
        super(UUIDType, self).__init__(**kwargs)





class StringType(BaseType):

    """A Unicode string field."""

    primitive_type = str
    native_type = str
    allow_casts = (int, bytes)

    MESSAGES = {
        'convert': _("Couldn't interpret '{0}' as string."),
        'decode': _("Invalid UTF-8 data."),
        'max_length': _("String value is too long."),
        'min_length': _("String value is too short."),
        'regex': _("String value did not match validation regex."),
    }

    def __init__(self, regex=None, max_length=None, min_length=None, **kwargs):
        # type: (...) -> typing.Text

        self.regex = re.compile(regex) if regex else None
        self.max_length = max_length
        self.min_length = min_length

        super(StringType, self).__init__(**kwargs)






class NumberType(BaseType):

    """A generic number field.
    Converts to and validates against `number_type` parameter.
    """

    primitive_type = None
    native_type = None
    number_type = None
    MESSAGES = {
        'number_coerce': _("Value '{0}' is not {1}."),
        'number_min': _("{0} value should be greater than or equal to {1}."),
        'number_max': _("{0} value should be less than or equal to {1}."),
    }

    def __init__(self, min_value=None, max_value=None, strict=False, **kwargs):
        # type: (...) -> typing.Union[int, float]

        self.min_value = min_value
        self.max_value = max_value
        self.strict = strict

        super(NumberType, self).__init__(**kwargs)





class IntType(NumberType):

    """A field that validates input as an Integer
    """

    primitive_type = int
    native_type = int
    number_type = 'Int'

    def __init__(self, **kwargs):
        # type: (...) -> int
        super(IntType, self).__init__(**kwargs)


LongType = IntType


class FloatType(NumberType):

    """A field that validates input as a Float
    """

    primitive_type = float
    native_type = float
    number_type = 'Float'

    def __init__(self, **kwargs):
        # type: (...) -> float
        super(FloatType, self).__init__(**kwargs)


class DecimalType(NumberType):

    """A fixed-point decimal number field.
    """

    primitive_type = str
    native_type = decimal.Decimal
    number_type = 'Decimal'




class HashType(StringType):

    MESSAGES = {
        'hash_length': _("Hash value is wrong length."),
        'hash_hex': _("Hash value is not hexadecimal."),
    }




class MD5Type(HashType):

    """A field that validates input as resembling an MD5 hash.
    """

    LENGTH = 32


class SHA1Type(HashType):

    """A field that validates input as resembling an SHA1 hash.
    """

    LENGTH = 40


class BooleanType(BaseType):

    """A boolean field type. In addition to ``True`` and ``False``, coerces these
    values:

    + For ``True``: "True", "true", "1"
    + For ``False``: "False", "false", "0"

    """

    primitive_type = bool
    native_type = bool

    TRUE_VALUES = ('True', 'true', '1')
    FALSE_VALUES = ('False', 'false', '0')

    def __init__(self, **kwargs):
        # type: (...) -> bool
        super(BooleanType, self).__init__(**kwargs)




class DateType(BaseType):

    """Defaults to converting to and from ISO8601 date values.
    """

    primitive_type = str
    native_type = datetime.date

    SERIALIZED_FORMAT = '%Y-%m-%d'
    MESSAGES = {
        'parse': _("Could not parse {0}. Should be ISO 8601 (YYYY-MM-DD)."),
        'parse_formats': _('Could not parse {0}. Valid formats: {1}'),
    }

    def __init__(self, formats=None, **kwargs):
        # type: (...) -> datetime.date

        if formats:
            self.formats = listify(formats)
            self.conversion_errmsg = self.MESSAGES['parse_formats']
        else:
            self.formats = ['%Y-%m-%d']
            self.conversion_errmsg = self.MESSAGES['parse']

        self.serialized_format = self.SERIALIZED_FORMAT

        super(DateType, self).__init__(**kwargs)





class DateTimeType(BaseType):

    """A field that holds a combined date and time value.

    The built-in parser accepts input values conforming to the ISO 8601 format
    ``<YYYY>-<MM>-<DD>T<hh>:<mm>[:<ss.ssssss>][<z>]``. A space may be substituted
    for the delimiter ``T``. The time zone designator ``<z>`` may be either ``Z``
    or ``±<hh>[:][<mm>]``.

    Values are stored as standard ``datetime.datetime`` instances with the time zone
    offset in the ``tzinfo`` component if available. Raw values that do not specify a time
    zone will be converted to naive ``datetime`` objects unless ``tzd='utc'`` is in effect.

    Unix timestamps are also valid input values and will be converted to UTC datetimes.

    :param formats:
        (Optional) A value or iterable of values suitable as ``datetime.datetime.strptime`` format
        strings, for example ``('%Y-%m-%dT%H:%M:%S', '%Y-%m-%dT%H:%M:%S.%f')``. If the parameter is
        present, ``strptime()`` will be used for parsing instead of the built-in parser.
    :param serialized_format:
        The output format suitable for Python ``strftime``. Default: ``'%Y-%m-%dT%H:%M:%S.%f%z'``
    :param parser:
        (Optional) An external function to use for parsing instead of the built-in parser. It should
        return a ``datetime.datetime`` instance.
    :param tzd:
        Sets the time zone policy.
        Default: ``'allow'``
            ============== ======================================================================
            ``'require'``  Values must specify a time zone.
            ``'allow'``    Values both with and without a time zone designator are allowed.
            ``'utc'``      Like ``allow``, but values with no time zone information are assumed
                           to be in UTC.
            ``'reject'``   Values must not specify a time zone. This also prohibits timestamps.
            ============== ======================================================================
    :param convert_tz:
        Indicates whether values with a time zone designator should be automatically converted to UTC.
        Default: ``False``
            * ``True``:  Convert the datetime to UTC based on its time zone offset.
            * ``False``: Don't convert. Keep the original time and offset intact.
    :param drop_tzinfo:
        Can be set to automatically remove the ``tzinfo`` objects. This option should generally
        be used in conjunction with the ``convert_tz`` option unless you only care about local
        wall clock times. Default: ``False``
            * ``True``:  Discard the ``tzinfo`` components and make naive ``datetime`` objects instead.
            * ``False``: Preserve the ``tzinfo`` components if present.
    """

    primitive_type = str
    native_type = datetime.datetime

    SERIALIZED_FORMAT = '%Y-%m-%dT%H:%M:%S.%f%z'

    MESSAGES = {
        'parse': _('Could not parse {0}. Should be ISO 8601 or timestamp.'),
        'parse_formats': _('Could not parse {0}. Valid formats: {1}'),
        'parse_external': _('Could not parse {0}.'),
        'parse_tzd_require': _('Could not parse {0}. Time zone offset required.'),
        'parse_tzd_reject': _('Could not parse {0}. Time zone offset not allowed.'),
        'tzd_require': _('Could not convert {0}. Time zone required but not found.'),
        'tzd_reject': _('Could not convert {0}. Time zone offsets not allowed.'),
        'validate_tzd_require': _('Time zone information required but not found.'),
        'validate_tzd_reject': _('Time zone information not allowed.'),
        'validate_utc_none': _('Time zone must be UTC but was None.'),
        'validate_utc_wrong': _('Time zone must be UTC.'),
    }

    REGEX = re.compile(r"""
                (?P<year>\d{4})-(?P<month>\d\d)-(?P<day>\d\d)(?:T|\ )
                (?P<hour>\d\d):(?P<minute>\d\d)
                (?::(?P<second>\d\d)(?:(?:\.|,)(?P<sec_frac>\d{1,6}))?)?
                (?:(?P<tzd_offset>(?P<tzd_sign>[+−-])(?P<tzd_hour>\d\d):?(?P<tzd_minute>\d\d)?)
                |(?P<tzd_utc>Z))?$""", re.X)

    TIMEDELTA_ZERO = datetime.timedelta(0)

    class fixed_timezone(datetime.tzinfo):
        def __str__(self): return self.str
        def __repr__(self, info=''): return '{0}({1})'.format(type(self).__name__, info)

    class utc_timezone(fixed_timezone):
        offset = datetime.timedelta(0)
        name = str = 'UTC'

    class offset_timezone(fixed_timezone):
        def __init__(self, hours=0, minutes=0):
            self.offset = datetime.timedelta(hours=hours, minutes=minutes)
            total_seconds = self.offset.days * 86400 + self.offset.seconds
            self.str = '{0:s}{1:02d}:{2:02d}'.format(
                '+' if total_seconds >= 0 else '-',
                int(abs(total_seconds) / 3600),
                int(abs(total_seconds) % 3600 / 60))
        def __repr__(self):
            return DateTimeType.fixed_timezone.__repr__(self, self.str)

    UTC = utc_timezone()
    EPOCH = datetime.datetime(1970, 1, 1, tzinfo=UTC)

    def __init__(self, formats=None, serialized_format=None, parser=None,
                 tzd='allow', convert_tz=False, drop_tzinfo=False, **kwargs):
        # type: (...) -> datetime.datetime

        if tzd not in ('require', 'allow', 'utc', 'reject'):
            raise ValueError("DateTimeType.__init__() got an invalid value for parameter 'tzd'")
        self.formats = listify(formats)
        self.serialized_format = serialized_format or self.SERIALIZED_FORMAT
        self.parser = parser
        self.tzd = tzd
        self.convert_tz = convert_tz
        self.drop_tzinfo = drop_tzinfo

        super(DateTimeType, self).__init__(**kwargs)








class UTCDateTimeType(DateTimeType):

    """A variant of ``DateTimeType`` that normalizes everything to UTC and stores values
    as naive ``datetime`` instances. By default sets ``tzd='utc'``, ``convert_tz=True``,
    and ``drop_tzinfo=True``. The standard export format always includes the UTC time
    zone designator ``"Z"``.
    """

    SERIALIZED_FORMAT = '%Y-%m-%dT%H:%M:%S.%fZ'

    def __init__(self, formats=None, parser=None, tzd='utc', convert_tz=True, drop_tzinfo=True, **kwargs):
        # type: (...) -> datetime.datetime
        super(UTCDateTimeType, self).__init__(formats=formats, parser=parser, tzd=tzd,
                                              convert_tz=convert_tz, drop_tzinfo=drop_tzinfo, **kwargs)


class TimestampType(DateTimeType):

    """A variant of ``DateTimeType`` that exports itself as a Unix timestamp
    instead of an ISO 8601 string. Always sets ``tzd='require'`` and
    ``convert_tz=True``.
    """

    primitive_type = float

    def __init__(self, formats=None, parser=None, drop_tzinfo=False, **kwargs):
        # type: (...) -> datetime.datetime
        super(TimestampType, self).__init__(formats=formats, parser=parser, tzd='require',
                                            convert_tz=True, drop_tzinfo=drop_tzinfo, **kwargs)



class TimedeltaType(BaseType):

    """Converts Python Timedelta objects into the corresponding value in seconds.
    """

    primitive_type = float
    native_type = datetime.timedelta

    MESSAGES = {
        'convert': _("Couldn't interpret '{0}' value as Timedelta."),
    }

    DAYS = 'days'
    SECONDS = 'seconds'
    MICROSECONDS = 'microseconds'
    MILLISECONDS = 'milliseconds'
    MINUTES = 'minutes'
    HOURS = 'hours'
    WEEKS = 'weeks'

    def __init__(self, precision='seconds', **kwargs):
        # type: (...) -> datetime.timedelta
        precision = precision.lower()
        units = (self.DAYS, self.SECONDS, self.MICROSECONDS, self.MILLISECONDS,
                 self.MINUTES, self.HOURS, self.WEEKS)
        if precision not in units:
            raise ValueError("TimedeltaType.__init__() got an invalid value for parameter 'precision'")
        self.precision = precision
        super(TimedeltaType, self).__init__(**kwargs)





class GeoPointType(BaseType):

    """A list storing a latitude and longitude.
    """

    primitive_type = list
    native_type = list

    MESSAGES = {
        'point_min': _("{0} value {1} should be greater than or equal to {2}."),
        'point_max': _("{0} value {1} should be less than or equal to {2}."),
    }



    def to_native(self, value, context=None):
        """Make sure that a geo-value is of type (x, y)
        """
        pass



class MultilingualStringType(BaseType):

    """
    A multilanguage string field, stored as a dict with {'locale': 'localized_value'}.

    Minimum and maximum lengths apply to each of the localized values.

    At least one of ``default_locale`` or ``context.app_data['locale']`` must be defined
    when calling ``.to_primitive``.

    """

    primitive_type = str
    native_type = str

    allow_casts = (int, bytes)

    MESSAGES = {
        'convert': _("Couldn't interpret value as string."),
        'max_length': _("String value in locale {0} is too long."),
        'min_length': _("String value in locale {0} is too short."),
        'locale_not_found': _("No requested locale was available."),
        'no_locale': _("No default or explicit locales were given."),
        'regex_locale': _("Name of locale {0} did not match validation regex."),
        'regex_localized': _("String value in locale {0} did not match validation regex."),
    }

    LOCALE_REGEX = r'^[a-z]{2}(:?_[A-Z]{2})?$'

    def __init__(self, regex=None, max_length=None, min_length=None,
                 default_locale=None, locale_regex=LOCALE_REGEX, **kwargs):
        self.regex = re.compile(regex) if regex else None
        self.max_length = max_length
        self.min_length = min_length
        self.default_locale = default_locale
        self.locale_regex = re.compile(locale_regex) if locale_regex else None

        super(MultilingualStringType, self).__init__(**kwargs)


    def to_native(self, value, context=None):
        """Make sure a MultilingualStringType value is a dict or None."""
        pass

    def to_primitive(self, value, context=None):
        """
        Use a combination of ``default_locale`` and ``context.app_data['locale']`` to return
        the best localized string.

        """
        pass




if PY2:
    # Python 2 names cannot be unicode
    __all__ = [n.encode('ascii') for n in __all__]
