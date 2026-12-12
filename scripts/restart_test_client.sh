#!/usr/bin/env bash
# Rebuild sable, install the jar in the sable-test instance and stop the old sable-test client.
# Start it afterwards with:
#   cd /home/pandaroux/Documents/Games/Minecraft/26.4Fabric && DISPLAY=:0 /tmp/launch-sable.sh sable-test > /tmp/sable-client.log 2>&1
set -eu
ROOT=/home/pandaroux/Documents/Games/Minecraft/26.4Fabric
export JAVA_HOME=$ROOT/tools/jdk-25
export PATH=$JAVA_HOME/bin:$PATH

cd "$ROOT/mods/sable"
./gradlew build --console=plain 2>&1 | grep -E "error:|BUILD (SUCCESSFUL|FAILED)"

for pid in $(pgrep -f KnotClient || true); do
    if tr '\0' ' ' < "/proc/$pid/cmdline" 2>/dev/null | grep -q -- "--gameDir $ROOT/sable-test"; then
        echo "stopping sable-test client $pid"
        kill "$pid" 2>/dev/null || true
        for _ in $(seq 1 30); do kill -0 "$pid" 2>/dev/null || break; sleep 1; done
        kill -0 "$pid" 2>/dev/null && kill -9 "$pid" 2>/dev/null || true
    fi
done

cp build/libs/sable-fabric-26.4-*-port.1+mc26.4.jar "$ROOT/sable-test/mods/"
rm -f "$ROOT/sable-test/logs/latest.log" /tmp/sable-client.log
echo installed
