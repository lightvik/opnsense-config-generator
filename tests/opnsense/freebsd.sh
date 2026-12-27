#!/bin/sh
# Пути и пользователи FreeBSD, на которые рассчитаны сценарии и настройки плагинов.
set -eu
getent group maildrop >/dev/null || groupadd --system maildrop
for user in www squid freeradius rspamd dhcpd _tor stunnel; do
    getent passwd $user >/dev/null || useradd --system --no-create-home $user
done

cat >/usr/local/bin/php <<'PHP'
#!/bin/sh
exec /usr/bin/php -d display_errors=stderr -d error_reporting=E_ERROR \
    -d auto_prepend_file=/stand/stubs.php \
    -d include_path=/usr/local/opnsense/mvc:/usr/local/etc/inc:/usr/local/opnsense/contrib "$@"
PHP
chmod +x /usr/local/bin/php
for tool in python3 openssl newaliases; do
    ln -s "/usr/bin/$tool" "/usr/local/bin/$tool"
done
printf '#!/bin/sh\nexec python3 /stand/ifconfig.py "$@"\n' >/sbin/ifconfig
chmod +x /sbin/ifconfig

printf '#!/bin/sh\necho "$OPNSENSE_VERSION"\n' >/usr/local/bin/opnsense-version
chmod +x /usr/local/bin/opnsense-version

# ddclient_opn.py загружает все службы, из них boto3 нужен только AWS
touch /usr/lib/python3/dist-packages/boto3.py

# то, что на FreeBSD кладёт рядом пакет самой программы
cp -r /etc/freeradius/3.0 /usr/local/etc/raddb
(
    cd /usr/local/etc/raddb/certs
    openssl req -x509 -newkey rsa:2048 -nodes -subj /CN=example -keyout server.key -out ca.pem
    cat server.key ca.pem >server.pem
) 2>/dev/null
cp -r /etc/postfix /usr/local/etc/
mv /etc/rspamd /usr/local/etc/ && ln -s /usr/local/etc/rspamd /etc/rspamd
mkdir -p /usr/local/etc/nginx /usr/local/etc/squid/errors /usr/local/etc/stunnel \
    /usr/local/etc/tor /usr/local/etc/frr /usr/local/openssl /var/dhcpd/etc /var/dhcpd/var/db \
    /var/db /var/squid/cache
cp /etc/nginx/mime.types /etc/nginx/fastcgi_params /usr/local/etc/nginx/
cp /etc/ssl/openssl.cnf /usr/local/openssl/
mkdir -p /usr/local/etc/ssl && cp /etc/ssl/certs/ca-certificates.crt /usr/local/etc/ssl/cert.pem
cp /etc/squid/errorpage.css /usr/share/squid/mime.conf /usr/local/etc/squid/ 2>/dev/null || true
