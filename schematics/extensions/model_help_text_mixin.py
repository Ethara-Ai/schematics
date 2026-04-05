# -*- coding: utf-8 -*-

from textwrap import fill, dedent

from ..iteration import atoms


def help_text_metadata(label=None, description=None, example=None):
    """
    Standard interface to help specify the required metadata fields for helptext to
    work correctly for a model.

    :param str label: Alternative name for the model.
    :param str description: Long description of the model.
    :param example: A concrete example usage of the model.
    :return dict: Dictionary of the help text metadata
    """
    pass


api_docstring_format = '''"""
{docstring}

Example:

{example}


{parameter_description}
"""'''


class ModelHelpTextMixin(object):
    """
    A mixin for Models that add helptext functionality.

    Example usage is:

        class MyModel(schematics.models.Model, ModelHelpTextMixin):
            my_field = StringType(
                metadata=help_text_metadata('Name', 'A Persons name', 'Joe Stummer')
            )
    """

    @classmethod
    def _all_metadata(cls):
        """
        Collate all metadata from fields defined on this Model for simpler usage elsewhere
        in this class.
        """
        pass

    @classmethod
    def get_helptext(cls):
        """
        Generate user friendly description of this Model.
        """
        pass

    @classmethod
    def get_example_usage(cls):
        """
        Generate example python code to use this Model.
        """
        pass


    @classmethod
    def get_api_docstring(cls):
        """
        Generate a sphinx apidoc compatible docstring for use in generating documentation for this model.
        """
        pass
