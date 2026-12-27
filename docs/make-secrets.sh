#!/bin/sh
# Создаёт secrets.yaml с новыми случайными секретами и собственным CA для примеров из docs.
# Файл нельзя хранить в git. Для рабочей системы замените CA и сертификаты своими.
set -eu
umask 077
out=${1:-secrets.yaml}
[ ! -e "$out" ] || { echo "$out уже существует" >&2; exit 1; }
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

random() { openssl rand -base64 96 | tr -dc 'A-Za-z0-9' | cut -c "1-$1"; }
line() { printf "%s: '%s'\n" "$1" "$2"; }
block() { printf '%s: |\n' "$1"; sed 's/^/  /' "$2"; }
# certificate <файл> <имя> <назначение> <subjectAltName>
# keyUsage обязателен: без него OpenVPN с remote-cert-tls отвергает сертификат
certificate() {
    file=$tmp/$1
    openssl req -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes \
        -subj "/CN=$2" -keyout "$file.key" -out "$file.csr" 2>/dev/null
    printf '%s\n' 'basicConstraints=critical,CA:FALSE' 'keyUsage=critical,digitalSignature' \
        "extendedKeyUsage=$3" "subjectAltName=$4" \
        'subjectKeyIdentifier=hash' 'authorityKeyIdentifier=keyid' >"$file.ext"
    openssl x509 -req -in "$file.csr" -CA "$tmp/ca.crt" -CAkey "$tmp/ca.key" -days 397 \
        -extfile "$file.ext" -out "$file.crt" 2>/dev/null
}

root_password=$(random 24)

openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 3650 \
    -subj '/CN=Example CA' -keyout "$tmp/ca.key" -out "$tmp/ca.crt" \
    -addext 'keyUsage=critical,keyCertSign,cRLSign' 2>/dev/null
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -days 3650 \
    -subj '/CN=Example Proxy CA' -keyout "$tmp/proxy_ca.key" -out "$tmp/proxy_ca.crt" \
    -addext 'keyUsage=critical,keyCertSign,cRLSign' 2>/dev/null
certificate server vpn.example.com serverAuth \
    DNS:vpn.example.com,DNS:fw1.example.com,DNS:fw2.example.com
certificate client site-a.example.com clientAuth DNS:site-a.example.com

ssh-keygen -q -t ed25519 -N '' -C fwadmin@example.com -f "$tmp/fwadmin"
ssh-keygen -q -t ed25519 -N '' -C backup@example.com -f "$tmp/git"
{
    echo '-----BEGIN OpenVPN Static key V1-----'
    openssl rand -hex 256 | tr -d '\n' | fold -w 32
    echo
    echo '-----END OpenVPN Static key V1-----'
} >"$tmp/static.key"
openssl genrsa -traditional -out "$tmp/tinc.key" 2048 2>/dev/null
openssl rsa -in "$tmp/tinc.key" -RSAPublicKey_out -out "$tmp/tinc.pub" 2>/dev/null

{
    line root_password "$root_password"
    line root_password_hash "$(openssl passwd -6 "$root_password")"
    line fwadmin_ssh_key "$(cat "$tmp/fwadmin.pub")"
    for name in carp_password ldap_password pppoe_password ipsec_psk wifi_passphrase \
        proxy_password routing_password vpn_password smtp_password tor_password ups_password \
        maltrail_password monitoring_password backup_password; do
        line "$name" "$(random 16)"
    done
    line radius_secret "$(random 32)"
    line cloud_token "$(random 40)"
    line zabbix_psk "$(openssl rand -hex 32)"
    for name in rndc_secret wireguard_private_key wireguard_shared_key; do
        line "$name" "$(openssl rand -base64 32)"
    done
    block git_ssh_key "$tmp/git"
    block ca_crt "$tmp/ca.crt"
    for name in server client; do
        block "${name}_crt" "$tmp/$name.crt"
        block "${name}_key" "$tmp/$name.key"
    done
    for name in crt key; do
        block "proxy_ca_$name" "$tmp/proxy_ca.$name"
    done
    block tinc_private_key "$tmp/tinc.key"
    block tinc_public_key "$tmp/tinc.pub"
    block openvpn_static_key "$tmp/static.key"
} >"$out"
cp "$tmp/fwadmin" "$(dirname "$out")/fwadmin_ed25519"
echo "Созданы $out и закрытый ключ fwadmin_ed25519"
