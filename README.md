# Cryptomania - Autoridad Certificadora X.509

Implementación de una Autoridad Certificadora (CA) utilizando OpenSSL, certificados X.509 y un servidor HTTPS basado en Nginx y Docker Compose.

## Funcionalidades

### Generar Autoridad Certificadora (Root CA)

**Entrada:** información de la CA (país, organización, nombre común) y ruta de salida.

**Archivos generados:**

* `rootCA.key` (llave privada de la CA)
* `rootCA.pem` (certificado raíz autofirmado)

---

### Generar Certificado de Servidor

**Entrada:** nombre común (CN), Subject Alternative Names (SAN), llave privada de la CA y certificado raíz.

**Archivos generados:**

* `server.key` (llave privada del servidor)
* `server.csr` (Certificate Signing Request)
* `server.pem` (certificado firmado por la CA)

---

### Verificar Certificado

**Entrada:** certificado del servidor y certificado raíz de la CA.

**Salida:**

* `OK` si la cadena de confianza es válida.
* Mensaje de error si la validación falla.

---

### Inspeccionar Certificados

**Entrada:** certificado X.509.

**Salida:**

* Subject
* Issuer
* Fechas de validez
* Algoritmo de firma
* Subject Alternative Names (SAN)
* Huella digital (Fingerprint)

---

### Desplegar Servidor HTTPS

**Entrada:** certificado y llave privada del servidor.

**Salida:**

* Sitio web accesible mediante HTTPS.
* Conexión TLS 1.3 protegida mediante certificado X.509 firmado por la CA local.

---

### Validar Conexión TLS

**Entrada:** servidor HTTPS y certificado raíz de confianza.

**Salida:**

* Información del handshake TLS.
* Certificado presentado por el servidor.
* Estado de validación de la cadena de confianza.

---

### Salir

**En el icono que promptee el entorno grafico (ej. X)**

