import { defineConfig } from 'vite';
// cada compilación marca sus pedidos de datos para que el navegador no mezcle datos viejos con código nuevo
export default defineConfig({
  base: './',
  define: { __VERSION__: JSON.stringify(String(Date.now())) },
  build: { outDir: 'dist', assetsDir: 'assets', chunkSizeWarningLimit: 1500, sourcemap: false }
});
