FROM ghcr.io/cirruslabs/android-sdk:36 AS builder
WORKDIR /workspace
ENV GRADLE_USER_HOME=/gradle-cache
RUN apt-get update && apt-get install -y --no-install-recommends python3-venv \
    && rm -rf /var/lib/apt/lists/*
RUN --mount=type=bind,source=resources/scripts/requirements.txt,target=/tmp/requirements.txt \
    python3 -m venv /opt/icons && /opt/icons/bin/pip install --no-cache-dir \
    -c /tmp/requirements.txt natsort PyYAML termcolor
COPY --chmod=755 <<'EOF' /usr/local/bin/build-foss-apk
#!/bin/sh
set -eu
workspace=$(mktemp -d)
trap 'rm -rf "$workspace"' EXIT
cd "$workspace"
mkdir -p app resources/scripts/ci
ln -sfn /src/gradlew /src/gradle /src/*.gradle /src/gradle.properties .
ln -sfn /src/app/*.gradle /src/app/*.pro app/
cp -a /src/app/src app/
cp -a /src/contribs .
cp -a /src/resources/vectors resources/
cp /src/resources/scripts/*.py resources/scripts/
cp /src/resources/scripts/ci/build.py resources/scripts/ci/
ln -s /src/resources/scripts/ci/foss-dev.p12 resources/scripts/ci/
/opt/icons/bin/python resources/scripts/ci/build.py icons
timestamp=${BUILD_TIMESTAMP:-$(date +%s)}
bash gradlew --no-daemon --build-cache "-PdockerVersionCode=$timestamp" :app:assembleFossRelease
cp app/build/outputs/apk/foss/release/app-foss-release.apk "$1/delta-foss-$timestamp.apk"
EOF
ENTRYPOINT ["/usr/local/bin/build-foss-apk"]
CMD ["/out"]

FROM builder AS build
ARG BUILD_TIMESTAMP
RUN --mount=type=bind,target=/src \
    --mount=type=cache,id=delta-gradle,target=/gradle-cache,sharing=locked \
    /usr/local/bin/build-foss-apk /tmp

FROM scratch AS apk
COPY --from=build /tmp/delta-foss-*.apk /
