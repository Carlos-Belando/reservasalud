from datetime import datetime

from citas_api.dominio.agenda import Franja, solapa
from citas_api.dominio.modelos import PROFESIONALES_INICIALES, Cita, Profesional


class RelojFijo:
    def __init__(self, instante: datetime) -> None:
        self._instante = instante

    def ahora(self) -> datetime:
        return self._instante


class NotificadorMemoria:
    def __init__(self) -> None:
        self.enviados: list[dict[str, str]] = []

    def enviar(self, telefono: str, asunto: str, cuerpo: str) -> None:
        self.enviados.append({"telefono": telefono, "asunto": asunto, "cuerpo": cuerpo})


class RepositorioMemoria:
    def __init__(self) -> None:
        self._profesionales = [
            Profesional(i + 1, nombre, esp)
            for i, (nombre, esp) in enumerate(PROFESIONALES_INICIALES)
        ]
        self._citas: list[Cita] = []

    def profesionales_por_especialidad(self, especialidad: str) -> list[Profesional]:
        return [p for p in self._profesionales if p.especialidad == especialidad]

    def esta_ocupado(self, profesional_id: int, inicio: datetime, fin: datetime) -> bool:
        return any(
            c.estado == "activa"
            and solapa(
                Franja(c.profesional_id, c.inicio, c.fin), Franja(profesional_id, inicio, fin)
            )
            for c in self._citas
        )

    def crear_cita(
        self,
        profesional: Profesional,
        paciente: str,
        telefono: str,
        especialidad: str,
        inicio: datetime,
        fin: datetime,
    ) -> Cita:
        cita = Cita(
            len(self._citas) + 1,
            profesional.id,
            profesional.nombre,
            paciente,
            telefono,
            especialidad,
            inicio,
            fin,
            "activa",
        )
        self._citas.append(cita)
        return cita

    def obtener_cita(self, cita_id: int) -> Cita | None:
        return next((c for c in self._citas if c.id == cita_id), None)

    def marcar_cancelada(self, cita_id: int) -> None:
        for i, c in enumerate(self._citas):
            if c.id == cita_id:
                self._citas[i] = Cita(
                    c.id,
                    c.profesional_id,
                    c.profesional,
                    c.paciente,
                    c.telefono,
                    c.especialidad,
                    c.inicio,
                    c.fin,
                    "cancelada",
                )

    def historial_por_telefono(self, telefono: str) -> list[Cita]:
        return [c for c in self._citas if c.telefono == telefono]
