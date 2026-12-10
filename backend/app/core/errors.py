class AppError(Exception):
    """Carries an HTTP-friendly status and a user-facing Uzbek message."""

    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message
