FROM ghcr.io/cirruslabs/android-sdk:36 AS builder
WORKDIR /workspace
ENV GRADLE_USER_HOME=/gradle-cache
COPY --chmod=755 <<'EOF' /usr/local/bin/build-foss-apk
#!/bin/sh
set -eu
mkdir -p app
ln -sfn /src/gradlew /src/gradle /src/*.gradle /src/gradle.properties /src/resources .
ln -sfn /src/app/*.gradle /src/app/*.pro /src/app/src app/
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
