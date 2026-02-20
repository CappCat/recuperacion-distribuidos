# uber_mq - Ejemplo académico de mensajería para asignación de viajes

Proyecto de ejemplo diseñado para demostrar, desde un enfoque práctico, el uso de RabbitMQ como orquestador de mensajes en un sistema de asignación de conductores a solicitudes de viaje.

Componentes

-   `dispatcher.py`: proceso central que mantiene la lista de conductores disponibles; consume `drivers.online` y `rides.request`, calcula la distancia euclidiana y publica las asignaciones en `rides.assigned`.
-   `driver_service.py`: publica la presencia y ubicación de un conductor en `drivers.online`.
-   `rider_client.py`: solicita un viaje publicando en `rides.request` y escucha `rides.assigned` para recibir la asignación correspondiente.
-   `requirements.txt`: dependencia mínima (`pika`).

Conceptos y características demostradas

-   Uso de RabbitMQ como broker de mensajes distribuido.
-   Mensajes persistentes (`delivery_mode=2`).
-   Confirmaciones manuales (ACK) y control de `prefetch` para reparto justo.
-   Consumo concurrente y posibilidad de ejecutar múltiples workers; incluye ejemplo simple de elección de líder.
-   Asignación basada en cálculo de distancia euclidiana.

Requisitos

-   Python 3.8 o superior.
-   Docker (opcional, recomendado para ejecutar RabbitMQ de forma aislada).

0.  Crear y activar un entorno virtual (recomendado)

Se recomienda aislar las dependencias en un entorno virtual. Se puede hacer esto con los siguientes comandos

-   Windows (PowerShell):

```powershell
python -m venv venv.venvScriptsActivate.ps1
```

1.  Levantar RabbitMQ (con Docker) (opcional)

Si dispone de Docker, puede ejecutar:

```bash
docker run -d --name rabbit   -p 5672:5672 -p 15672:15672   rabbitmq:3-management
```

El panel de administración estará en: [http://localhost:15672](http://localhost:15672) (usuario: guest / contraseña: guest)

Si no desea utilizar Docker, instale y arranque RabbitMQ en la máquina que prefiera, y apunte los scripts al host correspondiente.

2.  Instalar dependencias

```bash
pip install -r requirements.txt
```

3.  Ajustar la dirección del broker

Por defecto, los scripts usan la dirección `34.174.85.207` la cual ya viene configurada con una máquina virtual con RabbitMQ. Si lo desea, para pruebas locales cambie esa dirección a `localhost` en los archivos o sustituya la creación de la conexión por la dirección del broker que utilice.

4.  Ejecución del flujo de ejemplo

-   En una terminal, arranque el dispatcher:

```bash
python dispatcher.py
```

-   En otras terminales publique conductores:

```bash
python driver_service.py --id D1 --x 2 --y 3python driver_service.py --id D2 --x 10 --y 1python driver_service.py --id D3 --x 5 --y 5
```

-   En una terminal nueva, solicite un viaje como rider:

```bash
python rider_client.py --id R1 --x 3 --y 4
```

En la salida del `dispatcher` observará que se asigna el conductor más cercano al rider; el `rider_client` imprimirá el conductor asignado.

![](blob:vscode-webview://0pjint4qspqu961vmfscjeri4eromi302mnt188e3u1i18cbd5h0/65c80447-2ff6-4f6d-9082-ad360ac0d2b6) 

Aspectos que puede verificar

-   Concurrencia mediante el broker (múltiples `driver_service` y `rider_client`).
-   Persistencia de mensajes: los mensajes durables y persistentes sobreviven a reinicios del consumer si el broker los conserva.
-   Confirmaciones manuales y `basic_qos(prefetch_count=1)` para reparto equilibrado de trabajo.
-   Escalabilidad: ejecutar varios procesos `dispatcher.py` permite observar la elección de líder y el comportamiento de entrega exclusiva (`leader.lock`).

![](blob:vscode-webview://0pjint4qspqu961vmfscjeri4eromi302mnt188e3u1i18cbd5h0/d4b1f327-d984-4f3b-b2a4-2d21dfb134f3) 

Archivos principales

-   [dispatcher.py](dispatcher.py)
-   [driver_service.py](driver_service.py)
-   [rider_client.py](rider_client.py)
-   [requirements.txt](requirements.txt)