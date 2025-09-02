# backend/models.py
from sqlalchemy import Column, Integer, String, Boolean, DateTime, DECIMAL, Text, ForeignKey, UniqueConstraint
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class Rol(Base):
    __tablename__ = "roles"
    rol_id = Column(Integer, primary_key=True, index=True)
    nombre_rol = Column(String(50), unique=True, nullable=False)
    descripcion = Column(Text)
    fecha_creacion = Column(DateTime, default=datetime.utcnow)

class Permiso(Base):
    __tablename__ = "permisos"
    permiso_id = Column(Integer, primary_key=True, index=True)
    nombre_permiso = Column(String(100), unique=True, nullable=False)
    descripcion = Column(Text)
    modulo = Column(String(50), nullable=False)
    fecha_creacion = Column(DateTime, default=datetime.utcnow)

class RolPermiso(Base):
    __tablename__ = "rol_permisos"
    rol_permiso_id = Column(Integer, primary_key=True, index=True)
    rol_id = Column(Integer, ForeignKey("roles.rol_id"))
    permiso_id = Column(Integer, ForeignKey("permisos.permiso_id"))
    fecha_asignacion = Column(DateTime, default=datetime.utcnow)
    __table_args__ = (UniqueConstraint('rol_id', 'permiso_id'),)

class Usuario(Base):
    __tablename__ = "usuarios"
    usuario_id = Column(Integer, primary_key=True, index=True)
    nombre_usuario = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    contrasena_hash = Column(String(255), nullable=False)
    nombre = Column(String(50))
    apellido = Column(String(50))
    telefono = Column(String(20))
    direccion = Column(Text)
    fecha_creacion = Column(DateTime, default=datetime.utcnow)
    fecha_actualizacion = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    es_administrador = Column(Boolean, default=False)
    
    rol_id = Column(Integer, ForeignKey("roles.rol_id"))
    rol = relationship("Rol")

    automoviles = relationship("Automovil", back_populates="creador")
    asesorias = relationship("Asesoria", back_populates="usuario")
    pedidos = relationship("Pedido", back_populates="usuario")
    carritos = relationship("CarritoCompra", back_populates="usuario")
    comparaciones = relationship("ComparacionGuardada", back_populates="usuario")
    log_actividades = relationship("LogActividad", back_populates="usuario")

class CategoriaVehiculo(Base):
    __tablename__ = "categorias_vehiculos"
    categoria_id = Column(Integer, primary_key=True, index=True)
    nombre_categoria = Column(String(100), unique=True, nullable=False)
    descripcion = Column(Text)
    fecha_creacion = Column(DateTime, default=datetime.utcnow)

    automoviles = relationship("Automovil", back_populates="categoria")

class Automovil(Base):
    __tablename__ = "automoviles"
    auto_id = Column(Integer, primary_key=True, index=True)
    categoria_id = Column(Integer, ForeignKey("categorias_vehiculos.categoria_id"))
    marca = Column(String(50), nullable=False)
    modelo = Column(String(50), nullable=False)
    año = Column(Integer, nullable=False)
    precio = Column(DECIMAL(12, 2))
    motor = Column(String(100))
    caballos_fuerza = Column(Integer)
    torque = Column(Integer)
    aceleracion_0_100 = Column(DECIMAL(4, 2))
    velocidad_maxima = Column(Integer)
    transmision = Column(String(50))
    traccion = Column(String(50))
    tipo_combustible = Column(String(50))
    consumo_ciudad = Column(DECIMAL(4, 2))
    consumo_autopista = Column(DECIMAL(4, 2))
    capacidad_pasajeros = Column(Integer)
    peso = Column(DECIMAL(8, 2))
    longitud = Column(DECIMAL(6, 2))
    ancho = Column(DECIMAL(6, 2))
    altura = Column(DECIMAL(6, 2))
    descripcion = Column(Text)
    imagen_principal_url = Column(String(255))
    fecha_creacion = Column(DateTime, default=datetime.utcnow)
    fecha_actualizacion = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    categoria = relationship("CategoriaVehiculo", back_populates="automoviles")
    creador = relationship("Usuario", back_populates="automoviles")
    imagenes = relationship("ImagenAuto", back_populates="automovil")
    asesorias = relationship("Asesoria", back_populates="automovil")
    autos_comparacion = relationship("AutoComparacion", back_populates="automovil")
    items_carrito = relationship("ItemCarrito", back_populates="automovil")

class ImagenAuto(Base):
    __tablename__ = "imagenes_autos"
    imagen_id = Column(Integer, primary_key=True, index=True)
    auto_id = Column(Integer, ForeignKey("automoviles.auto_id"), nullable=False)
    imagen_url = Column(String(255), nullable=False)
    es_principal = Column(Boolean, default=False)
    descripcion_imagen = Column(String(100))

    automovil = relationship("Automovil", back_populates="imagenes")

# ... (el resto de los modelos ya los tienes)
# Puedes copiarlos del mensaje anterior si los necesitas completos