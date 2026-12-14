from datetime import datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from citas_api.api.rutas import crear_app
from citas_api.aplicacion.casos_uso import CasosUsoCitas
from citas_api.dominio.excepciones import ErrorConflicto, ErrorNoEncontrado, ErrorValidacion
from citas_api.dominio.modelos import calcular_fin, validar_fecha_cita, validar_telefono
from tests.unit.dobles import NotificadorMemoria, RelojFijo, RepositorioMemoria

AHORA = datetime(2026, 12, 14, 9, 0)
CITA_VALIDA = datetime(2026, 12, 16, 10, 0)


def fabricar_sistema():
    repo, sms, reloj = RepositorioMemoria(), NotificadorMemoria(), RelojFijo(AHORA)
    return CasosUsoCitas(repo, sms, reloj), repo, sms, reloj


def test_dominio_validaciones_telefono_y_fecha():
    assert validar_telefono("+34 600 111 222") == "+34600111222"
    with pytest.raises(ErrorValidacion):
        validar_telefono("12345")
    with pytest.raises(ErrorValidacion):
        validar_fecha_cita("2026-12-19T10:00:00", AHORA)  # sábado
    with pytest.raises(ErrorValidacion):
        validar_fecha_cita("2026-12-16T10:07:00", AHORA)  # no múltiplo de 15
    with pytest.raises(ErrorValidacion):
        calcular_fin("traumatologia", CITA_VALIDA)


def test_casos_uso_reserva_solapamiento_y_agotamiento():
    cu, _, sms, _ = fabricar_sistema()
    r1 = cu.reservar(
        {
            "paciente": "Ana",
            "telefono": "600111222",
            "especialidad": "dermatologia",
            "inicio": CITA_VALIDA.isoformat(),
        }
    )
    r2 = cu.reservar(
        {
            "paciente": "Luis",
            "telefono": "600333444",
            "especialidad": "dermatologia",
            "inicio": (CITA_VALIDA + timedelta(minutes=15)).isoformat(),
        }
    )
    assert r1["profesional"] == "Dr. Pablo Santos"
    assert r2["profesional"] == "Dra. Elena Vidal"
    assert len(sms.enviados) == 2
    with pytest.raises(ErrorConflicto):
        cu.reservar(
            {
                "paciente": "Eva",
                "telefono": "600555666",
                "especialidad": "dermatologia",
                "inicio": CITA_VALIDA.isoformat(),
            }
        )


def test_casos_uso_cancelar_historial_y_api_inyectada():
    cu, _, sms, _ = fabricar_sistema()
    cita = cu.reservar(
        {
            "paciente": "Ana",
            "telefono": "+34 600 111 222",
            "especialidad": "cardiologia",
            "inicio": CITA_VALIDA.isoformat(),
        }
    )
    assert len(cu.historial("+34600111222")) == 1
    cu.cancelar(cita["id"])
    assert cu.historial("+34600111222")[0]["estado"] == "cancelada"
    assert len(sms.enviados) == 2
    with pytest.raises(ErrorConflicto):
        cu.cancelar(cita["id"])
    with pytest.raises(ErrorNoEncontrado):
        cu.cancelar(999)

    cliente = TestClient(crear_app(cu))
    assert cliente.get("/salud").status_code == 200
    assert len(cliente.get("/especialidades").json()) == 3
    assert cliente.delete("/citas/999").status_code == 404
    assert (
        cliente.post(
            "/citas",
            json={
                "paciente": "X",
                "telefono": "123",
                "especialidad": "cardiologia",
                "inicio": CITA_VALIDA.isoformat(),
            },
        ).status_code
        == 422
    )
