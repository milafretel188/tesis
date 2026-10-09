"""sprint 5: recalibracion, alertas y cifrado

Las columnas con datos de salud pasan a texto cifrado (RNF04); los datos existentes se cifran aquí.

Revision ID: 5ceca1853765
Revises: 6f678d25f573
Create Date: 2026-10-08 20:46:24.515761

"""
import json
from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

from app.cifrado import cifrar, descifrar

# revision identifiers, used by Alembic.
revision: str = '5ceca1853765'
down_revision: Union[str, Sequence[str], None] = '6f678d25f573'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# (tabla, clave primaria, columna, tipo original)
CIFRADAS = [("cribados", "id", "respuestas", "json"), ("perfiles", "usuario_id", "alergias", "json"),
            ("registros_peso", "id", "peso_kg", "real")]


def _a_texto_cifrado(valor, tipo):
    if tipo == "json":
        if isinstance(valor, str):  # SQLite devuelve el JSON como texto
            valor = json.loads(valor)
        return cifrar(json.dumps(valor, ensure_ascii=False))
    return cifrar(repr(float(valor)))


def _de_texto_cifrado(valor, tipo):
    texto = descifrar(valor)
    return json.loads(texto) if tipo == "json" else float(texto)


def _convertir(tabla, clave, columna, tipo_nuevo, transformar):
    """Copia la columna a una nueva de otro tipo, transformando cada valor, y reemplaza la original."""
    conexion = op.get_bind()
    filas = conexion.execute(sa.text(f"SELECT {clave}, {columna} FROM {tabla}")).all()
    temporal = f"{columna}_nuevo"
    with op.batch_alter_table(tabla, schema=None) as batch_op:
        batch_op.add_column(sa.Column(temporal, tipo_nuevo, nullable=True))
    t = sa.table(tabla, sa.column(clave), sa.column(temporal, tipo_nuevo))
    for id_, valor in filas:
        conexion.execute(t.update().where(t.c[clave] == id_).values({temporal: transformar(valor)}))
    with op.batch_alter_table(tabla, schema=None) as batch_op:
        batch_op.drop_column(columna)
        batch_op.alter_column(temporal, new_column_name=columna, existing_type=tipo_nuevo, nullable=False)


def upgrade() -> None:
    op.create_table('alertas',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('usuario_id', sa.Integer(), nullable=False),
    sa.Column('fecha', sa.Date(), nullable=False),
    sa.Column('tipo', sa.String(length=30), nullable=False),
    sa.Column('mensaje', sa.Text(), nullable=False),
    sa.Column('meta_kcal_antes', sa.Float(), nullable=False),
    sa.Column('meta_kcal_despues', sa.Float(), nullable=False),
    sa.Column('leida', sa.Boolean(), nullable=False),
    sa.ForeignKeyConstraint(['usuario_id'], ['usuarios.id'], ),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('usuario_id', 'fecha', 'tipo')
    )
    with op.batch_alter_table('alertas', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_alertas_usuario_id'), ['usuario_id'], unique=False)

    op.create_table('metas_energeticas',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('usuario_id', sa.Integer(), nullable=False),
    sa.Column('fecha', sa.Date(), nullable=False),
    sa.Column('peso_kg', sa.Text(), nullable=False),
    sa.Column('tmr_kcal', sa.Float(), nullable=False),
    sa.Column('get_kcal', sa.Float(), nullable=False),
    sa.Column('meta_kcal', sa.Float(), nullable=False),
    sa.Column('ajuste_kcal', sa.Float(), nullable=False),
    sa.Column('motivo', sa.String(length=20), nullable=False),
    sa.Column('creado_en', sa.DateTime(timezone=True), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
    sa.ForeignKeyConstraint(['usuario_id'], ['usuarios.id'], ),
    sa.PrimaryKeyConstraint('id')
    )
    with op.batch_alter_table('metas_energeticas', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_metas_energeticas_usuario_id'), ['usuario_id'], unique=False)

    op.create_table('recalibraciones',
    sa.Column('id', sa.Integer(), nullable=False),
    sa.Column('usuario_id', sa.Integer(), nullable=False),
    sa.Column('semana', sa.Integer(), nullable=False),
    sa.Column('desde', sa.Date(), nullable=False),
    sa.Column('hasta', sa.Date(), nullable=False),
    sa.Column('adherencia', sa.Float(), nullable=True),
    sa.Column('regla', sa.String(length=20), nullable=False),
    sa.Column('simplificado', sa.Boolean(), nullable=False),
    sa.Column('nivel_meta', sa.Integer(), nullable=False),
    sa.Column('mensaje', sa.Text(), nullable=False),
    sa.Column('meta_kcal_antes', sa.Float(), nullable=True),
    sa.Column('meta_kcal_despues', sa.Float(), nullable=True),
    sa.Column('alzas', sa.JSON(), nullable=False),
    sa.Column('dificultad', sa.String(length=20), nullable=True),
    sa.Column('creado_en', sa.DateTime(timezone=True), server_default=sa.text('(CURRENT_TIMESTAMP)'), nullable=False),
    sa.ForeignKeyConstraint(['usuario_id'], ['usuarios.id'], ),
    sa.PrimaryKeyConstraint('id'),
    sa.UniqueConstraint('usuario_id', 'semana')
    )
    with op.batch_alter_table('recalibraciones', schema=None) as batch_op:
        batch_op.create_index(batch_op.f('ix_recalibraciones_usuario_id'), ['usuario_id'], unique=False)

    with op.batch_alter_table('comidas_planificadas', schema=None) as batch_op:
        batch_op.add_column(sa.Column('proteinas_g', sa.Float(), nullable=True))
        batch_op.add_column(sa.Column('grasas_g', sa.Float(), nullable=True))
        batch_op.add_column(sa.Column('carbohidratos_g', sa.Float(), nullable=True))

    with op.batch_alter_table('planes', schema=None) as batch_op:
        batch_op.add_column(sa.Column('simplificado', sa.Boolean(), nullable=False, server_default=sa.false()))

    with op.batch_alter_table('preparaciones', schema=None) as batch_op:
        batch_op.add_column(sa.Column('tiempo_min', sa.Integer(), nullable=True))

    for tabla, clave, columna, tipo in CIFRADAS:
        _convertir(tabla, clave, columna, sa.Text(), lambda v, t=tipo: _a_texto_cifrado(v, t))


def downgrade() -> None:
    for tabla, clave, columna, tipo in CIFRADAS:
        _convertir(tabla, clave, columna, sa.JSON() if tipo == "json" else sa.Float(),
                   lambda v, t=tipo: _de_texto_cifrado(v, t))

    with op.batch_alter_table('preparaciones', schema=None) as batch_op:
        batch_op.drop_column('tiempo_min')

    with op.batch_alter_table('planes', schema=None) as batch_op:
        batch_op.drop_column('simplificado')

    with op.batch_alter_table('comidas_planificadas', schema=None) as batch_op:
        batch_op.drop_column('carbohidratos_g')
        batch_op.drop_column('grasas_g')
        batch_op.drop_column('proteinas_g')

    with op.batch_alter_table('recalibraciones', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_recalibraciones_usuario_id'))
    op.drop_table('recalibraciones')
    with op.batch_alter_table('metas_energeticas', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_metas_energeticas_usuario_id'))
    op.drop_table('metas_energeticas')
    with op.batch_alter_table('alertas', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_alertas_usuario_id'))
    op.drop_table('alertas')
