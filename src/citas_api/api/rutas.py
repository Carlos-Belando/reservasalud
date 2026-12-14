from fastapi import FastAPI, HTTPException, Response
from pydantic import BaseModel

from citas_api.adaptadores.notificador_smtp import NotificadorSMTP
from citas_api.adaptadores.reloj_sistema import RelojSistema
from citas_api.adaptadores.repositorio_pg import RepositorioCitasPostgres
from citas_api.aplicacion.casos_uso import CasosUsoCitas
from citas_api.dominio.excepciones import ErrorConflicto, ErrorNoEncontrado, ErrorValidacion
from citas_api.dominio.modelos import DURACIONES


class SolicitudCita(BaseModel):
    paciente: str
    telefono: str
    especialidad: str
    inicio: str


def crear_app(casos_uso: CasosUsoCitas | None = None) -> FastAPI:
    app = FastAPI(title="ReservaSalud · citas-api", version="1.0.0")
    servicio = casos_uso or CasosUsoCitas(
        RepositorioCitasPostgres(), NotificadorSMTP(), RelojSistema()
    )

    @app.get("/salud")
    def salud():
        return {"estado": "ok"}

    @app.get("/especialidades")
    def especialidades():
        return [{"especialidad": e, "duracion_min": d} for e, d in DURACIONES.items()]

    @app.post("/citas", status_code=201)
    def reservar(solicitud: SolicitudCita):
        try:
            return servicio.reservar(solicitud.model_dump())
        except ErrorValidacion as err:
            raise HTTPException(status_code=422, detail=str(err)) from err
        except ErrorConflicto as err:
            raise HTTPException(status_code=409, detail=str(err)) from err

    @app.delete("/citas/{cita_id}", status_code=204)
    def cancelar(cita_id: int):
        try:
            servicio.cancelar(cita_id)
        except ErrorNoEncontrado as err:
            raise HTTPException(status_code=404, detail=str(err)) from err
        except ErrorConflicto as err:
            raise HTTPException(status_code=409, detail=str(err)) from err
        return Response(status_code=204)

    @app.get("/pacientes/{telefono}/citas")
    def historial(telefono: str):
        return servicio.historial(telefono)

    return app
