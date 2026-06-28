FROM node:20-slim

WORKDIR /app

# Copy package files
COPY package.json bun.lock* ./

# Install dependencies using npm (more portable than bun for Docker)
RUN npm install

# Copy application code
COPY . .

# Build the application
RUN npm run build

# Expose port
EXPOSE 3000

# Start preview server
CMD ["npm", "run", "preview", "--", "--host", "0.0.0.0", "--port", "3000"]
