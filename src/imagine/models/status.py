from enum import Enum


class Status(Enum):
    """
    Enums for Status
    """

    OK = 200
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    UNPROCESSABLE_ENTITY = 422
    TOO_MANY_REQUESTS = 429
    INTERNAL_SERVER_ERROR = 500
    SERVICE_UNAVAILABLE = 503
    MODULE_NOT_FOUND = 1000
    NOT_ENOUGH_TOKENS = 424

    @classmethod
    def _missing_(cls, value):
        """
        Return an ``UNKNOWN_<code>`` member for codes not listed above
        (for example 404, 502 or 504 from a gateway) instead of raising
        ``ValueError``, so callers can still read ``status.value``.
        """
        if not isinstance(value, int) or isinstance(value, bool):
            return None

        member = object.__new__(cls)
        member._name_ = f"UNKNOWN_{value}"
        member._value_ = value
        # Cache it so Status(502) is Status(502) and comparisons work.
        return cls._value2member_map_.setdefault(value, member)
