# node:24 потому что ветки до 22 уязвимы к этой хрени node2Shell
ARG NODE_IMAGE=docker.io/library/node:24-alpine
ARG ANGIE_IMAGE=docker.angie.software/angie:minimal

# --- Этап 1: сборка статики ---
FROM ${NODE_IMAGE} AS build-stage

WORKDIR /opt/app
RUN chown node:node /opt/app
USER node

COPY --chown=node:node package*.json ./
# Регистри и авторизация приходят готовым .npmrc через BuildKit secret
# секрет не попадает в логи сборки.
RUN --mount=type=secret,id=npmrc,target=/opt/app/.npmrc,uid=1000 \
    npm ci

COPY --chown=node:node tsconfig.json vite.config.ts index.html ./
COPY --chown=node:node src ./src
RUN npm run build

# --- Этап 2: раздача через Angie ---
# Мастер-процесс Angie стартует от root
# рабочие процессы — от непривилегированного пользователя angie.
FROM ${ANGIE_IMAGE}

COPY --from=build-stage /opt/app/dist /usr/share/angie/html
COPY angie.conf /etc/angie/http.d/default.conf

EXPOSE 80
CMD ["angie", "-g", "daemon off;"]
