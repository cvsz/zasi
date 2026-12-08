import { defineConfig } from 'vite';

export default defineConfig({
  root: 'world-room',
  server: {
    host: '0.0.0.0',
    port: 5174,
    proxy: {
      '/api/world-room': 'http://0.0.0.0:8090',
    },
  },
  build: {
    outDir: '../web/dist/world-room',
    emptyOutDir: true,
  },
});
