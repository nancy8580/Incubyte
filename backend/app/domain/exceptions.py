"""Authentication domain exceptions mapped centrally to HTTP responses."""


class DomainError(Exception):
    """Base type for expected application rule failures."""


class DuplicateEmailError(DomainError):
    """Registration attempted to reuse an existing email address."""


class InvalidCredentialsError(DomainError):
    """Login credentials are invalid or a bearer token cannot be trusted."""


class AuthenticationRequiredError(DomainError):
    """A protected route was called without an acceptable bearer token."""


class AdministratorRequiredError(DomainError):
    """A valid user lacks the administrator role required by the route."""
