
import json
import ssl
import base64
import getpass
import urllib.request
import urllib.error
from pathlib import Path

from error_handling import (
    load_and_validate_payload,
    handle_restconf_status,
    handle_webex_status,
    handle_connection_error
)


# ==========================================
# KONFIGURASI
# ==========================================

HOST = "devnetsandboxiosxec8k.cisco.com"
USERNAME = "ramadhan"

RESTCONF_URL = (
    f"https://{HOST}/restconf/data/"
    "ietf-interfaces:interfaces/interface=Loopback99"
)

WEBEX_URL = "https://webexapis.com/v1/messages"

PAYLOAD_FILE = (
    Path(__file__).resolve().parent / "loopback_payload.json"
)


# ==========================================
# FUNGSI WEBEX NOTIFICATION
# ==========================================

def send_webex_message(token, room_id, message):

    print("\n[6] Mengirim notifikasi Webex...")

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    payload = {
        "roomId": room_id,
        "text": message
    }

    request = urllib.request.Request(
        WEBEX_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(
            request, timeout=15
        ) as response:

            body = response.read().decode(
                "utf-8", errors="replace"
            )

            success, result = handle_webex_status(
                response.status, body
            )

            if success:
                print(f"[SUCCESS] {result}")
            else:
                print(f"[ERROR] {result}")

    except urllib.error.HTTPError as error:

        body = error.read().decode(
            "utf-8", errors="replace"
        )

        success, result = handle_webex_status(
            error.code, body
        )

        print(
            f"[SUCCESS] {result}"
            if success else f"[ERROR] {result}"
        )

    except Exception as error:
        handle_connection_error(error, "Webex")


# ==========================================
# PROGRAM UTAMA
# ==========================================

def main():

    print("=" * 45)
    print("     RESTCONF & WEBEX AUTOMATION")
    print("=" * 45)

    # Meminta kredensial
    password = getpass.getpass(
        "Password Cisco Sandbox: "
    )

    token = getpass.getpass(
        "Bot Access Token Webex: "
    )

    room_id = input(
        "Room ID Webex: "
    ).strip()

    if not password or not token or not room_id:
        print("[ERROR] Semua kredensial wajib diisi.")
        return

    # Membuat Basic Authentication
    credentials = f"{USERNAME}:{password}"

    encoded_credentials = base64.b64encode(
        credentials.encode("utf-8")
    ).decode("utf-8")

    headers = {
        "Authorization": f"Basic {encoded_credentials}",
        "Accept": "application/yang-data+json",
        "Content-Type": "application/yang-data+json"
    }

    # Khusus Cisco Sandbox untuk pengujian lab
    context = ssl._create_unverified_context()

    # --------------------------------------
    # 1. VALIDASI PAYLOAD
    # --------------------------------------

    print("\n[1] Memvalidasi payload...")

    try:
        payload = load_and_validate_payload(
            PAYLOAD_FILE
        )

        print("[SUCCESS] Payload valid.")

    except Exception as error:
        print(f"[ERROR] Payload tidak valid: {error}")
        return

    # --------------------------------------
    # 2. CEK LOOPBACK99
    # --------------------------------------

    print("\n[2] Memeriksa Loopback99...")

    get_request = urllib.request.Request(
        RESTCONF_URL,
        headers=headers,
        method="GET"
    )

    interface_exists = False

    try:
        with urllib.request.urlopen(
            get_request,
            context=context,
            timeout=15
        ) as response:

            interface_exists = True
            print(
                f"[SUCCESS] Loopback99 ditemukan "
                f"(HTTP {response.status})."
            )

    except urllib.error.HTTPError as error:

        if error.code == 404:
            print("[INFO] Loopback99 belum ditemukan.")
        else:
            handle_connection_error(error, "RESTCONF")
            return

    except Exception as error:
        handle_connection_error(error, "RESTCONF")
        return

    # --------------------------------------
    # 3. RESTCONF PUT JIKA BELUM ADA
    # --------------------------------------

    if not interface_exists:

        print("\n[3] Menyiapkan konfigurasi Loopback99.")

        confirmation = input(
            "Ketik YA untuk membuat Loopback99: "
        )

        if confirmation != "YA":
            print("[INFO] Konfigurasi dibatalkan.")
            return

        print("\n[4] Mengirim konfigurasi RESTCONF PUT...")

        put_request = urllib.request.Request(
            RESTCONF_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="PUT"
        )

        try:
            with urllib.request.urlopen(
                put_request,
                context=context,
                timeout=15
            ) as response:

                put_status = response.status

                success, result = handle_restconf_status(
                    put_status,
                    response.read().decode(
                        "utf-8", errors="replace"
                    )
                )

                if not success:
                    print(f"[ERROR] {result}")
                    return

                print(f"[SUCCESS] {result}")

        except Exception as error:
            handle_connection_error(error, "RESTCONF")
            return

    else:
        print(
            "\n[3] Interface sudah tersedia. "
            "Tidak melakukan PUT ulang."
        )

    # --------------------------------------
    # 5. VERIFIKASI DENGAN GET
    # --------------------------------------

    print("\n[5] Memverifikasi konfigurasi...")

    try:
        with urllib.request.urlopen(
            get_request,
            context=context,
            timeout=15
        ) as response:

            data = json.loads(
                response.read().decode("utf-8")
            )

            interface_data = data[
                "ietf-interfaces:interface"
            ]

            if isinstance(interface_data, list):
                interface = interface_data[0]
            else:
                interface = interface_data

            print("[SUCCESS] Konfigurasi berhasil dibaca.")

            print("\nHasil konfigurasi:")
            print(json.dumps(interface, indent=4))

    except Exception as error:
        handle_connection_error(error, "RESTCONF")
        return

    # --------------------------------------
    # 6. WEBEX NOTIFICATION
    # --------------------------------------

    ipv4_data = interface.get(
        "ietf-ip:ipv4", {}
    )

    addresses = ipv4_data.get("address", [])

    ip_address = (
        addresses[0].get("ip", "Tidak tersedia")
        if addresses else "Tidak tersedia"
    )

    netmask = (
        addresses[0].get("netmask", "Tidak tersedia")
        if addresses else "Tidak tersedia"
    )

    status = (
        "Enabled"
        if interface.get("enabled")
        else "Disabled"
    )

    message = (
        "RESTCONF AUTOMATION NOTIFICATION\n\n"
        "Loopback99 berhasil diverifikasi pada Cisco Router.\n\n"
        f"Interface: {interface.get('name')}\n"
        f"Description: {interface.get('description')}\n"
        f"IP Address: {ip_address}\n"
        f"Subnet Mask: {netmask}\n"
        f"Status: {status}\n\n"
        "Verification: SUCCESS"
    )

    send_webex_message(
        token,
        room_id,
        message
    )

    print("\n=== AUTOMATION SELESAI ===")


if __name__ == "__main__":
    main()
