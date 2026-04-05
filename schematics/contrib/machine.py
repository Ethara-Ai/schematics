
import functools

from ..transforms import convert, to_primitive
from ..validate import validate




class Machine(object):
    """ A poor man's state machine. """

    states = ('raw', 'converted', 'validated', 'serialized')
    transitions = (
        {'trigger': 'init', 'to': 'raw'},
        {'trigger': 'convert', 'from': 'raw', 'to': 'converted'},
        {'trigger': 'validate', 'from': 'converted', 'to': 'validated'},
        {'trigger': 'serialize', 'from': 'validated', 'to': 'serialized'}
    )
    callbacks = {
        'convert': functools.partial(_callback_wrap, transform=convert, partial=True),
        'validate': functools.partial(_callback_wrap, transform=validate, convert=False, partial=False),
        'serialize': functools.partial(_callback_wrap, transform=to_primitive)
    }

    def __init__(self, data, *args):
        self.state = self._transition(trigger='init')['to']
        self.data = data
        self.args = args

    def __getattr__(self, name):
        return functools.partial(self.trigger, name)





