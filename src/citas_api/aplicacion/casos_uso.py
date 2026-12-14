from datetime import timedelta

from citas_api.aplicacion.puertos import NotificadorSMS, Reloj, RepositorioCitas
from citas_api.dominio.excepciones import ErrorConflicto, ErrorNoEncontrado, ErrorValidacion
from citas_api.dominio.modelos import (
    DURACIONES,
    calcular_fin,
    normalizar_telefono,
    validar_fecha_cita,
    validar_telefono,
)


class CasosUsoCitas:
    def __init__(
        self, repositorio: RepositorioCitas, notificador: NotificadorSMS, reloj: Reloj
    ) -> None:
        self._repo = repositorio
        self._notificador = notificador
        self._reloj = reloj

    def reservar(self, datos: dict) -> dict:
        esp = datos.get("especialidad", "")
        if esp not in DURACIONES:
            raise ErrorValidacion("Especialidad desconocida")
        paciente, tel_raw = datos.get("paciente", ""), datos.get("telefono", "")
        if not paciente or not tel_raw:
            raise ErrorValidacion("Faltan datos del paciente")
        tel = validar_telefono(tel_raw)
        inicio = validar_fecha_cita(datos.get("inicio", ""), self._reloj.ahora())
        fin = calcular_fin(esp, inicio)
        elegido = self._buscar_libre(esp, inicio, fin)
        cita = self._repo.crear_cita(elegido, paciente, tel, esp, inicio, fin)
        self._notificador.enviar(
            tel,
            "Cita confirmada",
            f"ReservaSalud: cita de {esp} el {inicio:%d/%m/%Y} a las {inicio:%H:%M}"
            f" con {elegido.nombre}. Ref. {cita.id}",
        )
        return {
            "id": cita.id,
            "profesional": cita.profesional,
            "especialidad": cita.especialidad,
            "inicio": cita.inicio.isoformat(),
            "fin": cita.fin.isoformat(),
        }

    def _buscar_libre(self, esp: str, inicio, fin):
        for p in self._repo.profesionales_por_especialidad(esp):
            if not self._repo.esta_ocupado(p.id, inicio, fin):
                return p
        raise ErrorConflicto("No hay profesionales libres")

    def cancelar(self, cita_id: int) -> None:
        cita = self._repo.obtener_cita(cita_id)
        if cita is None:
            raise ErrorNoEncontrado("La cita no existe")
        if cita.estado != "activa":
            raise ErrorConflicto("La cita ya estaba cancelada")
        ahora = self._reloj.ahora()
        if cita.inicio < ahora:
            raise ErrorConflicto("La cita ya ha pasado")
        if cita.inicio - ahora < timedelta(hours=24):
            raise ErrorConflicto("Solo se puede cancelar con 24 horas de antelación")
        self._repo.marcar_cancelada(cita_id)
        self._notificador.enviar(
            cita.telefono,
            "Cita cancelada",
            f"ReservaSalud: se ha cancelado su cita de {cita.especialidad} del "
            f"{cita.inicio:%d/%m/%Y} a las {cita.inicio:%H:%M}. Ref. {cita_id}",
        )

    def historial(self, telefono: str) -> list[dict]:
        citas = self._repo.historial_por_telefono(normalizar_telefono(telefono))
        return [
            {
                "id": c.id,
                "profesional": c.profesional,
                "especialidad": c.especialidad,
                "inicio": c.inicio.isoformat(),
                "fin": c.fin.isoformat(),
                "estado": c.estado,
            }
            for c in citas
        ]
