"""Özel uygulama istisnaları."""

from fastapi import HTTPException, status


class AppException(Exception):
    """Temel uygulama istisnası."""

    def __init__(self, message: str, status_code: int = 500) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class NotFoundError(AppException):
    def __init__(self, message: str = "Kayıt bulunamadı.") -> None:
        super().__init__(message, status_code=404)


class ValidationError(AppException):
    def __init__(self, message: str = "Geçersiz veri.") -> None:
        super().__init__(message, status_code=422)


class DatabaseError(AppException):
    def __init__(self, message: str = "Veritabanı hatası.") -> None:
        super().__init__(message, status_code=500)


def to_http_exception(exc: AppException) -> HTTPException:
    return HTTPException(status_code=exc.status_code, detail=exc.message)
