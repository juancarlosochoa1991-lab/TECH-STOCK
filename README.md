
# TECH STOCK

## Sistema inteligente de gestión de inventario

Proyecto final del curso de Lenguajes de Programación de la Universidad Tecnológica del Perú (UTP) - 2026.

## Descripción del proyecto

TECH STOCK es un sistema web diseñado para administrar el inventario de equipos tecnológicos, integrando diferentes paradigmas de programación mediante Python, Haskell y Prolog.

## Funcionalidades

- Inicio y cierre de sesión.
- Panel administrativo con indicadores.
- Gestión de equipos tecnológicos.
- Gestión de categorías.
- Registro de entradas y salidas.
- Control de stock.
- Generación de reportes y estadísticas.
- Diagnóstico lógico de inventario.
- Gestión de usuarios.
- Control de acceso mediante roles.
- Activación y desactivación de usuarios.

## Tecnologías utilizadas

| Tecnología | Aplicación |
|---|---|
| Python | Lógica del sistema y programación multiparadigma |
| Flask | Desarrollo de la aplicación web |
| Haskell | Programación funcional y reportes |
| Prolog | Programación lógica y diagnóstico de inventario |
| MySQL / MariaDB | Base de datos relacional |
| HTML5 | Estructura de las interfaces |
| CSS3 | Diseño de interfaces |
| Bootstrap Icons | Iconografía |
| Werkzeug | Seguridad de contraseñas |
| XAMPP | Servidor local de base de datos |
| Visual Studio Code | Entorno de desarrollo |
| Git y GitHub | Control de versiones |

## Paradigmas de programación

### Python - Multiparadigma

Permite administrar las operaciones del sistema, gestionar usuarios, conectar la base de datos y controlar las interfaces web.

### Haskell - Programación funcional

Permite realizar cálculos, procesamiento de información y generación de estadísticas del inventario.

### Prolog - Programación lógica

Permite aplicar reglas de inferencia para identificar equipos sin stock, con stock bajo o con stock normal, generando recomendaciones de reposición.

## Requisitos de instalación

- Python
- XAMPP con MySQL o MariaDB
- SWI-Prolog
- GHC y runghc para Haskell
- Git
- Navegador web

## Instalación del proyecto

### 1. Clonar el repositorio

```bash
git clone https://github.com/juancarlosochoa1991-lab/TECH-STOCK.git
cd TECH-STOCK
```

### 2. Crear el entorno virtual

```powershell
python -m venv .venv
```

### 3. Activar el entorno virtual en Windows

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Instalar las dependencias

```powershell
python -m pip install -r requirements.txt
```

### 5. Configurar la base de datos

Iniciar MySQL desde XAMPP.

Ingresar a phpMyAdmin:

http://localhost/phpmyadmin

Importar el archivo tech_stock_db.sql en una instalación nueva.

Configurar los parámetros de conexión según el entorno local.

### 6. Crear el usuario administrador

```powershell
python crear_usuario.py
```

Ingresar una contraseña segura de al menos ocho caracteres.

Usuario: admin

### 7. Verificar la conexión

```powershell
python database.py
```

### 8. Ejecutar el sistema

```powershell
python app.py
```

Ingresar desde el navegador:

http://127.0.0.1:5000

## Seguridad

El sistema contempla contraseñas protegidas mediante hash, autenticación de usuarios, sesiones y control de acceso mediante roles de administrador y operador.

Por seguridad, el archivo SQL no incluye contraseñas ni cuentas de usuarios.

## Finalidad académica

Demostrar la integración de los paradigmas de programación multiparadigma, funcional y lógica en una aplicación orientada a solucionar necesidades de gestión de inventario tecnológico.

## Universidad

Universidad Tecnológica del Perú - UTP

Carrera: Ingeniería de Sistemas

Curso: Lenguajes de Programación

Año: 2026
