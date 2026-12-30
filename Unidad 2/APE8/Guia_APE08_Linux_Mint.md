# APE 008 — Guía de trabajo en Linux Mint
## Sincronización de relojes en cinco máquinas virtuales sin interfaz gráfica

**Basado en:** guía de Actividades Práctico-Experimentales 008, Sistemas Distribuidos, Universidad Nacional de Loja. Se sustituye la LAN física de cinco PCs y un switch por cinco VMs Ubuntu Server 24.04 LTS (sin escritorio), conectadas a un switch virtual KVM/libvirt. El anfitrión Linux Mint conserva su escritorio y hora real. Se proponen comandos para Mint basado en Ubuntu sobre x86_64; validar primero la versión y el hardware.

## Orden de trabajo
1. Revisar el hardware y preparar herramientas del anfitrión.
2. Crear carpeta del desarrollo, entregar tasks.md a Codex, validar los cuatro módulos localmente sin alterar relojes.
3. Crear la LAN virtual y las cinco VMs; verificar acceso SSH, conectividad y aislamiento.
4. Transferir el código y preparar las capturas de red.
5. Cristian: sincronización física cliente-servidor.
6. Berkeley: sincronización física respecto del promedio.
7. Lamport: orden causal de los mensajes.
8. Vectores de tiempo: concurrencia.
9. Medir RTT TCP/UDP con condiciones normales y jitter, preparar resultados y capturas.
10. Restaurar horas, recopilar logs, redactar informe y preparar defensa.

## 1. Diagnóstico del anfitrión Linux Mint
Ejecutar en el Mint real:
```bash
cat /etc/os-release
uname -m
lscpu | grep -Ei 'CPU\(s\)|Virtualization|Virtualización|Model name'
free -h
df -h / /var/lib/libvirt 2>/dev/null || df -h /
grep -Ec '(vmx|svm)' /proc/cpuinfo
ls -l /dev/kvm
ip -4 route
python3 --version
git --version
```
Si no existe /dev/kvm o no hay flags vmx/svm, verificar BIOS/UEFI (Intel VT-x o AMD-V). No seguir al montaje hasta resolverlo. Si la máquina es ARM, adaptar imagen y virtualización. Identificar si 192.168.77.0/24 ya está en uso; cambiar a otra subred libre y configurar los mismos valores en todos los pasos si se solapa.

Dimensionamiento orientativo (no medición de tu PC):
- 16 GB RAM host: 1 GiB por VM y un vCPU por VM; cinco invitados suman 5 GiB configurados.
- 8 GB RAM host: empezar con 768 MiB por VM si Ubuntu inicia con fluidez, cerrar aplicaciones pesadas y monitorear; 5 × 768 MiB ≈ 3.75 GiB. Si hay swapping/errores, aumentar recursos disponibles en vez de sustituir las VMs por procesos.
- Disco virtual 8 GiB por invitado, QCOW2 de crecimiento dinámico. Reservar al menos 20–30 GB libres como punto de partida y vigilar el consumo real; máxima capacidad virtual 40 GiB más imagen base y archivos.
- Wireshark solo en el host. No instalar escritorio en invitados.

## 2. Instalar herramientas en Mint
En el anfitrión, no en una VM:
```bash
sudo apt update
sudo apt install -y qemu-kvm libvirt-daemon-system libvirt-clients virtinst \
  qemu-utils cloud-image-utils cpu-checker curl openssh-client \
  git python3 tcpdump iproute2
sudo apt install wireshark tshark
sudo usermod -aG libvirt,kvm "$USER"
```
Si Wireshark pregunta por captura sin privilegios, es posible responder No: usaremos tcpdump con sudo y abriremos el archivo sin sudo. Cerrar sesión y volver a entrar para aplicar grupos, y verificar:
```bash
id
kvm-ok
virsh -c qemu:///system list --all
virsh -c qemu:///system net-list --all
```
Si no conecta con libvirt, revisar `systemctl status libvirtd` (o `virtqemud.socket` según versión) y compartir el error antes de ajustar servicios. No desactivar firewall ni usar sudo para abrir la interfaz gráfica.

## 3. Desarrollar primero el proyecto
En el host:
```bash
mkdir -p ~/Sistemas-Distribuidos/APE_08
cd ~/Sistemas-Distribuidos/APE_08
git init
```
Copiar tasks.md descargado en esa carpeta (ajustar la ruta de origen según dónde quedó descargado).
Entregar a Codex este mensaje:
> Lee tasks.md completo y ejecútalo por fases en este directorio. Implementa los cuatro algoritmos, el protocolo, CLI, pruebas y scripts de despliegue/análisis. No crees VMs ni alteres el reloj, red, NTP o firewall del anfitrión. No ejecutes ensayos privilegiados. Valida localmente con unittest y mocks, informa resultados reales y deja pendientes las pruebas de integración en las cinco VMs. Mantén la configuración y comandos del documento; actualiza el checklist únicamente donde haya evidencia.

Cuando Codex termine:
```bash
cd ~/Sistemas-Distribuidos/APE_08
ls -la
python3 -m compileall -q ape08 scripts tests
python3 -m unittest discover -s tests -v
for script in scripts/*.sh; do bash -n "$script" || break; done
python3 -m ape08.cristian --help
python3 -m ape08.berkeley --help
python3 -m ape08.lamport --help
python3 -m ape08.vector --help
git status --short
```
**No avanzar si la validación falla.** Los comandos de ejecución posteriores son el contrato requerido a Codex; contrastarlos con el README/ayuda realmente generados. No son comandos ejecutados ni verificados todavía.

## 4. Crear red virtual y VMs
Topología (IP estática):

| Dispositivo | Dirección | Rol |
|---|---|---|
| Host Mint/bridge virbr-ape8 | 192.168.77.1/24 | SSH y captura |
| pc1 | 192.168.77.10/24 | Cristian servidor, Berkeley coordinador, nodo lógico |
| pc2 | 192.168.77.11/24 | Cliente/nodo |
| pc3 | 192.168.77.12/24 | Cliente/nodo; receptor de vectores |
| pc4 | 192.168.77.13/24 | Cliente/nodo |
| pc5 | 192.168.77.14/24 | Cliente/nodo |

No se desconecta el Wi-Fi del host: la red privada de VMs no tiene ruta externa ni se enlaza al Wi-Fi. Se mantienen cinco invitados distintos, cada uno con kernel y reloj de pared propios. En lugar de DHCP, las IP quedan configuradas de forma estática.

### 4.1 Red virtual
Tras comprobar que nombres e IP no existen, en el host:
```bash
cat > /tmp/ape08-lan.xml <<'XML'
<network>
  <name>ape08-lan</name>
  <bridge name="virbr-ape8" stp="on" delay="0"/>
  <ip address="192.168.77.1" netmask="255.255.255.0"/>
</network>
XML
virsh -c qemu:///system net-define /tmp/ape08-lan.xml
virsh -c qemu:///system net-start ape08-lan
virsh -c qemu:///system net-autostart ape08-lan
ip -br addr show virbr-ape8
virsh -c qemu:///system net-dumpxml ape08-lan
```
No hay elemento forward, ni DHCP: es una LAN aislada. Si ya existe, inspeccionar la configuración y no redefinirla a ciegas.

### 4.2 Imagen base y llave SSH
```bash
mkdir -p ~/ape08-vm-assets ~/.ssh
chmod 700 ~/.ssh
cd ~/ape08-vm-assets
curl -fLO https://cloud-images.ubuntu.com/noble/current/noble-server-cloudimg-amd64.img
curl -fLO https://cloud-images.ubuntu.com/noble/current/SHA256SUMS
grep 'noble-server-cloudimg-amd64.img$' SHA256SUMS | sha256sum -c -
qemu-img info noble-server-cloudimg-amd64.img
ssh-keygen -t ed25519 -f ~/.ssh/ape08_ed25519 -C ape08-lab
```
Solo crear la llave si aún no existe. Si se protege con frase de paso, cargarla en el agente SSH con `ssh-add ~/.ssh/ape08_ed25519`. Verificar checksum, y para máxima garantía consultar verificación de firma de imágenes de Canonical. Si la imagen no descarga, no usar fuentes desconocidas. No copiar ni publicar la llave privada.

### 4.3 Crear VMs mediante cloud-init
Guarda el siguiente script en **~/ape08-vm-assets/create-vms.sh** y revisa RAM y subred antes de ejecutarlo. Crea cinco discos independientes; no debe repetirse si los dominios ya existen.
```bash
#!/usr/bin/env bash
set -euo pipefail
cd "$HOME/ape08-vm-assets"
BASE="$PWD/noble-server-cloudimg-amd64.img"
DEST=/var/lib/libvirt/images/ape08
RAM=1024
PUBKEY="$(cat "$HOME/.ssh/ape08_ed25519.pub")"
test -f "$BASE"
virsh -c qemu:///system net-info ape08-lan >/dev/null
# Validar antes de crear nada.
for i in {1..5}; do
  if virsh -c qemu:///system dominfo "pc$i" >/dev/null 2>&1; then
    echo "Ya existe pc$i; detener y revisar." >&2; exit 1
  fi
  if sudo test -e "$DEST/pc$i.qcow2" || sudo test -e "$DEST/pc$i-seed.iso"; then
    echo "Ya existe almacenamiento de pc$i; detener y revisar." >&2; exit 1
  fi
done
sudo install -d -m 0755 "$DEST"
for i in {1..5}; do
  node="pc$i"
  ip="192.168.77.$((9+i))"
  mac="$(printf '52:54:00:08:00:%02x' "$i")"
  mkdir -p "$node"
  cat > "$node/user-data" <<YAML
#cloud-config
hostname: $node
preserve_hostname: false
manage_etc_hosts: true
timezone: UTC
ssh_pwauth: false
disable_root: true
users:
  - name: lab
    groups: [sudo]
    shell: /bin/bash
    lock_passwd: true
    sudo: 'ALL=(ALL) NOPASSWD:ALL'
    ssh_authorized_keys:
      - $PUBKEY
write_files:
  - path: /etc/ape08-lab-node
    owner: root:root
    permissions: '0644'
    content: |
      $node
package_update: false
package_upgrade: false
YAML
  cat > "$node/meta-data" <<YAML
instance-id: ape08-$node
local-hostname: $node
YAML
  cat > "$node/network-config" <<YAML
version: 2
ethernets:
  lan0:
    match:
      macaddress: "$mac"
    set-name: lan0
    dhcp4: false
    dhcp6: false
    addresses:
      - $ip/24
YAML
  cloud-localds --network-config="$node/network-config" \
    "$node/seed.iso" "$node/user-data" "$node/meta-data"
  sudo qemu-img convert -f qcow2 -O qcow2 "$BASE" "$DEST/$node.qcow2"
  sudo qemu-img resize "$DEST/$node.qcow2" 8G
  sudo cp "$node/seed.iso" "$DEST/$node-seed.iso"
  virt-install --connect qemu:///system --name "$node" --memory "$RAM" \
    --vcpus 1 --virt-type kvm --import --os-variant generic \
    --disk "path=$DEST/$node.qcow2,format=qcow2,bus=virtio" \
    --disk "path=$DEST/$node-seed.iso,device=cdrom,readonly=on" \
    --network "network=ape08-lan,model=virtio,mac=$mac" \
    --graphics none --console pty,target_type=serial --noautoconsole
done
```
```bash
chmod +x ~/ape08-vm-assets/create-vms.sh
~/ape08-vm-assets/create-vms.sh
virsh -c qemu:///system list --all
```
Esperar que inicie cloud-init. Si una VM da error, inspeccionar su definición y disco; no borrar nada automáticamente. Si virt-install de Mint no admite una opción, mostrar `virt-install --version` y `virt-install --help` y adaptar. La imagen cloud ya trae un SO instalado; no se instala una ISO de escritorio. El usuario lab tiene sudo sin contraseña **solo en las VMs aisladas de este laboratorio** y autenticación SSH por llave.

### 4.4 SSH y ping
Desde Mint, por primera vez (aceptar huella una sola vez tras verificar que corresponde a la VM controlada, no silenciar cambios de huella):
```bash
for i in {10..14}; do
  ssh -i ~/.ssh/ape08_ed25519 lab@192.168.77.$i \
    'cloud-init status --wait; hostname; ip -br -4 addr; python3 --version; systemd-detect-virt --vm; cat /etc/ape08-lab-node'
done
```
En pc1 y pc2..pc5, verificar ping entre nodos; ejemplo desde el host:
```bash
for src in {10..14}; do
  ssh -i ~/.ssh/ape08_ed25519 lab@192.168.77.$src '
    hostname
    for dst in 10 11 12 13 14; do
      ping -c 2 -W 2 192.168.77.$dst | tail -n 2
    done'
done
```
Si falla SSH, revisar `virsh domiflist pc1`, consola `virsh console pc1` (salir Ctrl+]) y configuración cloud-init. No ejecutar el resto hasta confirmar los cinco nodos. Captura E1: list de cinco VMs + ping e IPs estáticas representativas.

## 5. Transferencia y capturas
Desde el host, en la raíz del proyecto:
```bash
cd ~/Sistemas-Distribuidos/APE_08
export APE08_SSH_KEY="$HOME/.ssh/ape08_ed25519"
mkdir -p captures logs results
bash scripts/deploy.sh
```
En cada invitado: `cd ~/ape08` y comprobar `python3 -m ape08.cristian --help`. Puertos TCP/UDP 5001 Cristian, TCP 5002 Berkeley, TCP 5003 Lamport, TCP 5004 vector.
Abrir cinco terminales SSH (una por nodo):
```bash
ssh -i ~/.ssh/ape08_ed25519 lab@192.168.77.10
# Repetir con .11, .12, .13, .14 en terminales separadas
cd ~/ape08
```
Comprobar captura en host:
```bash
sudo tcpdump -i virbr-ape8 -n icmp
# desde pc2: ping -c 3 192.168.77.10; detener tcpdump con Ctrl+C
```
El bridge puede depender de la versión/configuración de libvirt; si no aparecen los paquetes entre invitados, ejecutar `virsh domiflist pc1` y usar su interfaz vnetX para Cristian/Berkeley; pc3 para prueba de vectores; para Lamport capturar en las interfaces relevantes y conservar pcaps individuales. No combinar contadores duplicados de taps. Capturar desde Mint y no desde las VMs cuyos relojes serán cambiados.
En general, iniciar desde el host **antes** de cada prueba en terminal adicional:
```bash
sudo tcpdump -i virbr-ape8 -n -s 0 -U -w captures/cristian.pcap 'tcp port 5001 or udp port 5001'
# detener con Ctrl+C tras finalizar la prueba
sudo chown "$USER:$(id -gn)" captures/cristian.pcap
wireshark captures/cristian.pcap
```
Abrir pcap en Wireshark del Mint, no dentro de invitados. Filtros de visualización: `tcp.port == 5001 || udp.port == 5001`, `tcp.port == 5002`, `tcp.port == 5003`, `tcp.port == 5004`. Ver payload JSON (Follow TCP/UDP Stream o bytes de paquete). TCP puede dividir/combinar mensajes: correlacionar payload reensamblado y message_id; no confundir ACK con respuesta de aplicación.

## 6. Preparar relojes exclusivamente en invitados
Ejecutar en la terminal SSH de cada VM (comprobar hostname y marcador):
```bash
hostname
cat /etc/ape08-lab-node
systemd-detect-virt --vm
sudo timedatectl set-ntp false
for svc in chrony chronyd ntp ntpd; do
  if systemctl is-active --quiet "$svc"; then sudo systemctl stop "$svc"; fi
done
timedatectl
date -u +'%FT%T.%N %Z'
```
Si la hora se reajusta sola, revisar `timedatectl` y servicios; no cambiar el reloj de Mint. Verificar que la VM no sincronice automáticamente con agente invitado.
Para reajustar cualquier invitado a la hora del host antes de una corrida, ejecutar **desde Mint**:
```bash
for n in {10..14}; do
  ssh -i ~/.ssh/ape08_ed25519 lab@192.168.77.$n \
    "sudo date -u -s @$(date +%s); date -u"
done
```
Es una referencia aproximada (latencia SSH y resolución de segundos); en Cristian la referencia de la práctica será el reloj de pc1, y la comprobación residual viene del protocolo. Nunca usar sudo date sin SSH en el anfitrión.

## 7. Cristian (Fase 2)
1. pc1 debe conservar hora próxima a UTC; los 4 clientes deben estar atrasados intencionalmente.
2. En pc2, pc3, pc4 y pc5, dentro de SSH:
```bash
sudo date -u -s "$(date -u -d '5 minutes ago' '+%Y-%m-%d %H:%M:%S')"
date -u
```
3. Iniciar captura del host como se indicó: cristian.pcap.
4. pc1 en ~/ape08:
```bash
python3 -m ape08.cristian server --node pc1 --transport both --run-id c01
```
5. En **una terminal nueva del host**, lanzar 4 clientes aproximadamente simultáneos:
```bash
for i in {2..5}; do
  ssh -i ~/.ssh/ape08_ed25519 lab@192.168.77.$((9+i)) \
    "cd ~/ape08 && python3 -m ape08.cristian client --node pc$i --server pc1 --transport udp --samples 1 --apply --verify --run-id c01" &
done
wait
```
6. Detener servidor con Ctrl+C cuando todos concluyan, detener captura, recuperar logs.
7. Evidencias: salida de cliente con t1/t2/t3, RTT, delay, offset, antes/después y error residual; solicitud/respuesta del mismo ID en Wireshark y payload. Calcular en informe RTT_captura = tiempo de trama respuesta - tiempo trama solicitud; RTT_app = tiempo monótono recepción - envío; delay=RTT_app/2; nuevo_tiempo=t2+delay; offset=nuevo_tiempo-t3. No afirmar que RTT de trama y aplicación deban ser idénticos (colas, buffers y tiempos de procesamiento).
8. El ACK TCP no es la respuesta de tiempo, ni el RTT TCP equivale automáticamente al RTT del protocolo de aplicación.

## 8. Berkeley (Fase 3)
1. Reajustar aproximadamente los cinco invitados desde Mint (paso 6). En cada VM aplicar un desajuste diferente; ejemplos (solo invitados):
| pc1 | pc2 | pc3 | pc4 | pc5 |
|---|---|---|---|---|
| +60 s | +300 s | -300 s | +120 s | -60 s |
```bash
# Ejemplo en pc1: +60. Cambiar DELTA según tabla para cada VM.
DELTA=60
sudo date -u -s "@$(( $(date +%s) + DELTA ))"
date -u
```
2. Iniciar captura del host:
```bash
sudo tcpdump -i virbr-ape8 -n -s 0 -U -w captures/berkeley.pcap 'tcp port 5002'
```
3. Iniciar workers pc2..pc5 en sus terminales SSH, cambiando nombre:
```bash
python3 -m ape08.berkeley worker --node pc2 --apply --run-id b01
```
4. Ejecutar coordinador pc1:
```bash
python3 -m ape08.berkeley coordinator --node pc1 --apply --verify --run-id b01
```
5. Detener workers y captura al terminar. Guardar logs. Evidencia: promedio de cinco relojes, compensación de RTT, offsets, confirmaciones, dispersión antes/después. Wireshark: poll, time_response, adjustment, adjustment_ack. Comparar RTT de workers. Para un ensayo con mayor latencia de pc5, repetir con nuevo run-id y captura y usar netem según paso 11 (en pc5, antes del ensayo), luego limpiar. No usar Cristian para sincronizar Berkeley: el promedio es la referencia interna.

## 9. Lamport (Fase 4)
No depende de la hora física. Reajustar las horas aproximadas solo para facilitar lectura de logs. Iniciar captura host:
```bash
sudo tcpdump -i virbr-ape8 -n -s 0 -U -w captures/lamport.pcap 'tcp port 5003'
```
En otra terminal del host:
```bash
bash scripts/run_lamport.sh l01
```
Alternativa manual en las 5 terminales remotas, iniciar casi simultáneamente, cambiando --node:
```bash
python3 -m ape08.lamport node --node pc1 --scenario all --run-id l01 --duration 30 --start-delay 8
```
Preferir el script coordinado. Detener captura cuando finalicen los nodos. Verificar 15 envíos y 15 recepciones (3 a destinos distintos por cada nodo), correlacionar message_id, verificar L_recepción=max(L_previo,L_recibido)+1. Seleccionar un caso donde L_recibido>L_local para evidenciar salto del reloj. La hora de captura no impone causalidad. Capturar logs y payload JSON con el contador.

## 10. Vectores de tiempo (Fase 5)
Iniciar captura host:
```bash
sudo tcpdump -i virbr-ape8 -n -s 0 -U -w captures/vector.pcap 'tcp port 5004'
```
En el host:
```bash
bash scripts/run_vector.sh v01
```
Alternativa manual (5 terminales SSH):
```bash
python3 -m ape08.vector node --node pc1 --scenario concurrency --run-id v01 --duration 30 --start-delay 8
```
Guardar captura y logs. Verificar pc1 y pc2 envían independientemente a pc3; primeros envíos podrían ser [1,0,0,0,0] y [0,1,0,0,0] si no hay otros eventos. Son incomparables (A||B) aunque paquetes lleguen en tiempos distintos; verificar vectores reales. Capturar payload de los dos envíos y recepción/merge de pc3. Si se implementó envío causal posterior de pc3 a pc4, usarlo como contraste.

## 11. RTT TCP/UDP y jitter
No basta el IO Graph de paquetes/segundo. Obtener RTT de aplicación con sondas de Cristian y timestamps de Wireshark; la medición de ACK TCP es adicional.
- Servidor pc1 con --transport both.
- En pc2, ejecutar 20 muestras por protocolo y escenario, sin --apply; cuatro corridas: tcp-normal, udp-normal, tcp-jitter, udp-jitter.
- En host, capturar cada corrida con nombre distinto. Ejemplo captura:
```bash
sudo tcpdump -i virbr-ape8 -n -s 0 -U -w captures/cristian_tcp_normal.pcap 'tcp port 5001'
```
- Desde pc2, con servidor pc1 activo:
```bash
python3 -m ape08.cristian client --node pc2 --server pc1 --transport tcp --samples 20 --interval 0.25 --run-id cbench-tcp-normal
```
Repetir para UDP (mismo número, intervalo, nueva ID y pcap) y para jitter.
Para simular latencia, **en pc1 (VM)** antes de repetir TCP y UDP:
```bash
ip -br link
sudo tc qdisc replace dev lan0 root netem delay 40ms 15ms
tc qdisc show dev lan0
```
Registrar condición en resultados; los 40 ± 15 ms son una configuración de retraso artificial de salida, no RTT observado. La latencia puede ser asimétrica. Cuando termine, **en pc1**:
```bash
sudo tc qdisc del dev lan0 root
tc qdisc show dev lan0
```
También se puede aplicar netem solo en pc5 para repetir Berkeley; retirar de pc5 al terminar. No aplicar netem en Mint. TCP con netem de egress también puede afectar ACK/handshake; RTT de Cristian se mide con la conexión ya establecida.
### Extraer datos en Wireshark
1. Abrir pcap, filtrar por puerto/protocolo y seleccionar solicitud/respuesta de mismo message_id (usar Follow Stream).
2. Mostrar unidad de tiempo con precisión suficiente (View > Time Display Format, o añadir columna frame.time_epoch). Usar timestamps del mismo reloj del host y no los epoch desajustados de invitados.
3. Para solicitud/respuesta TCP que ocupen varias tramas, documentar criterio: por ejemplo, tiempo de última trama que completa cada mensaje. UDP: un datagrama por mensaje.
4. Registrar CSV por run_id/message_id, transporte, condición, request_epoch_s, response_epoch_s, rtt_app_ms desde el log. Consultar el formato exacto generado por Codex.
5. Ejecutar scripts/analyze_rtt.py según su --help; obtener n/min/mediana/media/max, RTT captura vs app y diferencia.
6. Wireshark Statistics > I/O Graphs: para TCP, filtro `tcp.analysis.ack_rtt && tcp.port == 5001`, campo `tcp.analysis.ack_rtt`, función AVG o MAX, intervalo de 0.25/1 s. Es RTT de ACK TCP (segundos), no el RTT de aplicación. Usar I/O Graph de paquetes para volumen/jitter visual, sin etiquetarlo como RTT. Para UDP y comparación justa TCP/UDP, graficar RTT calculado de pares request-response a partir del CSV; mostrar ejes, unidades y condición. No inventar picos.
7. Comparar también número de mensajes de aplicación vs tramas reales (handshake, ACK, retransmisión) para los distintos algoritmos, sin duplicar capturas.

## 12. Recolección y evidencias mínimas suficientes
Desde el host, por cada corrida:
```bash
bash scripts/collect_logs.sh cristian c01
bash scripts/collect_logs.sh berkeley b01
bash scripts/collect_logs.sh lamport l01
bash scripts/collect_logs.sh vector v01
ls -lh captures/
find logs -type f
```
Repetir para benchmarks según IDs reales. Conservar .pcap sin editar y JSONL completos; seleccionar capturas de pantalla representativas para el PDF. Para archivos .pcap del host: `sudo chown "$USER:$(id -gn)" captures/*.pcap` si es necesario. Anotar nombres de corrida, comandos, condiciones, ID de mensaje, números de trama y unidades.

| Evidencia | Qué mostrar | Cómo obtener/qué justifica |
|---|---|---|
| E1 | 5 VMs running, IPs y pings | virsh list --all, ip -br -4 addr, ping entre VMs; prueba entorno LAN sin escritorio. |
| E2 | Pruebas de código | unittest discover, número real de tests; validación local, no sustituye integración. |
| E3 | Cristian antes/después, RTT, offset, residual | Logs de un cliente representativo y resumen de 4; verifica ajuste del reloj físico. |
| E4 | Cristian: solicitud/respuesta y payload | cristian.pcap, ID y timestamps exactos de 2 tramas; cálculo independiente de RTT. |
| E5 | Berkeley: promedio, offsets y dispersión | Logs pc1 más confirmaciones de 5; evidencia cálculo y ajuste del promedio. |
| E6 | Berkeley: flujo de mensajes | berkeley.pcap, poll/respuesta/ajuste/ACK; identificar latencias distintas. |
| E7 | Lamport: envío/recepción y reloj | lamport.pcap + logs correlacionados; recepción max+1 y resumen 15/15. |
| E8 | Vectores: dos payloads concurrentes | vector.pcap, vectores de pc1/pc2 a pc3 + merge; demostrar incomparabilidad. |
| E9 | Análisis RTT normal/jitter y TCP/UDP | Gráfica Wireshark (ACK RTT TCP) y gráfica de aplicación desde CSV, tabla de métricas y condiciones. |

Agrupar capturas relacionadas, por ejemplo E7 captura de log y payload en una figura compuesta legible. No hace falta poner 25 capturas de ping ni una por cada cliente si los logs completos acompañan la entrega. Guardar las cuatro capturas .pcap obligatorias y las de benchmark. Opcional: E10 Berkeley bajo latencia de pc5, útil para la pregunta sobre compensación.

## 13. Informe y defensa
Estructura: datos generales, objetivos, materiales (host Mint, 5 VMs, switch virtual, Python, tcpdump/Wireshark), metodología, topología, resultados por algoritmo, análisis comparativo (tabla), 10 preguntas de control completas, bibliografía, conclusiones, declaración de IA si corresponde (distinguir código asistido de ejecución y validación propias), enlace Git y video.
Tabla comparativa a llenar con datos reales: algoritmo | objetivo | tipo físico/lógico | mensajes de aplicación | diferencia física/causalidad según corresponda | impacto de latencia observado | limitaciones.
Preguntas de control: timestamp NIC vs aplicación; necesidad de sincronización; RTT y simetría Cristian; compensación Berkeley; concurrencia vectorial; pérdida de información Lamport; jitter; RTT en algoritmos lógicos; tráfico Cristian vs Berkeley; correlación logs/pcaps en producción.
Rúbrica: funcionamiento 3, documento 3, defensa 4. La metodología modificada debe explicarse (5 VMs en vez de PCs; red aislada, IPs estáticas diferentes por posible solapamiento). No se presume puntaje logrado hasta comprobar la ejecución y completar el documento.
En la defensa: mostrar arquitectura, una ejecución de cada algoritmo y explicar un cálculo físico y un caso de concurrencia con sus payloads. Demostrar por qué L(A)<L(B) no prueba causalidad.

## 14. Cierre seguro
En VMs donde se aplicó netem, quitar qdisc. Restablecer la hora aproximada desde el host (paso 6), y reactivar servicio de sincronización original si era necesario. En LAN aislada sin Internet el NTP externo no puede alcanzar sus servidores; esto no es un fallo del algoritmo. Si necesitas tiempo real de nuevo, restaurar hora desde host y, cuando exista acceso autorizado, NTP.
Desde el host, apagar ordenadamente sin destruir discos:
```bash
for i in {1..5}; do virsh -c qemu:///system shutdown "pc$i"; done
virsh -c qemu:///system list --all
```
No eliminar VMs, imágenes, claves ni pcaps hasta confirmar entrega. Las VMs pueden iniciarse más adelante con virsh start pcX. No publicar claves privadas ni discos de máquina.

## Fuentes técnicas de apoyo
- Canonical, Libvirt: https://ubuntu.com/server/docs/virtualization-libvirt/
- Libvirt, Network XML format: https://libvirt.org/formatnetwork.html
- Ubuntu Cloud Images: https://cloud-images.ubuntu.com/noble/current/
- Wireshark, I/O Graphs: https://www.wireshark.org/docs/wsug_html_chunked/ChStatIOGraphs.html
- Ubuntu Manpages, tc-netem: https://manpages.ubuntu.com/manpages/noble/man8/tc-netem.8.html

**Estado:** plan y contrato de implementación, no una ejecución. Debe verificarse en el equipo Linux Mint real. Si cambia la versión de paquetes, nombre de la interfaz o subred, adaptar consistentemente la guía y config/nodes.json.
