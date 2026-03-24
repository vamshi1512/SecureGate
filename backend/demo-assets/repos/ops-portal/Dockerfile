FROM node:16-alpine
WORKDIR /web
COPY package.json .
RUN npm install
COPY src ./src
CMD ["node", "src/config/admin.ts"]
