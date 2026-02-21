# ==========================
# Simple RAG Frontend Dockerfile (Multi-stage)
# ==========================

# ---- Stage 1: Build ----
FROM node:20-alpine AS builder

WORKDIR /app

# 复制依赖文件
COPY package.json package-lock.json ./

# 安装依赖
RUN npm ci

# 复制源码
COPY . .

# 构建时设置 API 地址为空（使用同源 nginx 反向代理）
ENV VITE_API_BASE_URL=

# 构建
RUN npm run build

# ---- Stage 2: Serve ----
FROM nginx:alpine

# 复制自定义 nginx 配置
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 从构建阶段复制产物
COPY --from=builder /app/dist /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
