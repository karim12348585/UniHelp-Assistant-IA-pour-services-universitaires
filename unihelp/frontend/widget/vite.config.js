import { defineConfig } from 'vite'

export default defineConfig({
  build: {
    lib: {
      entry: 'src/unihelp.js',
      name: 'UniHelp',
      fileName: 'unihelp',
      formats: ['iife']
    },
    outDir: 'dist',
    rollupOptions: {
      output: {
        inlineDynamicImports: true
      }
    }
  },
  server: {
    port: 3000,
    open: true
  }
})
