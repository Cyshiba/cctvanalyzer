# Next.js frontend — placeholder Dockerfile (Phase 1 scaffold)
# Real multi-stage build (deps -> build -> standalone runtime) added in Phase 5.
FROM node:20-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
EXPOSE 3000
CMD ["npm", "run", "dev"]
