
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
    before_sleep_log
)

import logging

from utils.exceptions import TransientProviderError
from utils.logger import get_logger


logger = get_logger(__name__)


@retry(
    stop=stop_after_attempt(3),

    wait=wait_exponential(
        multiplier=1,
        min=1,
        max=10
    ),

    retry=retry_if_exception_type(
        TransientProviderError
    ),

    before_sleep=before_sleep_log(
        logger,
        logging.WARNING
    ),

    reraise=True
)
def invoke_with_retry(provider, messages):

    return provider.invoke(messages)
