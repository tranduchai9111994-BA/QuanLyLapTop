import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'
import { codeMapPlugin } from './codeMapPlugin.ts'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react(), codeMapPlugin()],
})
