# Frontend del Sistema de Votación en Tiempo Real

Aplicación React + Vite que consume la API del `api-gateway` y las actualizaciones en vivo por STOMP/WebSocket.

## Requisitos

- Node.js 20 o superior con `npm`.
- Gateway disponible en `http://localhost:8080` para el flujo completo del sistema.

## Instalación y ejecución

### Linux Mint

```bash
cd "Unidad 2/APE11/proyecto/frontend"
npm ci
npm run dev
```

Abre <http://localhost:5173>. El proxy de desarrollo envía `/api` y `/ws` al gateway en `http://localhost:8080`.

### Windows PowerShell

```powershell
cd "Unidad 2\APE11\proyecto\frontend"
npm ci
npm run dev
```

Abre <http://localhost:5173>. Para detener el servidor de desarrollo pulsa `Ctrl+C`.

## Verificación

```bash
npm test
npm run build
```

El build de producción se genera en `dist/` y la configuración de `nginx.conf` sirve esa carpeta y reenvía `/api` y `/ws` al gateway.

## Estructura

```text
frontend/
├── index.html
├── nginx.conf
├── package.json
└── src/
    ├── App.jsx
    ├── main.jsx
    └── features/
        ├── autenticacion/
        ├── votacion/
        ├── resultados/
        └── usuarios/
```
