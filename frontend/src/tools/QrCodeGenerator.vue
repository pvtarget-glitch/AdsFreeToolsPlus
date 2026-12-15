<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>📱 QR Code Generator</h1>
			<p>Generate QR codes from text, URLs, or data</p>
		</header>

		<div class="tool-content">
			<div class="input-section">
				<label for="input">Content</label>
				<textarea
					id="input"
					v-model="content"
					placeholder="Enter text, URL, or any data..."
					@input="generateQR"
					spellcheck="false"
				></textarea>

				<div class="quick-actions">
					<button @click="setTemplate('url')" class="btn-quick">🔗 URL</button>
					<button @click="setTemplate('email')" class="btn-quick">
						📧 Email
					</button>
					<button @click="setTemplate('phone')" class="btn-quick">
						📱 Phone
					</button>
					<button @click="setTemplate('wifi')" class="btn-quick">
						📶 WiFi
					</button>
				</div>
			</div>

			<div class="settings-section">
				<h3>⚙️ Settings</h3>

				<div class="settings-grid">
					<div class="setting-item">
						<label for="size">Size (px)</label>
						<input
							id="size"
							type="number"
							v-model.number="size"
							min="100"
							max="1000"
							step="50"
							@input="generateQR"
						/>
					</div>

					<div class="setting-item">
						<label for="color">Foreground Color</label>
						<div class="color-input">
							<input
								id="color"
								type="color"
								v-model="fgColor"
								@input="generateQR"
							/>
							<input
								type="text"
								v-model="fgColor"
								@input="generateQR"
								placeholder="#000000"
							/>
						</div>
					</div>

					<div class="setting-item">
						<label for="bgcolor">Background Color</label>
						<div class="color-input">
							<input
								id="bgcolor"
								type="color"
								v-model="bgColor"
								@input="generateQR"
							/>
							<input
								type="text"
								v-model="bgColor"
								@input="generateQR"
								placeholder="#FFFFFF"
							/>
						</div>
					</div>

					<div class="setting-item">
						<label for="errorCorrection">Error Correction</label>
						<select
							id="errorCorrection"
							v-model="errorCorrection"
							@change="generateQR"
						>
							<option value="L">Low (7%)</option>
							<option value="M">Medium (15%)</option>
							<option value="Q">Quartile (25%)</option>
							<option value="H">High (30%)</option>
						</select>
					</div>
				</div>
			</div>

			<div v-if="qrDataUrl" class="preview-section">
				<h3>📱 Preview</h3>
				<div class="qr-preview">
					<img :src="qrDataUrl" :alt="content" class="qr-image" />
				</div>

				<div class="actions">
					<button @click="downloadQR('png')" class="btn">
						💾 Download PNG
					</button>
					<button @click="downloadQR('svg')" class="btn btn-outline">
						💾 Download SVG
					</button>
					<button @click="copyQR" class="btn btn-outline">
						{{ copied ? '✓ Copied' : '📋 Copy Image' }}
					</button>
				</div>
			</div>

			<div v-if="copied" class="message success">
				✓ QR code copied to clipboard
			</div>

			<div class="info-box">
				<h3>📚 QR Code Templates</h3>
				<div class="templates">
					<div class="template-item">
						<strong>URL:</strong> <code>https://example.com</code>
					</div>
					<div class="template-item">
						<strong>Email:</strong> <code>mailto:email@example.com</code>
					</div>
					<div class="template-item">
						<strong>Phone:</strong> <code>tel:+1234567890</code>
					</div>
					<div class="template-item">
						<strong>WiFi:</strong>
						<code>WIFI:T:WPA;S:NetworkName;P:Password;;</code>
					</div>
				</div>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>QR codes are generated in your browser. Your data is never
					uploaded.</span
				>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import QRCode from 'qrcode'
import { onMounted, ref } from 'vue'

const content = ref('https://pvtarget-glitch.github.io/AdsFreeTools/')
const size = ref(300)
const fgColor = ref('#000000')
const bgColor = ref('#FFFFFF')
const errorCorrection = ref('M')
const qrDataUrl = ref('')
const copied = ref(false)

async function generateQR() {
	if (!content.value) {
		qrDataUrl.value = ''
		return
	}

	try {
		qrDataUrl.value = await QRCode.toDataURL(content.value, {
			width: size.value,
			margin: 1,
			color: {
				dark: fgColor.value,
				light: bgColor.value,
			},
			errorCorrectionLevel: errorCorrection.value,
		})
	} catch {
	}
}

async function downloadQR(format) {
	if (!content.value) return

	try {
		let url
		let filename

		if (format === 'svg') {
			const svg = await QRCode.toString(content.value, {
				type: 'svg',
				width: size.value,
				margin: 1,
				color: {
					dark: fgColor.value,
					light: bgColor.value,
				},
				errorCorrectionLevel: errorCorrection.value,
			})

			const blob = new Blob([svg], { type: 'image/svg+xml' })
			url = URL.createObjectURL(blob)
			filename = 'qrcode.svg'
		} else {
			url = qrDataUrl.value
			filename = 'qrcode.png'
		}

		const a = document.createElement('a')
		a.href = url
		a.download = filename
		a.click()

		if (format === 'svg') {
			URL.revokeObjectURL(url)
		}
	} catch {
	}
}

async function copyQR() {
	try {
		const response = await fetch(qrDataUrl.value)
		const blob = await response.blob()

		await navigator.clipboard.write([new ClipboardItem({ 'image/png': blob })])

		copied.value = true
		setTimeout(() => (copied.value = false), 2000)
	} catch {
	}
}

function setTemplate(type) {
	switch (type) {
		case 'url':
			content.value = 'https://example.com'
			break
		case 'email':
			content.value = 'mailto:email@example.com'
			break
		case 'phone':
			content.value = 'tel:+1234567890'
			break
		case 'wifi':
			content.value = 'WIFI:T:WPA;S:NetworkName;P:Password;;'
			break
	}
	generateQR()
}

onMounted(() => {
	generateQR()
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

	h1 {
		font-size: 1.75rem;
		margin-bottom: 0.375rem;
	}

	p {
		color: var(--text-secondary);
		margin: 0;
	}
}

.back-link {
	display: inline-flex;
	align-items: center;
	gap: 0.375rem;
	font-size: 0.875rem;
	color: var(--text-secondary);
	margin-bottom: 1rem;

	&:hover {
		color: var(--accent);
	}
}

.input-section {
	margin-bottom: 2rem;

	textarea {
		min-height: 120px;
		font-family: inherit;
		margin-bottom: 0.75rem;
	}
}

.quick-actions {
	display: flex;
	gap: 0.5rem;
	flex-wrap: wrap;
}

.btn-quick {
	padding: 0.5rem 1rem;
	font-size: 0.875rem;
	background: var(--bg-tertiary);
	color: var(--text-primary);
	border: 1px solid var(--border);

	&:hover {
		background: var(--bg-secondary);
		border-color: var(--accent);
		transform: none;
		box-shadow: none;
	}
}

.settings-section {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1.25rem;
	}
}

.settings-grid {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
	gap: 1.25rem;
}

.setting-item {
	label {
		display: block;
		font-size: 0.875rem;
		font-weight: 500;
		margin-bottom: 0.5rem;
	}
}

.color-input {
	display: flex;
	gap: 0.5rem;

	input[type='color'] {
		width: 50px;
		height: 40px;
		padding: 0.25rem;
		cursor: pointer;
	}

	input[type='text'] {
		flex: 1;
	}
}

.preview-section {
	padding: 1.5rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1.25rem;
	}
}

.qr-preview {
	display: flex;
	justify-content: center;
	padding: 2rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);
	margin-bottom: 1.25rem;
}

.qr-image {
	max-width: 100%;
	height: auto;
	border-radius: var(--radius-sm);
}

.actions {
	display: flex;
	gap: 0.625rem;
	flex-wrap: wrap;
}

.info-box {
	margin-top: 2rem;
	padding: 1.25rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-md);

	h3 {
		font-size: 0.9375rem;
		margin-bottom: 1rem;
	}
}

.templates {
	display: flex;
	flex-direction: column;
	gap: 0.75rem;
}

.template-item {
	font-size: 0.875rem;
	line-height: 1.6;

	strong {
		color: var(--text-primary);
		min-width: 70px;
		display: inline-block;
	}

	code {
		font-size: 0.8125rem;
	}
}

.privacy-note {
	display: flex;
	align-items: center;
	gap: 0.625rem;
	margin-top: 2rem;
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
