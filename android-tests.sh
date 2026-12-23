set -eu
cd "$(dirname "$0")/.."
out=$(mktemp -d)
trap 'rm -rf "$out"' EXIT
java -m jdk.compiler/com.sun.tools.javac.Main -source 17 -target 17 -d "$out" app/src/main/java/in/voicepilot/mobile/Command.java app/src/main/java/in/voicepilot/mobile/Offline.java tests/Check.java
java -cp "$out" in.voicepilot.mobile.Check
