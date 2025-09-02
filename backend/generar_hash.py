from passlib.context import CryptContext

# Configuración para encriptar contraseñas
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Contraseña que quieres encriptar
contraseña = "admin123"

# Generar el hash
hash = pwd_context.hash(contraseña)

# Mostrar el resultado
print("Contraseña:", contraseña)
print("Hash generado:")
print(hash)