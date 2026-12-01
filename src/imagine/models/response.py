import json
from typing import Any, TypeVar, Generic, Optional, Union
from .status import Status


T = TypeVar("T")


class Response(Generic[T]):
    """
    A generic response class that represents the result of an imaginary
    operation.

    This class is designed to encapsulate both the response data and the
    status of an operation.

    :param data: The optional data associated with the response.
    :type data: Optional[T]
    :param status: The status code of the operation.
    :type status: int
    :param error: The raw body the server sent with a failed request.
    :type error: Optional[bytes]
    """

    __data: Optional[T]
    __status: Status
    __error: Optional[Union[dict, str]]

    def __init__(
        self, data: Optional[T], status: int, error: Optional[bytes] = None
    ) -> None:
        self.__data: Optional[T] = data
        self.__status = Status(status)
        self.__error = self.__parse_error(error)

    @staticmethod
    def __parse_error(body: Optional[bytes]) -> Optional[Union[dict, str]]:
        if not body:
            return None
        text = body.decode("utf-8", errors="replace")
        try:
            parsed: Any = json.loads(text)
        except ValueError:
            return text
        return parsed if isinstance(parsed, dict) else text

    @property
    def status(self) -> Status:
        """
        Get the status of the response.

        :return: The status of the response.
        :rtype: :class:`Status`
        """
        return self.__status

    @property
    def data(self) -> Optional[T]:
        """
        Get the response data.

        :return: The response data, if available. Otherwise, None.
        :rtype: Optional[T]
        """
        return self.__data

    @property
    def error(self) -> Optional[Union[dict, str]]:
        """
        Get the error details the server sent with a failed request.

        :return: The parsed JSON error (for example
            ``{"code": 1100, "message": "unsupported style_id", ...}``), the
            plain text of the error if it is not JSON, or None.
        :rtype: Optional[Union[dict, str]]
        """
        return self.__error

    def get_or_throw(self) -> T:
        """
        Get the response data or raise an exception if data is not available.

        :return: The response data, if available.
        :rtype: T
        :raises ValueError: If data is not available in the response.
        """
        if self.__data is None:
            raise ValueError(
                "Response data is not available in the response object."
                + f" Status Resonse: {self.__status}"
                + (f" Error: {self.__error}" if self.__error is not None else "")
            )

        return self.__data

    def get_or_else(self, default: T) -> T:
        """
        Get the response data or return the provided default value if data is
        not available.

        :param default: The default value to return if data is not available.
        :type default: T
        :return: The response data if available, otherwise the provided default
            value.
        """
        return self.__data if self.__data is not None else default
