#!/bin/sh
# Прогоняет config.xml со стандартного ввода через штатные миграции, валидацию и шаблоны OPNsense.
# Печатает только проблемы; код возврата 0, если их нет.
set -eu
script=/usr/local/opnsense/mvc/script
run() {
    php -d display_errors=stderr -d error_reporting=E_ERROR -d auto_prepend_file=/stand/stubs.php \
        -d include_path=/usr/local/opnsense/mvc:/usr/local/etc/inc "$@"
}

cat >/conf/config.xml
cp /conf/config.xml /tmp/before.xml
# установлены только плагины из system.firmware.plugins, как на настоящей системе
for plugin in $(sed -n '/<firmware/,/<\/firmware>/s/.*<plugins>\(.*\)<\/plugins>.*/\1/p' /conf/config.xml |
    tr , ' '); do
    cp -a "/plugins/$(echo "${plugin#os-}" | sed 's/^zabbix[0-9]*-/zabbix-/')/." /usr/local/
done
run "$script/run_migrations.php" >/tmp/migrations 2>/tmp/stderr
run "$script/run_validations.php" >/tmp/validations 2>>/tmp/stderr
run /stand/changes.php /tmp/before.xml /conf/config.xml >/tmp/changes 2>>/tmp/stderr
run /stand/legacy.php >/dev/null 2>>/tmp/stderr
python3 /stand/services.py >/tmp/services 2>>/tmp/stderr

{
    # разделы, которых нет в файле, OPNsense создаёт сама: это «from 0.0.0»
    grep '^Migrated ' /tmp/migrations | grep -v ' from 0\.0\.0 to '
    # OPNsense не принимает собственные записи: алиасы __<интерфейс>_network, группы интерфейсов,
    # которые она добавляет к разделу из файла, если он не пуст
    grep -vE -e '^OPNsense\\Firewall\\Alias\.aliases\.alias\.__[a-zA-Z0-9_]+\.name => ' \
        -e '^OPNsense\\Firewall\\Group\.ifgroupentry\.(openvpn|enc0|wireguard)\.' /tmp/validations
    cat /tmp/changes /tmp/services
    grep -v '^sysctl: ' /tmp/stderr
} >/tmp/problems || true
cat /tmp/problems
test ! -s /tmp/problems
