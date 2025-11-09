FROM node:18-alpine

# Create app directory
WORKDIR /usr/src/app

# Install app dependencies
COPY package.json package-lock.json* ./
RUN npm ci --only=production || npm install --only=production

# Copy source
COPY . .

# Expose ports used by services
EXPOSE 3000 50051

# Default command - not used when override by docker-compose
CMD ["node", "src/index.js"]
