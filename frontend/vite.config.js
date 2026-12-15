import vue from '@vitejs/plugin-vue'
import { defineConfig } from 'vite'
import { VitePWA } from 'vite-plugin-pwa'

export default defineConfig({
	base: '/',
	build: { license: { fileName: 'THIRD_PARTY_LICENSES.md' } },
	plugins: [
		vue(),
		VitePWA({
			registerType: 'autoUpdate',
			includeAssets: ['icon.svg', 'icon-192.png', 'icon-512.png'],
			manifest: {
				name: 'AdsFreeToolsPlus',
				short_name: 'AdsFreeToolsPlus',
				description: 'Browser utilities and self-hosted server tools.',
				theme_color: '#00FF88',
				background_color: '#111111',
				display: 'standalone',
				scope: './',
				start_url: './',
				icons: [
					{ src: 'icon-192.png', sizes: '192x192', type: 'image/png' },
					{ src: 'icon-512.png', sizes: '512x512', type: 'image/png' },
				],
			},
			workbox: {
				navigateFallbackDenylist: [/^\/api(?:\/|$)/, /^\/ws(?:\/|$)/],
				globPatterns: ['**/*.{js,mjs,css,html,ico,png,svg,woff2}'],
				// Лимит для кэширования
				maximumFileSizeToCacheInBytes: 12 * 1024 * 1024,
			},
		}),
	],
	server: { proxy: { '/api': 'http://127.0.0.1:8080', '/ws': { target: 'ws://127.0.0.1:8080', ws: true } } },
	resolve: {
		alias: {
			'@': '/src',
		},
	},
})
