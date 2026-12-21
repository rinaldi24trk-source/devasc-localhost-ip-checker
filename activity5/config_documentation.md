# Configuration Documentation — Project Activity 5

## 1. Target Perubahan `running-config`
- **Aksi:** Membuat atau memperbarui interface `Loopback99` pada perangkat jaringan.
- **Alasan Pemilihan:** Aman, terisolasi dari interface manajemen/produksi, tidak mengganggu konektivitas lab, dan mudah dibandingkan pada output `running-config` sebelum vs sesudah eksekusi.

## 2. Model YANG & Protokol
- **Protokol:** RESTCONF (HTTP `PUT` / `GET`)
- **Headers:** `Accept: application/yang-data+json`, `Content-Type: application/yang-data+json`
- **Model YANG:**
  - `ietf-interfaces` — struktur dasar interface (`name`, `description`, `type`, `enabled`)
  - `ietf-ip` — konfigurasi alamat IPv4 (`ip`, `netmask`)
  - `iana-if-type` — tipe interface (`iana-if-type:softwareLoopback`)
- **Endpoint RESTCONF:** `/restconf/data/ietf-interfaces:interfaces/interface=Loopback99`
- **File Payload:** `activity5/loopback_payload.json`

## 3. Penanganan Error (`activity5/error_handling.py`)
- `validate_ipv4_and_mask(ip, netmask)` — validasi alamat IPv4 dan subnet mask dotted-decimal.
- `validate_loopback_payload(payload)` — validasi struktur payload sesuai schema `ietf-interfaces` dan format nama `Loopback<angka>`.
- `load_and_validate_payload(filepath)` — membaca file JSON payload dan langsung memvalidasinya.
- `handle_restconf_status(status_code, response_text)` — menerjemahkan status HTTP RESTCONF (`200/201/204`, `400`, `401`, `403`, `404`, `409`, `415`, `422`, dan lainnya).
- `handle_webex_status(status_code, response_text)` — menerjemahkan status HTTP Webex Teams (`200/201/204`, `400`, `401`, `403`, `404`, `429`, dan lainnya).
- `handle_connection_error(exc, service)` — menangani `HTTPError`, timeout, kendala SSL/TLS, dan error koneksi umum.

## 4. Rencana Integrasi ke Skrip Utama
1. Panggil `load_and_validate_payload("activity5/loopback_payload.json")` sebelum mengirim request RESTCONF.
2. Kirim request `PUT` ke endpoint dengan payload tersebut, lalu proses hasil/error dengan `handle_restconf_status` atau `handle_connection_error(..., "RESTCONF")`.
3. Jika berhasil, kirim notifikasi ke room Webex Teams dan periksa hasilnya dengan `handle_webex_status` atau `handle_connection_error(..., "WEBEX")`.
