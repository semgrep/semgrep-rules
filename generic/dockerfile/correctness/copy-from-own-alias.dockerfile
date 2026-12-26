# cf. https://github.com/hadolint/hadolint/wiki/DL3023

# ruleid: copy-from-own-alias
FROM debian:jesse as build

RUN stuff

COPY --from=build some stuff ./

# ok: copy-from-own-alias
FROM debian:jesse AS other

COPY some stuff ./

# ok: copy-from-own-alias
FROM alpine:3.20 as cache
RUN mkdir /cache

FROM alpine:3.20 AS builder
COPY --from=cache /cache /cache

FROM alpine:3.20 AS deploy
RUN true

# ruleid: copy-from-own-alias
FROM alpine:3.20 AS final
RUN mkdir /cache
COPY --from=final /cache /cache
