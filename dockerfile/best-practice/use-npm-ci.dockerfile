# Exercise project installs and commands that should be left alone.
FROM node:22.23.4 AS app
WORKDIR /app
COPY package.json package-lock.json ./
# ruleid: use-npm-ci
RUN npm install

FROM node:22.23.4 AS exec
WORKDIR /app
COPY ["package-lock.json", "package.json", "."]
# ruleid: use-npm-ci
RUN ["npm", "i"]

FROM node:22.23.4 AS reverse
WORKDIR /app
COPY package-lock.json package.json .
# ruleid: use-npm-ci
RUN npm i

FROM node:22.23.4 AS json-copy
WORKDIR /app
COPY ["package.json", "package-lock.json", "./"]
# ruleid: use-npm-ci
RUN ["npm", "install"]

FROM node:22.23.4 AS locked
WORKDIR /app
COPY package.json package-lock.json ./
# ok: use-npm-ci
RUN npm ci

FROM node:22.23.4 AS tool
WORKDIR /app
COPY package.json package-lock.json ./
# ok: use-npm-ci
RUN npm install --global typescript@5.9.3

FROM node:22.23.4 AS add
WORKDIR /app
COPY package.json package-lock.json ./
# ok: use-npm-ci
RUN npm install lodash@4.17.21

FROM node:22.23.4 AS add-exec
WORKDIR /app
COPY package.json package-lock.json ./
# ok: use-npm-ci
RUN ["npm", "install", "lodash@4.17.21"]

FROM node:22.23.4 AS inline-directory
WORKDIR /app
COPY package.json package-lock.json ./
# ok: use-npm-ci
RUN cd /tmp && npm install

FROM node:22.23.4 AS no-lock
WORKDIR /app
COPY package.json ./
# ok: use-npm-ci
RUN npm install

FROM node:22.23.4 AS other-stage
COPY package.json package-lock.json ./
FROM node:22.23.4 AS new-stage
# ok: use-npm-ci
RUN npm install

FROM node:22.23.4 AS other-directory
WORKDIR /app
COPY package.json package-lock.json ./
WORKDIR /tmp
# ok: use-npm-ci
RUN npm install

FROM node:22.23.4 AS separate-destination
WORKDIR /app
COPY package.json package-lock.json /tmp/
# ok: use-npm-ci
RUN npm install
