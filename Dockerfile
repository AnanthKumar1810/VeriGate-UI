FROM mcr.microsoft.com/playwright:v1.62.1-noble
ENV PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci --ignore-scripts --no-audit --no-fund
COPY . .
CMD ["python3", "run_all.py", "--render"]
