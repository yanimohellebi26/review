import { defineConfig } from 'vite';
import { sveltekit } from '@sveltejs/kit/vite';

export default defineConfig({
  plugins: [sveltekit()],
  optimizeDeps: {
    exclude: ['chunk-OZ5NLBK3'] // Remplacez par le nom de la dépendance problématique
  }
});