# Mesa de Ayuda TI — IESTP "Ramón Copaja"

Sistema web de gestión de incidencias y soporte técnico institucional desarrollado bajo una arquitectura **cliente-servidor** para el **Instituto de Educación Superior Tecnológico Público "Ramón Copaja" (Tarata — Tacna)**, correspondiente a la evaluación de la **Semana 16 — Gestión de Servicios TI**.

---

## Características Principales

- **Gestión de Tickets de Soporte TI:** Registro, clasificación por categoría/prioridad, asignación técnica, seguimiento con historial de auditoría y cierre de incidencias.
- **Control de Acceso Basado en Roles (RBAC):**
  - `Solicitante`: Registra nuevas incidencias y consulta el estado e historial de sus tickets.
  - `Tecnico`: Visualiza los tickets asignados, diagnostica, actualiza estados y documenta soluciones técnicas.
  - `Administrador`: Administra usuarios, categorías, asignaciones globales, indicadores y supervisión general del servicio.
- **Ciclo de Vida Estandarizado de Incidencias:**
  1. `Recibido`
  2. `Revisado`
  3. `En proceso`
  4. `Solucionado`
- **Trazabilidad Completa:** Registro automático de cambios de estado, observaciones y responsables en la tabla `ticket_historial`.
- **Identidad Institucional:** Interfaz web responsiva con paleta institucional guinda/granate y dorado, adaptada a los lineamientos visuales del IESTP "Ramón Copaja".

---

## Arquitectura y Stack Tecnológico

| Capa | Tecnología | Descripción |
| :--- | :--- | :--- |
| **Frontend** | HTML5, CSS3, Bootstrap 5, JavaScript (Fetch API) | Interfaz de usuario responsiva con vistas dinámicas por rol y consumo asíncrono de la API REST. |
| **Backend** | Python 3, Flask, Flask-CORS | API RESTful para autenticación, validación de roles, lógica de negocio y gestión de estados. |
| **Base de Datos** | MySQL (XAMPP / phpMyAdmin) | Persistencia relacional normalizada (`categorias`, `usuarios`, `tickets`, `ticket_historial`). |

---

## Estructura del Repositorio

```text
mesa-ayuda-ramon-copaja/
├── backend/
│   ├── app.py                  # Servidor Flask y endpoints de la API REST
│   └── requirements.txt        # Dependencias de Python
├── database/
│   └── schema_v2.sql           # Script DDL/DML de creación de tablas y datos base
├── frontend/
│   ├── assets/
│   │   └── IESTP.jpg           # Recurso visual institucional
│   └── index.html              # Aplicación web cliente (SPA)
├── .gitignore                  # Exclusión de archivos temporales y variables de entorno (.env)
└── README.md                   # Documentación principal del proyecto