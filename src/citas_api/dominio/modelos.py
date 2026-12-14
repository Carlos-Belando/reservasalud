from dataclasses import dataclass
from datetime import datetime, time, timedelta

from citas_api.dominio.excepciones import ErrorValidacion

DURACIONES = {"cardiologia": 45, "dermatologia": 30, "medicina_general": 30}
PROFESIONALES_INICIALES = [
    ("Dra. Lucía Ferrer", "cardiologia"),
    ("Dr. Andrés Molina", "cardiologia"),
    ("Dra. Carmen Ibáñez", "cardiologia"),
    ("Dr. Pablo Santos", "dermatologia"),
    ("Dra. Elena Vidal", "dermatologia"),
    ("Dr. Javier Ortega", "medicina_general"),
    ("Dra. Nuria Campos", "medicina_general"),
    ("Dr. Sergio Prieto", "medicina_general"),
]


@dataclass(frozen=True)
class Profesional:
    id: int
    nombre: str
    especialidad: str


@dataclass(frozen=True)
class Cita:
    id: int
    profesional_id: int
    profesional: str
    paciente: str
    telefono: str
    especialidad: str
    inicio: datetime
    fin: datetime
    estado: str = "activa"


def normalizar_telefono(t: str) -> str:
    return t.replace(" ", "")


def validar_telefono(t: str) -> str:
    tel = normalizar_telefono(t)
    s = tel.lstrip("+")
    if not s.isdigit() or len(s) < 9:
        raise ErrorValidacion("Teléfono no válido")
    return tel


def validar_fecha_cita(raw: str, ahora: datetime) -> datetime:
    try:
        inicio = datetime.fromisoformat(raw)
    except ValueError as err:
        raise ErrorValidacion("Fecha no válida") from err
    if inicio < ahora:
        raise ErrorValidacion("No se puede reservar en el pasado")
    if inicio.weekday() >= 5:
        raise ErrorValidacion("La consulta no abre en fin de semana")
    if inicio.minute % 15 != 0 or inicio.second != 0:
        raise ErrorValidacion("Las citas empiezan cada 15 minutos")
    if inicio.time() < time(8, 0) or inicio.time() > time(19, 30):
        raise ErrorValidacion("Fuera del horario de consulta")
    return inicio


def calcular_fin(esp: str, inicio: datetime) -> datetime:
    if esp not in DURACIONES:
        raise ErrorValidacion("Especialidad desconocida")
    return inicio + timedelta(minutes=DURACIONES[esp])
