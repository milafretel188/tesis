-- Estructura de la base de datos de la plataforma (PostgreSQL), generada desde app/models.py.
-- En la plataforma se crea con las migraciones de Alembic; este archivo es solo de referencia.

CREATE TABLE alimentos (
	id SERIAL NOT NULL, 
	codigo VARCHAR(20) NOT NULL, 
	nombre VARCHAR(160) NOT NULL, 
	grupo VARCHAR(60) NOT NULL, 
	energia_kcal FLOAT NOT NULL, 
	proteinas_g FLOAT NOT NULL, 
	grasas_g FLOAT NOT NULL, 
	carbohidratos_g FLOAT NOT NULL, 
	fibra_g FLOAT, 
	fraccion_comestible FLOAT NOT NULL, 
	fruta_o_verdura BOOLEAN NOT NULL, 
	PRIMARY KEY (id)
);
CREATE UNIQUE INDEX ix_alimentos_codigo ON alimentos (codigo);

CREATE TABLE corridas_extraccion (
	id SERIAL NOT NULL, 
	inicio TIMESTAMP WITH TIME ZONE NOT NULL, 
	fin TIMESTAMP WITH TIME ZONE, 
	estado VARCHAR(15) NOT NULL, 
	registros_nuevos INTEGER NOT NULL, 
	registros_actualizados INTEGER NOT NULL, 
	errores TEXT, 
	PRIMARY KEY (id)
);

CREATE TABLE precios (
	id SERIAL NOT NULL, 
	fecha DATE NOT NULL, 
	fuente VARCHAR(30) NOT NULL, 
	tipo VARCHAR(15) NOT NULL, 
	mercado VARCHAR(80) NOT NULL, 
	ciudad VARCHAR(60) NOT NULL, 
	ubigeo VARCHAR(6) NOT NULL, 
	producto VARCHAR(120) NOT NULL, 
	unidad VARCHAR(30), 
	precio FLOAT NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (fecha, fuente, ubigeo, mercado, producto)
);
CREATE INDEX ix_precios_fecha ON precios (fecha);
CREATE INDEX ix_precios_producto ON precios (producto);

CREATE TABLE preparaciones (
	id SERIAL NOT NULL, 
	nombre VARCHAR(160) NOT NULL, 
	tipo_comida VARCHAR(15) NOT NULL, 
	porciones INTEGER NOT NULL, 
	pasos TEXT NOT NULL, 
	revisada BOOLEAN NOT NULL, 
	activa BOOLEAN NOT NULL, 
	tiempo_min INTEGER, 
	PRIMARY KEY (id), 
	UNIQUE (nombre)
);
CREATE INDEX ix_preparaciones_tipo_comida ON preparaciones (tipo_comida);

CREATE TABLE usuarios (
	id SERIAL NOT NULL, 
	email VARCHAR(254) NOT NULL, 
	hash_clave VARCHAR(255) NOT NULL, 
	rol VARCHAR(20) NOT NULL, 
	creado_en TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	PRIMARY KEY (id)
);
CREATE UNIQUE INDEX ix_usuarios_email ON usuarios (email);

CREATE TABLE alertas (
	id SERIAL NOT NULL, 
	usuario_id INTEGER NOT NULL, 
	fecha DATE NOT NULL, 
	tipo VARCHAR(30) NOT NULL, 
	mensaje TEXT NOT NULL, 
	meta_kcal_antes FLOAT NOT NULL, 
	meta_kcal_despues FLOAT NOT NULL, 
	leida BOOLEAN NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (usuario_id, fecha, tipo), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id)
);
CREATE INDEX ix_alertas_usuario_id ON alertas (usuario_id);

CREATE TABLE consentimientos (
	id SERIAL NOT NULL, 
	usuario_id INTEGER NOT NULL, 
	version VARCHAR(30) NOT NULL, 
	aceptado_en TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id)
);
CREATE INDEX ix_consentimientos_usuario_id ON consentimientos (usuario_id);

CREATE TABLE cribados (
	id SERIAL NOT NULL, 
	usuario_id INTEGER NOT NULL, 
	scoff_puntaje INTEGER NOT NULL, 
	respuestas TEXT NOT NULL, 
	apto BOOLEAN NOT NULL, 
	realizado_en TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id)
);
CREATE INDEX ix_cribados_usuario_id ON cribados (usuario_id);

CREATE TABLE equivalencias (
	id SERIAL NOT NULL, 
	producto_sisap VARCHAR(120) NOT NULL, 
	alimento_id INTEGER NOT NULL, 
	kg_por_unidad FLOAT NOT NULL, 
	revisado BOOLEAN NOT NULL, 
	nota TEXT, 
	PRIMARY KEY (id), 
	FOREIGN KEY(alimento_id) REFERENCES alimentos (id)
);
CREATE INDEX ix_equivalencias_alimento_id ON equivalencias (alimento_id);
CREATE UNIQUE INDEX ix_equivalencias_producto_sisap ON equivalencias (producto_sisap);

CREATE TABLE ingredientes (
	id SERIAL NOT NULL, 
	preparacion_id INTEGER NOT NULL, 
	alimento_id INTEGER NOT NULL, 
	cantidad_g FLOAT NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (preparacion_id, alimento_id), 
	FOREIGN KEY(preparacion_id) REFERENCES preparaciones (id), 
	FOREIGN KEY(alimento_id) REFERENCES alimentos (id)
);
CREATE INDEX ix_ingredientes_preparacion_id ON ingredientes (preparacion_id);

CREATE TABLE logros (
	id SERIAL NOT NULL, 
	usuario_id INTEGER NOT NULL, 
	codigo VARCHAR(30) NOT NULL, 
	obtenido_en DATE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (usuario_id, codigo), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id)
);
CREATE INDEX ix_logros_usuario_id ON logros (usuario_id);

CREATE TABLE metas_energeticas (
	id SERIAL NOT NULL, 
	usuario_id INTEGER NOT NULL, 
	fecha DATE NOT NULL, 
	peso_kg TEXT NOT NULL, 
	tmr_kcal FLOAT NOT NULL, 
	get_kcal FLOAT NOT NULL, 
	meta_kcal FLOAT NOT NULL, 
	ajuste_kcal FLOAT NOT NULL, 
	motivo VARCHAR(20) NOT NULL, 
	creado_en TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id)
);
CREATE INDEX ix_metas_energeticas_usuario_id ON metas_energeticas (usuario_id);

CREATE TABLE momentos_comida (
	id SERIAL NOT NULL, 
	usuario_id INTEGER NOT NULL, 
	tipo_comida VARCHAR(15) NOT NULL, 
	momento VARCHAR(120) NOT NULL, 
	hora VARCHAR(5) NOT NULL, 
	recordatorio BOOLEAN NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (usuario_id, tipo_comida), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id)
);
CREATE INDEX ix_momentos_comida_usuario_id ON momentos_comida (usuario_id);

CREATE TABLE notificaciones (
	id SERIAL NOT NULL, 
	usuario_id INTEGER NOT NULL, 
	fecha DATE NOT NULL, 
	clave VARCHAR(30) NOT NULL, 
	titulo VARCHAR(120) NOT NULL, 
	cuerpo TEXT NOT NULL, 
	dispositivos INTEGER NOT NULL, 
	enviado_en TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (usuario_id, fecha, clave), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id)
);
CREATE INDEX ix_notificaciones_usuario_id ON notificaciones (usuario_id);

CREATE TABLE perfiles (
	usuario_id INTEGER NOT NULL, 
	edad INTEGER NOT NULL, 
	sexo VARCHAR(1) NOT NULL, 
	talla_cm FLOAT NOT NULL, 
	nivel_actividad VARCHAR(20) NOT NULL, 
	distrito VARCHAR(60) NOT NULL, 
	presupuesto_diario FLOAT NOT NULL, 
	preferencias JSON NOT NULL, 
	alergias TEXT NOT NULL, 
	actualizado_en TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	PRIMARY KEY (usuario_id), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id)
);

CREATE TABLE planes (
	id SERIAL NOT NULL, 
	usuario_id INTEGER NOT NULL, 
	inicio DATE NOT NULL, 
	meta_kcal FLOAT NOT NULL, 
	presupuesto_diario FLOAT NOT NULL, 
	costo_semanal FLOAT NOT NULL, 
	variedad_relajada BOOLEAN NOT NULL, 
	vigente BOOLEAN NOT NULL, 
	simplificado BOOLEAN NOT NULL, 
	segundos FLOAT NOT NULL, 
	generado_en TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id)
);
CREATE INDEX ix_planes_usuario_id ON planes (usuario_id);

CREATE TABLE platos_rechazados (
	id SERIAL NOT NULL, 
	usuario_id INTEGER NOT NULL, 
	preparacion_id INTEGER NOT NULL, 
	rechazado_en TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (usuario_id, preparacion_id), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id), 
	FOREIGN KEY(preparacion_id) REFERENCES preparaciones (id)
);
CREATE INDEX ix_platos_rechazados_usuario_id ON platos_rechazados (usuario_id);

CREATE TABLE recalibraciones (
	id SERIAL NOT NULL, 
	usuario_id INTEGER NOT NULL, 
	semana INTEGER NOT NULL, 
	desde DATE NOT NULL, 
	hasta DATE NOT NULL, 
	adherencia FLOAT, 
	regla VARCHAR(20) NOT NULL, 
	simplificado BOOLEAN NOT NULL, 
	nivel_meta INTEGER NOT NULL, 
	mensaje TEXT NOT NULL, 
	meta_kcal_antes FLOAT, 
	meta_kcal_despues FLOAT, 
	alzas JSON NOT NULL, 
	dificultad VARCHAR(20), 
	creado_en TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (usuario_id, semana), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id)
);
CREATE INDEX ix_recalibraciones_usuario_id ON recalibraciones (usuario_id);

CREATE TABLE registros_comida (
	id SERIAL NOT NULL, 
	usuario_id INTEGER NOT NULL, 
	fecha DATE NOT NULL, 
	tipo_comida VARCHAR(15) NOT NULL, 
	preparacion_id INTEGER, 
	registrado_en TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (usuario_id, fecha, tipo_comida), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id), 
	FOREIGN KEY(preparacion_id) REFERENCES preparaciones (id)
);
CREATE INDEX ix_registros_comida_fecha ON registros_comida (fecha);
CREATE INDEX ix_registros_comida_usuario_id ON registros_comida (usuario_id);

CREATE TABLE registros_peso (
	id SERIAL NOT NULL, 
	usuario_id INTEGER NOT NULL, 
	fecha DATE NOT NULL, 
	peso_kg TEXT NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (usuario_id, fecha), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id)
);
CREATE INDEX ix_registros_peso_usuario_id ON registros_peso (usuario_id);

CREATE TABLE suscripciones_push (
	id SERIAL NOT NULL, 
	usuario_id INTEGER NOT NULL, 
	endpoint VARCHAR(500) NOT NULL, 
	p256dh VARCHAR(200) NOT NULL, 
	auth VARCHAR(100) NOT NULL, 
	creado_en TIMESTAMP WITH TIME ZONE DEFAULT now() NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(usuario_id) REFERENCES usuarios (id), 
	UNIQUE (endpoint)
);
CREATE INDEX ix_suscripciones_push_usuario_id ON suscripciones_push (usuario_id);

CREATE TABLE comidas_planificadas (
	id SERIAL NOT NULL, 
	plan_id INTEGER NOT NULL, 
	dia INTEGER NOT NULL, 
	tipo_comida VARCHAR(15) NOT NULL, 
	preparacion_id INTEGER NOT NULL, 
	tamano FLOAT NOT NULL, 
	energia_kcal FLOAT NOT NULL, 
	costo FLOAT NOT NULL, 
	proteinas_g FLOAT, 
	grasas_g FLOAT, 
	carbohidratos_g FLOAT, 
	PRIMARY KEY (id), 
	FOREIGN KEY(plan_id) REFERENCES planes (id), 
	FOREIGN KEY(preparacion_id) REFERENCES preparaciones (id)
);
CREATE INDEX ix_comidas_planificadas_plan_id ON comidas_planificadas (plan_id);
