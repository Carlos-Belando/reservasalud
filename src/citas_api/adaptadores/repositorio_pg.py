import os
from datetime import datetime

from sqlalchemy import create_engine, text

from citas_api.dominio.modelos import PROFESIONALES_INICIALES, Cita, Profesional

ESQUEMA_SQL = """
CREATE TABLE IF NOT EXISTS profesionales (
    id SERIAL PRIMARY KEY,
    nombre TEXT NOT NULL,
    especialidad TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS citas (
    id SERIAL PRIMARY KEY,
    profesional_id INTEGER NOT NULL REFERENCES profesionales(id),
    paciente TEXT NOT NULL,
    telefono TEXT NOT NULL,
    especialidad TEXT NOT NULL,
    inicio TIMESTAMP NOT NULL,
    fin TIMESTAMP NOT NULL,
    estado TEXT NOT NULL DEFAULT 'activa'
);
"""


class RepositorioCitasPostgres:
    def __init__(self, db_url: str | None = None) -> None:
        url = db_url or os.environ.get(
            "DATABASE_URL",
            "postgresql+psycopg://reservasalud:reservasalud@127.0.0.1:15432/reservasalud",
        )
        self._engine = create_engine(url, pool_pre_ping=True)
        self._inicializar()

    def _inicializar(self) -> None:
        with self._engine.begin() as conn:
            for sentencia in ESQUEMA_SQL.strip().split(";"):
                if sentencia.strip():
                    conn.execute(text(sentencia))
            total = conn.execute(text("SELECT COUNT(*) FROM profesionales")).scalar()
            if total == 0:
                for nombre, esp in PROFESIONALES_INICIALES:
                    conn.execute(
                        text("INSERT INTO profesionales (nombre, especialidad) VALUES (:n, :e)"),
                        {"n": nombre, "e": esp},
                    )

    def profesionales_por_especialidad(self, especialidad: str) -> list[Profesional]:
        with self._engine.begin() as conn:
            filas = conn.execute(
                text(
                    "SELECT id, nombre, especialidad FROM profesionales"
                    " WHERE especialidad = :e ORDER BY id"
                ),
                {"e": especialidad},
            ).fetchall()
        return [Profesional(f.id, f.nombre, f.especialidad) for f in filas]

    def esta_ocupado(self, profesional_id: int, inicio: datetime, fin: datetime) -> bool:
        with self._engine.begin() as conn:
            ocupado = conn.execute(
                text(
                    "SELECT COUNT(*) FROM citas WHERE profesional_id = :p"
                    " AND inicio < :f AND fin > :i AND estado = 'activa'"
                ),
                {"p": profesional_id, "i": inicio, "f": fin},
            ).scalar()
        return (ocupado or 0) > 0

    def crear_cita(
        self,
        profesional: Profesional,
        paciente: str,
        telefono: str,
        especialidad: str,
        inicio: datetime,
        fin: datetime,
    ) -> Cita:
        with self._engine.begin() as conn:
            cid = conn.execute(
                text(
                    "INSERT INTO citas (profesional_id, paciente, telefono,"
                    " especialidad, inicio, fin)"
                    " VALUES (:p, :pac, :tel, :esp, :ini, :fin) RETURNING id"
                ),
                {
                    "p": profesional.id,
                    "pac": paciente,
                    "tel": telefono,
                    "esp": especialidad,
                    "ini": inicio,
                    "fin": fin,
                },
            ).scalar()
        return Cita(
            cid,
            profesional.id,
            profesional.nombre,
            paciente,
            telefono,
            especialidad,
            inicio,
            fin,
            "activa",
        )

    def obtener_cita(self, cita_id: int) -> Cita | None:
        with self._engine.begin() as conn:
            f = conn.execute(
                text(
                    "SELECT c.id, c.profesional_id, p.nombre, c.paciente, c.telefono,"
                    " c.especialidad, c.inicio, c.fin, c.estado"
                    " FROM citas c JOIN profesionales p ON p.id = c.profesional_id WHERE c.id = :id"
                ),
                {"id": cita_id},
            ).fetchone()
        if f is None:
            return None
        return Cita(f[0], f[1], f[2], f[3], f[4], f[5], f[6], f[7], f[8])

    def marcar_cancelada(self, cita_id: int) -> None:
        with self._engine.begin() as conn:
            conn.execute(
                text("UPDATE citas SET estado = 'cancelada' WHERE id = :id"), {"id": cita_id}
            )

    def historial_por_telefono(self, telefono: str) -> list[Cita]:
        with self._engine.begin() as conn:
            filas = conn.execute(
                text(
                    "SELECT c.id, c.profesional_id, p.nombre, c.paciente, c.telefono,"
                    " c.especialidad, c.inicio, c.fin, c.estado"
                    " FROM citas c JOIN profesionales p ON p.id = c.profesional_id"
                    " WHERE c.telefono = :tel ORDER BY c.inicio"
                ),
                {"tel": telefono},
            ).fetchall()
        return [Cita(f[0], f[1], f[2], f[3], f[4], f[5], f[6], f[7], f[8]) for f in filas]
