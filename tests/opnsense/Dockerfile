# Модели OPNsense без самой OPNsense: штатные run_migrations.php и run_validations.php
# запускаются на обычном PHP, configd и Phalcon заменены заглушками из stubs.php. Шаблоны configd
# рендерит родной движок, а результат проверяют сами службы (BIND, Unbound, hostapd, wpa_supplicant).
#
#   docker build -t opnsense-stand --build-arg "OPNSENSE_VERSION=$(cat opnsense_reference/VERSION)" \
#       tests/opnsense
#   docker run --rm -i opnsense-stand < build/config.xml       # молчит, если всё в порядке
#   OPNSENSE_STAND=opnsense-stand pytest tests/test_opnsense.py
FROM debian:trixie-slim

RUN apt-get update && \
    apt-get install -y --no-install-recommends ca-certificates curl \
        php-cli php-curl php-mbstring php-xml \
        python3 python3-jinja2 python3-netaddr python3-dnspython bind9-utils dns-root-data unbound \
        python3-ujson hostapd wpasupplicant && \
    groupadd wheel && ln -s /bin/true /sbin/ifconfig && \
    rm -rf /var/lib/apt/lists/*

ARG OPNSENSE_VERSION
RUN set -eu; \
    release=$(echo "${OPNSENSE_VERSION:?}" | cut -d. -f1,2); \
    mkdir -p /src/core /src/plugins /conf/backup /var/lib/php/tmp /var/lib/php/cache; \
    curl -fsSL "https://codeload.github.com/opnsense/core/tar.gz/refs/tags/${OPNSENSE_VERSION}" \
        | tar -xz -C /src/core --strip-components=1; \
    curl -fsSL "https://codeload.github.com/opnsense/plugins/tar.gz/refs/tags/${OPNSENSE_VERSION}" \
        | tar -xz -C /src/plugins --strip-components=1; \
    curl -fsSL "https://raw.githubusercontent.com/opnsense/src/stable/${release}/lib/libc/net/protocols" \
        -o /etc/protocols; \
    curl -fsSL "https://raw.githubusercontent.com/opnsense/src/stable/${release}/lib/lib80211/regdomain.xml" \
        -o /etc/regdomain.xml; \
    cp -r /src/core/src/etc /src/core/src/opnsense /src/core/src/www /usr/local/; \
    cp -r /src/core/contrib /usr/local/opnsense/contrib; \
    for plugin in dns/bind dns/dnscrypt-proxy emulators/qemu-guest-agent net-mgmt/zabbix-agent \
        net/chrony security/acme-client sysutils/git-backup; do \
        cp -r "/src/plugins/${plugin}/src/." /usr/local/; \
    done; \
    find /usr/local/opnsense/service/templates -name '*.in' \
        -exec sh -c 'mv "$1" "${1%.in}"' _ {} \;; \
    find /usr/local/opnsense/service/templates -name '*.link' \
        -exec sh -c 'ln -s "$(cat "$1")" "${1%.link}"' _ {} \;; \
    mkdir -p /etc/rc.conf.d /var/etc /var/unbound /usr/local/etc/namedb/working \
        /usr/local/etc/namedb/primary /usr/local/etc/namedb/named.conf.d; \
    printf '$TTL 1h\n@ SOA localhost. nobody.localhost. 1 1h 1h 1d 1h\n@ NS localhost.\n@ A 127.0.0.1\n' \
        | tee /usr/local/etc/namedb/primary/localhost-forward.db \
        >/usr/local/etc/namedb/primary/localhost-reverse.db; \
    cp /usr/share/dns/root.hints /usr/local/etc/namedb/named.root; \
    rm -rf /src

COPY stubs.php changes.php wireless.php services.py check.sh /stand/
RUN chmod +x /stand/check.sh
ENTRYPOINT ["/stand/check.sh"]
