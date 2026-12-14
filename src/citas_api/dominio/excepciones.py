"""Excepciones puras del dominio de ReservaSalud."""


class ErrorDominio(Exception):
    """Base de errores de negocio."""


class ErrorValidacion(ErrorDominio):
    """Datos de entrada inválidos (equivale a HTTP 422)."""


class ErrorNoEncontrado(ErrorDominio):
    """Recurso inexistente (equivale a HTTP 404)."""


class ErrorConflicto(ErrorDominio):
    """Conflicto de estado o disponibilidad (equivale a HTTP 409)."""
