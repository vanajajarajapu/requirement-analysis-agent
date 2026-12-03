import pytest
from providers.base_provider import BaseProvider


def test_abstract():
    with pytest.raises(TypeError):
        BaseProvider()


def test_implementation():
    class Example(BaseProvider):
        def invoke(self, messages):
            return '{}'
    assert Example().invoke([]) == '{}'
