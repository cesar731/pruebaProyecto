from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
import auth
import models
import database
from datetime import datetime

# Inicializar FastAPI
app = FastAPI(title="API de Concesionario de Autos", version="1.0")

# Crear tablas (si no existen)
models.Base.metadata.create_all(bind=database.engine)

# =====================
# SCHEMAS (Pydantic)
# =====================

class LoginData(BaseModel):
    email: str
    password: str

class AutoCreate(BaseModel):
    marca: str
    modelo: str
    año: int
    precio: float
    descripcion: str = None
    imagen_principal_url: str = None
    categoria_id: int = None
    motor: str = None
    caballos_fuerza: int = None
    torque: int = None
    aceleracion_0_100: float = None
    velocidad_maxima: int = None
    transmision: str = None
    traccion: str = None
    tipo_combustible: str = None
    consumo_ciudad: float = None
    consumo_autopista: float = None
    capacidad_pasajeros: int = None
    peso: float = None
    longitud: float = None
    ancho: float = None
    altura: float = None

class AutoUpdate(BaseModel):
    marca: str = None
    modelo: str = None
    año: int = None
    precio: float = None
    descripcion: str = None
    imagen_principal_url: str = None

class AsesoriaCreate(BaseModel):
    auto_id: int
    asunto: str
    mensaje: str

class AsesoriaResponse(BaseModel):
    asesoria_id: int
    auto_id: int
    asunto: str
    mensaje: str
    respuesta: str = None
    estado: str
    fecha_creacion: datetime
    class Config:
        orm_mode = True

class AccesorioCreate(BaseModel):
    nombre: str
    descripcion: str
    categoria_id: int = None
    precio: float
    cantidad_inventario: int
    codigo_sku: str = None
    imagen_url: str = None
    es_destacado: bool = False

class ItemCarritoCreate(BaseModel):
    auto_id: int = None
    accesorio_id: int = None
    cantidad: int = 1

class PedidoCreate(BaseModel):
    direccion_envio: str
    direccion_facturacion: str
    metodo_pago: str

# =====================
# RUTA DE LOGIN
# =====================

@app.post("/login")
def login(data: LoginData, db: Session = Depends(database.SessionLocal)):
    user = auth.authenticate_user(db, data.email, data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email o contraseña incorrectos",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = auth.create_access_token(data={"sub": user.email})
    return {"access_token": access_token, "token_type": "bearer"}

# =====================
# USUARIOS
# =====================

@app.get("/perfil")
def ver_perfil(current_user: models.Usuario = Depends(auth.get_current_user)):
    return {
        "usuario_id": current_user.usuario_id,
        "nombre_usuario": current_user.nombre_usuario,
        "email": current_user.email,
        "nombre": current_user.nombre,
        "apellido": current_user.apellido,
        "rol": db.query(models.Rol).get(current_user.rol_id).nombre_rol if current_user.rol_id else None
    }

# =====================
# AUTOMÓVILES
# =====================

@app.post("/autos/", response_model=dict)
def crear_auto(
    auto: AutoCreate,
    db: Session = Depends(database.SessionLocal),
    current_user: models.Usuario = Depends(auth.get_current_user)
):
    # Verificar permisos
    rol = db.query(models.Rol).get(current_user.rol_id)
    if not rol or rol.nombre_rol not in ["administrador", "asesor"]:
        raise HTTPException(status_code=403, detail="No tienes permiso para agregar autos")
    
    db_auto = models.Automovil(**auto.dict(), creador_id=current_user.usuario_id)
    db.add(db_auto)
    db.commit()
    db.refresh(db_auto)

    # Log de actividad
    log = models.LogActividad(
        usuario_id=current_user.usuario_id,
        accion="crear_auto",
        modulo="automoviles",
        detalles=f"Creó el auto {auto.marca} {auto.modelo}"
    )
    db.add(log)
    db.commit()

    return db_auto

@app.get("/autos/", response_model=list[dict])
def listar_autos(db: Session = Depends(database.SessionLocal)):
    autos = db.query(models.Automovil).all()
    return [
        {
            "auto_id": auto.auto_id,
            "marca": auto.marca,
            "modelo": auto.modelo,
            "año": auto.año,
            "precio": float(auto.precio) if auto.precio else None,
            "descripcion": auto.descripcion,
            "imagen_principal_url": auto.imagen_principal_url,
            "creador": f"{auto.creador.nombre} {auto.creador.apellido}" if auto.creador else "N/A"
        }
        for auto in autos
    ]

@app.get("/autos/{auto_id}", response_model=dict)
def ver_auto(auto_id: int, db: Session = Depends(database.SessionLocal)):
    auto = db.query(models.Automovil).filter(models.Automovil.auto_id == auto_id).first()
    if not auto:
        raise HTTPException(status_code=404, detail="Auto no encontrado")
    
    return {
        "auto_id": auto.auto_id,
        "marca": auto.marca,
        "modelo": auto.modelo,
        "año": auto.año,
        "precio": float(auto.precio),
        "descripcion": auto.descripcion,
        "imagen_principal_url": auto.imagen_principal_url,
        "motor": auto.motor,
        "caballos_fuerza": auto.caballos_fuerza,
        "torque": auto.torque,
        "aceleracion_0_100": auto.aceleracion_0_100,
        "velocidad_maxima": auto.velocidad_maxima,
        "transmision": auto.transmision,
        "traccion": auto.traccion,
        "tipo_combustible": auto.tipo_combustible,
        "consumo_ciudad": auto.consumo_ciudad,
        "consumo_autopista": auto.consumo_autopista,
        "capacidad_pasajeros": auto.capacidad_pasajeros,
        "peso": auto.peso,
        "longitud": auto.longitud,
        "ancho": auto.ancho,
        "altura": auto.altura,
        "creador": {
            "nombre": auto.creador.nombre,
            "apellido": auto.creador.apellido,
            "email": auto.creador.email
        } if auto.creador else None
    }

@app.put("/autos/{auto_id}")
def actualizar_auto(
    auto_id: int,
    auto: AutoUpdate,
    db: Session = Depends(database.SessionLocal),
    current_user: models.Usuario = Depends(auth.get_current_user)
):
    db_auto = db.query(models.Automovil).filter(models.Automovil.auto_id == auto_id).first()
    if not db_auto:
        raise HTTPException(status_code=404, detail="Auto no encontrado")
    
    rol = db.query(models.Rol).get(current_user.rol_id)
    if rol.nombre_rol not in ["administrador", "asesor"]:
        raise HTTPException(status_code=403, detail="Permiso denegado")
    
    for key, value in auto.dict(exclude_unset=True):
        setattr(db_auto, key, value)
    
    db.commit()
    db.refresh(db_auto)
    return db_auto

@app.delete("/autos/{auto_id}")
def eliminar_auto(
    auto_id: int,
    db: Session = Depends(database.SessionLocal),
    current_user: models.Usuario = Depends(auth.get_current_user)
):
    auto = db.query(models.Automovil).filter(models.Automovil.auto_id == auto_id).first()
    if not auto:
        raise HTTPException(status_code=404, detail="Auto no encontrado")
    
    rol = db.query(models.Rol).get(current_user.rol_id)
    if rol.nombre_rol not in ["administrador"]:
        raise HTTPException(status_code=403, detail="Solo el administrador puede eliminar autos")
    
    db.delete(auto)
    db.commit()
    return {"mensaje": "Auto eliminado correctamente"}

# =====================
# ASESORÍAS
# =====================

@app.post("/asesorias/", response_model=AsesoriaResponse)
def crear_asesoria(
     AsesoriaCreate,
    db: Session = Depends(database.SessionLocal),
    current_user: models.Usuario = Depends(auth.get_current_user)
):
    auto = db.query(models.Automovil).filter(models.Automovil.auto_id == data.auto_id).first()
    if not auto:
        raise HTTPException(status_code=404, detail="Auto no encontrado")
    
    db_asesoria = models.Asesoria(
        usuario_id=current_user.usuario_id,
        auto_id=data.auto_id,
        asunto=data.asunto,
        mensaje=data.mensaje
    )
    db.add(db_asesoria)
    db.commit()
    db.refresh(db_asesoria)
    return db_asesoria

@app.get("/asesorias/mis", response_model=list[AsesoriaResponse])
def mis_asesorias(
    db: Session = Depends(database.SessionLocal),
    current_user: models.Usuario = Depends(auth.get_current_user)
):
    return db.query(models.Asesoria).filter(models.Asesoria.usuario_id == current_user.usuario_id).all()

@app.get("/asesorias/pendientes")
def asesorias_pendientes(
    db: Session = Depends(database.SessionLocal),
    current_user: models.Usuario = Depends(auth.get_current_user)
):
    rol = db.query(models.Rol).get(current_user.rol_id)
    if rol.nombre_rol not in ["asesor", "administrador"]:
        raise HTTPException(status_code=403, detail="Acceso denegado")
    
    return db.query(models.Asesoria).filter(models.Asesoria.estado == "pendiente").all()

# =====================
# ACCESORIOS
# =====================

@app.get("/accesorios/")
def listar_accesorios(db: Session = Depends(database.SessionLocal)):
    accesorios = db.query(models.Accesorio).all()
    return [
        {
            "accesorio_id": a.accesorio_id,
            "nombre": a.nombre,
            "precio": float(a.precio),
            "cantidad_inventario": a.cantidad_inventario,
            "imagen_url": a.imagen_url,
            "categoria": db.query(models.CategoriaAccesorio).get(a.categoria_id).nombre if a.categoria_id else None
        }
        for a in accesorios
    ]

# =====================
# CARRITO DE COMPRAS
# =====================

@app.get("/carrito/")
def ver_carrito(
    db: Session = Depends(database.SessionLocal),
    current_user: models.Usuario = Depends(auth.get_current_user)
):
    carrito = db.query(models.CarritoCompra).filter(models.CarritoCompra.usuario_id == current_user.usuario_id).first()
    if not carrito:
        return {"items": [], "total": 0}
    
    items = db.query(models.ItemCarrito).filter(models.ItemCarrito.carrito_id == carrito.carrito_id).all()
    total = sum(float(item.precio_unitario) * item.cantidad for item in items)
    
    return {
        "items": [
            {
                "item_id": item.item_id,
                "auto_id": item.auto_id,
                "accesorio_id": item.accesorio_id,
                "cantidad": item.cantidad,
                "precio_unitario": float(item.precio_unitario),
                "nombre": item.automovil.marca + " " + item.automovil.modelo if item.automovil else item.accesorio.nombre if item.accesorio else "N/A"
            }
            for item in items
        ],
        "total": total
    }

@app.post("/carrito/")
def agregar_al_carrito(
     ItemCarritoCreate,
    db: Session = Depends(database.SessionLocal),
    current_user: models.Usuario = Depends(auth.get_current_user)
):
    carrito = db.query(models.CarritoCompra).filter(models.CarritoCompra.usuario_id == current_user.usuario_id).first()
    if not carrito:
        carrito = models.CarritoCompra(usuario_id=current_user.usuario_id)
        db.add(carrito)
        db.commit()
        db.refresh(carrito)
    
    precio = 0
    if data.auto_id:
        auto = db.query(models.Automovil).get(data.auto_id)
        if not auto:
            raise HTTPException(status_code=404, detail="Auto no encontrado")
        precio = auto.precio
    elif data.accesorio_id:
        acc = db.query(models.Accesorio).get(data.accesorio_id)
        if not acc:
            raise HTTPException(status_code=404, detail="Accesorio no encontrado")
        precio = acc.precio
    else:
        raise HTTPException(status_code=400, detail="Debe proporcionar auto_id o accesorio_id")
    
    item = models.ItemCarrito(
        carrito_id=carrito.carrito_id,
        auto_id=data.auto_id,
        accesorio_id=data.accesorio_id,
        cantidad=data.cantidad,
        precio_unitario=precio
    )
    db.add(item)
    db.commit()
    return {"mensaje": "Agregado al carrito"}

# =====================
# PEDIDOS
# =====================

@app.post("/pedidos/")
def crear_pedido(
     PedidoCreate,
    db: Session = Depends(database.SessionLocal),
    current_user: models.Usuario = Depends(auth.get_current_user)
):
    carrito = db.query(models.CarritoCompra).filter(models.CarritoCompra.usuario_id == current_user.usuario_id).first()
    if not carrito:
        raise HTTPException(status_code=400, detail="Carrito vacío")
    
    items = db.query(models.ItemCarrito).filter(models.ItemCarrito.carrito_id == carrito.carrito_id).all()
    if not items:
        raise HTTPException(status_code=400, detail="Carrito vacío")
    
    total = sum(float(item.precio_unitario) * item.cantidad for item in items)
    
    pedido = models.Pedido(
        usuario_id=current_user.usuario_id,
        monto_total=total,
        direccion_envio=data.direccion_envio,
        direccion_facturacion=data.direccion_facturacion,
        metodo_pago=data.metodo_pago
    )
    db.add(pedido)
    db.commit()
    db.refresh(pedido)
    
    # Limpiar carrito
    db.query(models.ItemCarrito).filter(models.ItemCarrito.carrito_id == carrito.carrito_id).delete()
    db.commit()
    
    return {"mensaje": "Pedido creado", "pedido_id": pedido.pedido_id, "total": total}

# =====================
# COMPARACIONES
# =====================

@app.post("/comparaciones/")
def crear_comparacion(
    auto_ids: list[int],
    nombre: str = "Comparación",
    db: Session = Depends(database.SessionLocal),
    current_user: models.Usuario = Depends(auth.get_current_user)
):
    if len(auto_ids) < 2:
        raise HTTPException(status_code=400, detail="Necesitas al menos 2 autos para comparar")
    
    comparacion = models.ComparacionGuardada(
        usuario_id=current_user.usuario_id,
        nombre=nombre
    )
    db.add(comparacion)
    db.commit()
    db.refresh(comparacion)
    
    for auto_id in auto_ids:
        auto = db.query(models.Automovil).get(auto_id)
        if auto:
            comp_item = models.AutoComparacion(
                comparacion_id=comparacion.comparacion_id,
                auto_id=auto_id
            )
            db.add(comp_item)
    
    db.commit()
    return {"mensaje": "Comparación guardada", "comparacion_id": comparacion.comparacion_id}

# =====================
# HEALTH CHECK
# =====================

@app.get("/")
def home():
    return {"mensaje": "API del concesionario de autos funcionando correctamente"}