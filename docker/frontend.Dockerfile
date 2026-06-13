# Production image for the ERP Billing Demo React frontend.
#
# Build context is the erp-billing-demo/ project root, e.g.:
#   docker build -f docker/frontend.Dockerfile -t erp-billing-frontend .
#
# Builds the Vite app, then serves the static bundle with nginx. nginx also
# proxies /api/* to the backend service (see docker/nginx.conf), so the app
# uses its default same-origin API base URL ("/api/v1") with no build-time
# configuration needed.

FROM node:20-alpine AS build
WORKDIR /app
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM nginx:1.27-alpine
COPY docker/nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
