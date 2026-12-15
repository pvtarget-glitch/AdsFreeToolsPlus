<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>📱 Device Information</h1>
			<p>Technical details about your current device and browser</p>
		</header>

		<div class="tool-content">
			<div class="info-grid">
				<div class="info-card">
					<h3>🖥️ Screen</h3>
					<div class="row">
						<span>Size:</span>
						<strong>{{ info.screen.width }} x {{ info.screen.height }}</strong>
					</div>
					<div class="row">
						<span>Available:</span>
						<strong
							>{{ info.screen.availWidth }} x
							{{ info.screen.availHeight }}</strong
						>
					</div>
					<div class="row">
						<span>Color Depth:</span>
						<strong>{{ info.screen.colorDepth }} bit</strong>
					</div>
					<div class="row">
						<span>Pixel Ratio:</span>
						<strong>{{ info.screen.pixelRatio }}x</strong>
					</div>
					<div class="row">
						<span>Orientation:</span>
						<strong>{{ info.screen.orientation }}</strong>
					</div>
				</div>

				<div class="info-card">
					<h3>🌐 Browser</h3>
					<div class="row">
						<span>Name:</span> <strong>{{ info.browser.name }}</strong>
					</div>
					<div class="row">
						<span>Version:</span> <strong>{{ info.browser.version }}</strong>
					</div>
					<div class="row">
						<span>Platform:</span> <strong>{{ info.browser.platform }}</strong>
					</div>
					<div class="row">
						<span>Language:</span> <strong>{{ info.browser.language }}</strong>
					</div>
					<div class="row">
						<span>Cookies:</span>
						<strong>{{ info.browser.cookies ? 'Enabled' : 'Disabled' }}</strong>
					</div>
				</div>

				<div class="info-card">
					<h3>⚙️ Hardware</h3>
					<div class="row">
						<span>CPU Cores:</span>
						<strong>{{ info.hardware.cores || 'Unknown' }}</strong>
					</div>
					<div class="row">
						<span>Memory (RAM):</span>
						<strong>~{{ info.hardware.memory || 'Unknown' }} GB</strong>
					</div>
					<div class="row">
						<span>Touch Screen:</span>
						<strong>{{ info.hardware.touch ? 'Yes' : 'No' }}</strong>
					</div>
				</div>
			</div>

			<div class="user-agent-box">
				<label>User Agent String</label>
				<code>{{ info.userAgent }}</code>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>This information is read from your browser locally. We do not store
					or track this data.</span
				>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { onMounted, reactive } from 'vue'

const info = reactive({
	screen: {},
	browser: {},
	hardware: {},
	userAgent: '',
})

onMounted(() => {
	// Screen
	info.screen = {
		width: window.screen.width,
		height: window.screen.height,
		availWidth: window.screen.availWidth,
		availHeight: window.screen.availHeight,
		colorDepth: window.screen.colorDepth,
		pixelRatio: window.devicePixelRatio,
		orientation: screen.orientation ? screen.orientation.type : 'Unknown',
	}

	// Browser (Simple detection)
	const ua = navigator.userAgent
	let browserName = 'Unknown'
	if (ua.indexOf('Firefox') > -1) browserName = 'Firefox'
	else if (ua.indexOf('SamsungBrowser') > -1) browserName = 'Samsung Internet'
	else if (ua.indexOf('Opera') > -1 || ua.indexOf('OPR') > -1)
		browserName = 'Opera'
	else if (ua.indexOf('Trident') > -1) browserName = 'Internet Explorer'
	else if (ua.indexOf('Edge') > -1) browserName = 'Edge'
	else if (ua.indexOf('Chrome') > -1) browserName = 'Chrome'
	else if (ua.indexOf('Safari') > -1) browserName = 'Safari'

	info.browser = {
		name: browserName,
		version: navigator.appVersion,
		platform: navigator.platform,
		language: navigator.language,
		cookies: navigator.cookieEnabled,
	}

	// Hardware
	info.hardware = {
		cores: navigator.hardwareConcurrency,
		memory: navigator.deviceMemory,
		touch: 'ontouchstart' in window || navigator.maxTouchPoints > 0,
	}

	info.userAgent = ua
})
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 900px;
	margin: 0 auto;
}
.tool-header {
	margin-bottom: 2rem;
}
.back-link {
	display: inline-flex;
	align-items: center;
	gap: 0.5rem;
	color: var(--text-secondary);
	margin-bottom: 1rem;
	&:hover {
		color: var(--accent);
	}
}

.info-grid {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
	gap: 1.5rem;
	margin-bottom: 2rem;
}

.info-card {
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	padding: 1.5rem;

	h3 {
		margin-bottom: 1rem;
		font-size: 1.1rem;
		padding-bottom: 0.5rem;
		border-bottom: 1px solid var(--border);
	}

	.row {
		display: flex;
		justify-content: space-between;
		margin-bottom: 0.75rem;
		font-size: 0.9rem;

		span {
			color: var(--text-secondary);
		}
		strong {
			color: var(--text-primary);
		}
	}
}

.user-agent-box {
	background: var(--bg-tertiary);
	padding: 1.5rem;
	border-radius: var(--radius-md);
	margin-bottom: 2rem;

	label {
		display: block;
		margin-bottom: 0.5rem;
		font-weight: 600;
		font-size: 0.9rem;
	}
	code {
		display: block;
		word-break: break-all;
		color: var(--accent);
		font-family: monospace;
		line-height: 1.4;
	}
}

.privacy-note {
	display: flex;
	align-items: center;
	gap: 0.625rem;
	padding: 1rem 1.25rem;
	font-size: 0.875rem;
	color: var(--text-secondary);
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);

	.icon {
		flex-shrink: 0;
	}
}
</style>
