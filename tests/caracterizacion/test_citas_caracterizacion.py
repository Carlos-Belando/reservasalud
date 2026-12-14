"""Suite de caracterización de citas-api (EP y valores límite)."""

from datetime import datetime, timedelta

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_reservar_cardiologia_dura_45_minutos(cliente):
    inicio = dia_laborable(hora=11)
    r = cliente.post(
        "/citas", json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat())
    )
    assert r.status_code == 201
    assert r.json()["profesional"] == "Dra. Lucía Ferrer"
    assert r.json()["fin"] == inicio.replace(minute=45).isoformat()


def test_reservar_asigna_siguiente_profesional_si_primero_ocupado(cliente):
    inicio = dia_laborable(hora=10)
    r1 = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))
    r2 = cliente.post(
        "/citas",
        json=solicitud(paciente="Paciente Dos", telefono="600222333", inicio=inicio.isoformat()),
    )
    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r1.json()["profesional"] == "Dr. Pablo Santos"
    assert r2.json()["profesional"] == "Dra. Elena Vidal"


def test_reservar_devuelve_409_si_no_quedan_profesionales_libres(cliente):
    inicio = dia_laborable(hora=12)
    for i in range(2):
        r = cliente.post(
            "/citas",
            json=solicitud(paciente=f"Pac {i}", telefono=f"60000000{i}", inicio=inicio.isoformat()),
        )
        assert r.status_code == 201

    r3 = cliente.post(
        "/citas",
        json=solicitud(paciente="Pac 3", telefono="600000009", inicio=inicio.isoformat()),
    )
    assert r3.status_code == 409
    assert r3.json()["detail"] == "No hay profesionales libres"


@pytest.mark.parametrize(
    "hora,minuto,codigo_esperado",
    [
        (7, 45, 422),  # BVA: justo antes de apertura (08:00)
        (8, 0, 201),  # BVA: límite inferior válido (08:00)
        (19, 30, 201),  # BVA: límite superior válido (19:30)
        (19, 45, 422),  # BVA: justo después del cierre (19:30)
    ],
)
def test_limites_horario_consulta(cliente, hora, minuto, codigo_esperado):
    inicio = dia_laborable(hora=hora, minuto=minuto)
    r = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat()))
    assert r.status_code == codigo_esperado


@pytest.mark.parametrize(
    "campo,valor,detalle",
    [
        ("especialidad", "traumatologia", "Especialidad desconocida"),
        ("paciente", "", "Faltan datos del paciente"),
        ("telefono", "12345", "Teléfono no válido"),
        ("inicio", "no-es-fecha", "Fecha no válida"),
    ],
)
def test_particiones_invalidas_reserva(cliente, campo, valor, detalle):
    r = cliente.post("/citas", json=solicitud(**{campo: valor}))
    assert r.status_code == 422
    assert r.json()["detail"] == detalle


def test_rechaza_fin_de_semana_y_minutos_no_multiplos_de_15(cliente):
    base = dia_laborable(hora=10)
    sabado = base + timedelta(days=(5 - base.weekday()))
    r_sabado = cliente.post("/citas", json=solicitud(inicio=sabado.isoformat()))
    assert r_sabado.status_code == 422
    assert r_sabado.json()["detail"] == "La consulta no abre en fin de semana"

    r_min = cliente.post("/citas", json=solicitud(inicio=base.replace(minute=10).isoformat()))
    assert r_min.status_code == 422
    assert r_min.json()["detail"] == "Las citas empiezan cada 15 minutos"


def test_rechaza_cita_en_el_pasado(cliente):
    pasado = (datetime.now() - timedelta(days=1)).replace(
        hour=10, minute=0, second=0, microsecond=0
    )
    while pasado.weekday() >= 5:
        pasado -= timedelta(days=1)
    r = cliente.post("/citas", json=solicitud(inicio=pasado.isoformat()))
    assert r.status_code == 422
    assert r.json()["detail"] == "No se puede reservar en el pasado"


def test_cancelar_cita_activa_con_mas_de_24h_envia_sms(cliente, buzon_sms):
    inicio = dia_laborable(dias_vista=7, hora=10)
    creada = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat())).json()
    buzon_sms.limpiar()

    r = cliente.delete(f"/citas/{creada['id']}")
    assert r.status_code == 204
    sms = buzon_sms.mensajes()
    assert len(sms) == 1
    assert sms[0]["asunto"] == "Cita cancelada"


def test_cancelar_errores_404_y_409_ya_cancelada(cliente):
    r_no_existe = cliente.delete("/citas/9999")
    assert r_no_existe.status_code == 404

    inicio = dia_laborable(dias_vista=7, hora=10)
    creada = cliente.post("/citas", json=solicitud(inicio=inicio.isoformat())).json()
    assert cliente.delete(f"/citas/{creada['id']}").status_code == 204
    assert cliente.delete(f"/citas/{creada['id']}").status_code == 409


def test_historial_normaliza_espacios_en_telefono(cliente):
    inicio = dia_laborable(hora=10)
    cliente.post(
        "/citas",
        json=solicitud(telefono="600 999 888", inicio=inicio.isoformat()),
    )
    r = cliente.get("/pacientes/600999888/citas")
    assert r.status_code == 200
    assert len(r.json()) == 1
    assert r.json()[0]["estado"] == "activa"


def test_historial_bloquea_inyeccion_sql(cliente):
    inicio = dia_laborable(hora=10)
    cliente.post(
        "/citas",
        json=solicitud(telefono="600111222", inicio=inicio.isoformat()),
    )
    r = cliente.get("/pacientes/x'%20OR%20'1'='1/citas")
    assert r.status_code == 200
    assert r.json() == []


def test_no_solapa_citas_del_mismo_profesional(cliente):
    inicio1 = dia_laborable(hora=10, minuto=0)
    inicio2 = dia_laborable(hora=10, minuto=15)

    r1 = cliente.post("/citas", json=solicitud(inicio=inicio1.isoformat()))
    r2 = cliente.post(
        "/citas",
        json=solicitud(
            paciente="Paciente Solapado", telefono="600444555", inicio=inicio2.isoformat()
        ),
    )

    assert r1.status_code == 201
    assert r2.status_code == 201
    assert r1.json()["profesional"] == "Dr. Pablo Santos"
    assert r2.json()["profesional"] == "Dra. Elena Vidal"
