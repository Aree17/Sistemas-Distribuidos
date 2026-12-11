#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

if [ -n "${JAVA_HOME:-}" ] && [ -x "$JAVA_HOME/bin/javac" ]; then
    export PATH="$JAVA_HOME/bin:$PATH"
fi

if ! command -v javac >/dev/null 2>&1 || ! command -v java >/dev/null 2>&1; then
    echo "Error: no se encontró un JDK. Instala Java 17 o superior." >&2
    echo "Comprueba con: java -version && javac -version" >&2
    exit 1
fi

rm -rf out
mkdir -p out
javac -encoding UTF-8 -d out ./*.java
java -cp out PracticaBully
