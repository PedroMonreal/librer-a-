# Librería — Registro Avanzado y Correos (`django-allauth`)

Aplicación web de la Librería desarrollada con **Django** y **PostgreSQL**, orquestada con **Docker Compose**, con autenticación por correo electrónico y proveedores sociales mediante `django-allauth`, lectura de variables de entorno con `environs` y envío real de correos transaccionales mediante **OCI Email Delivery**.

## Requisitos previos

* Docker y Docker Compose instalados.
* Credenciales OAuth configuradas para los proveedores sociales activos (GitHub, Google, Discord o GitLab).
* Cuenta de Oracle Cloud Infrastructure (OCI) con dominio y remitente aprobado en **Email Delivery** para envío SMTP real.

## Configuración del entorno

1. Crea tu archivo `.env` a partir de `.env.ejemplo`:

   ```bash
   cp .env.ejemplo .env