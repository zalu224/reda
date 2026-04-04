FROM node:24-alpine AS build
WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .
RUN npm run build

FROM node:24-alpine AS runtime
WORKDIR /app

ENV NODE_ENV=production
ENV PRIVATE_BIND_HOST=0.0.0.0
ENV PRIVATE_PORT=4180

COPY --from=build /app/dist ./dist
COPY --from=build /app/scripts ./scripts

EXPOSE 4180

CMD ["node", "scripts/private-serve.mjs"]
