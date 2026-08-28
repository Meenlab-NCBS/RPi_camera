#!/bin/bash

set -euo pipefail

GADGET="/sys/kernel/config/usb_gadget/pi"

USB_SERIAL="RPI-USB-ETHERNET-01"
HOST_MAC="02:1a:11:00:00:01"
DEVICE_MAC="02:1a:11:00:00:02"

modprobe libcomposite

# ConfigFS is normally mounted automatically, but ensure it is available.
if ! mountpoint -q /sys/kernel/config; then
    mount -t configfs none /sys/kernel/config
fi

# Wait for the USB device controller.
UDC_NAME=""

for _ in $(seq 1 50); do
    UDC_NAME="$(ls /sys/class/udc 2>/dev/null | head -n 1)"

    if [ -n "$UDC_NAME" ]; then
        break
    fi

    sleep 0.1
done

if [ -z "$UDC_NAME" ]; then
    echo "No USB device controller found." >&2
    exit 1
fi

# A gadget should not normally exist during boot. If the service is restarted
# in the same boot, remove the previous instance cleanly.
if [ -d "$GADGET" ]; then
    echo "" > "$GADGET/UDC" 2>/dev/null || true

    rm -f "$GADGET/configs/c.1/rndis.usb0" 2>/dev/null || true

    rmdir "$GADGET/configs/c.1/strings/0x409" 2>/dev/null || true
    rmdir "$GADGET/configs/c.1" 2>/dev/null || true
    rmdir "$GADGET/functions/rndis.usb0" 2>/dev/null || true
    rmdir "$GADGET/strings/0x409" 2>/dev/null || true
    rmdir "$GADGET" 2>/dev/null || true
fi

mkdir -p "$GADGET"
cd "$GADGET"

# Keep these values identical across all cloned Pis so that Windows sees
# them as the same previously configured USB Ethernet device.
echo 0x1d6b > idVendor
echo 0x0104 > idProduct
echo 0x0100 > bcdDevice
echo 0x0200 > bcdUSB

mkdir -p strings/0x409
echo "$USB_SERIAL" > strings/0x409/serialnumber
echo "Raspberry Pi" > strings/0x409/manufacturer
echo "Raspberry Pi USB Ethernet" > strings/0x409/product

mkdir -p configs/c.1/strings/0x409
echo "RNDIS Ethernet" > configs/c.1/strings/0x409/configuration
echo 250 > configs/c.1/MaxPower

mkdir -p functions/rndis.usb0
echo "$HOST_MAC" > functions/rndis.usb0/host_addr
echo "$DEVICE_MAC" > functions/rndis.usb0/dev_addr

ln -s functions/rndis.usb0 configs/c.1/rndis.usb0

# Activate the USB gadget.
echo "$UDC_NAME" > UDC

# Wait for Linux to create usb0.
for _ in $(seq 1 50); do
    if ip link show usb0 >/dev/null 2>&1; then
        break
    fi

    sleep 0.1
done

if ! ip link show usb0 >/dev/null 2>&1; then
    echo "usb0 was not created." >&2
    exit 1
fi

# Configure the Raspberry Pi side.
ip link set usb0 down
ip address flush dev usb0
ip address add 192.168.7.2/24 dev usb0
ip link set usb0 up
