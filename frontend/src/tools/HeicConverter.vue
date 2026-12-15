<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🍏 HEIC to JPG Converter</h1>
			<p>Convert iPhone photos (HEIC/HEIF) to standard JPG</p>
		</header>

		<div class="tool-content">
			<div class="upload-section">
				<input
					type="file"
					@change="handleFile"
					id="heic-input"
					accept=".heic,.heif"
					:disabled="isProcessing"
					hidden
				/>
				<label for="heic-input" class="drop-zone">
					<span class="icon">🖼️</span>
					<p>Click to upload .HEIC file</p>
				</label>
			</div>

			<div v-if="isProcessing" class="processing">
				<div class="spinner"></div>
				<p>Converting... This may take a few seconds.</p>
			</div>

			<div v-if="result" class="result-section">
				<h3>Conversion Complete!</h3>
				<div class="preview">
					<img :src="result" alt="Converted" />
				</div>
				<a :href="result" :download="fileName + '.jpg'" class="btn btn-download"
					>Download JPG</a
				>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>Conversion happens locally. Your photos never leave your
					device.</span
				>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import { firstBlob } from '@/utils/conversion.js'
import DonateButton from '@/components/DonateButton.vue'
import heic2any from 'heic2any'
import { onBeforeUnmount, ref } from 'vue'

const result = ref(null)
const isProcessing = ref(false)
const fileName = ref('')
let disposed = false
onBeforeUnmount(() => {
	disposed = true
	if (result.value) URL.revokeObjectURL(result.value)
})

async function handleFile(e) {
	const file = e.target.files[0]
	if (!file || isProcessing.value) return
	if (result.value) URL.revokeObjectURL(result.value)

	fileName.value = file.name.replace(/\.[^/.]+$/, '')
	isProcessing.value = true
	result.value = null

	try {
		const blob = await heic2any({
			blob: file,
			toType: 'image/jpeg',
			quality: 0.8,
		})

		if (!disposed) result.value = URL.createObjectURL(firstBlob(blob))
	} catch (e) {
		if (!disposed) alert('Error converting file. Make sure it is a valid HEIC image.')
	} finally {
		isProcessing.value = false
	}
}
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 800px;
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

.drop-zone {
	display: block;
	padding: 4rem;
	background: var(--bg-secondary);
	border: 2px dashed var(--border);
	border-radius: var(--radius-lg);
	text-align: center;
	cursor: pointer;
	.icon {
		font-size: 3rem;
		display: block;
		margin-bottom: 1rem;
	}
}

.processing {
	text-align: center;
	padding: 2rem;
	.spinner {
		width: 40px;
		height: 40px;
		border: 4px solid var(--border);
		border-top-color: var(--accent);
		border-radius: 50%;
		margin: 0 auto 1rem;
		animation: spin 1s linear infinite;
	}
}

.result-section {
	text-align: center;
	margin-top: 2rem;
	.preview img {
		max-width: 100%;
		max-height: 400px;
		border-radius: 8px;
		margin-bottom: 1rem;
	}
	.btn-download {
		display: inline-block;
		padding: 1rem 2rem;
		background: var(--accent);
		color: var(--on-accent);
		border-radius: 8px;
		text-decoration: none;
		font-weight: 600;
	}
}

.privacy-note {
	background: var(--bg-tertiary);
	padding: 1rem;
	border-radius: var(--radius-md);
	margin-top: 2rem;
	display: flex;
	gap: 0.5rem;
	font-size: 0.9rem;
}
@keyframes spin {
	to {
		transform: rotate(360deg);
	}
}
</style>
