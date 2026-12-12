#!/usr/bin/env bash
# Build sable, install the jar into the local test instance and launch it until the world is ready or the client crashes.
set -u
ROOT=/home/pandaroux/Documents/Games/Minecraft/26.4Fabric
JAVA_HOME=$ROOT/tools/jdk-25
export JAVA_HOME
export PATH=$JAVA_HOME/bin:$PATH

cd "$ROOT/mods/sable" || exit 1
if ! ./gradlew build --console=plain 2>&1 | grep -E "BUILD (SUCCESSFUL|FAILED)"; then
    echo "build output missing"
fi
JAR=$(ls build/libs/sable-fabric-26.4-*-port.1+mc26.4.jar | head -1)
cp "$JAR" "$ROOT/sable-test/mods/" || exit 1

cd "$ROOT" || exit 1
rm -f sable-test/logs/latest.log
# shellcheck disable=SC1090
DISPLAY=:0 nohup /tmp/launch-sable.sh sable-test --quickPlaySingleplayer sableworld > /tmp/sable-client.log 2>&1 &

START=$(date +%s)
for _ in $(seq 1 150); do
    L=sable-test/logs/latest.log
    if [ -f "$L" ]; then
        if grep -qE "Joining world|Preparing spawn area" "$L"; then echo "READY"; exit 0; fi
        if grep -qE "Minecraft has crashed" "$L"; then echo "CRASH"; exit 2; fi
        if grep -qE "Mixin apply for mod sable failed|Critical injection failure" "$L"; then
            sleep 3; echo "MIXIN-FAIL"; exit 4
        fi
    fi
    # a new crash report means the client died
    NEW=$(find sable-test/crash-reports -name '*.txt' -newermt "@$START" 2>/dev/null | head -1)
    if [ -n "$NEW" ]; then echo "CRASH-REPORT $NEW"; exit 2; fi
    sleep 2
done
echo "TIMEOUT"
exit 3
