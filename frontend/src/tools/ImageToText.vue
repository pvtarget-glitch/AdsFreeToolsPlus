<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>📄 Image to Text (OCR)</h1>
			<p>Extract text from images using AI</p>
		</header>

		<div class="tool-content">
			<div v-if="!status && !result" class="upload-section">
				<label class="btn btn-lg">
					Select Image
					<input type="file" @change="recognize" accept="image/*" hidden />
				</label>
			</div>

			<div v-if="status" class="loading-state">
				<div class="spinner"></div>
				<p>{{ status }}</p>
				<div class="progress-bar">
					<div class="fill" :style="{ width: progress + '%' }"></div>
				</div>
			</div>

			<div v-if="result" class="result-section">
				<div class="result-header">
					<h3>Extracted Text</h3>
					<button @click="copy" class="btn-copy">Copy</button>
				</div>
				<textarea v-model="result" readonly></textarea>
				<button @click="reset" class="btn btn-outline mt-2">Start Over</button>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>Processing happens locally using Tesseract.js. No images are
					uploaded.</span
				>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import Tesseract from 'tesseract.js'
import { ref } from 'vue'

const status = ref('')
const progress = ref(0)
const result = ref('')

function recognize(e) {
	const file = e.target.files[0]
	if (!file) return

	status.value = 'Initializing Tesseract...'
	progress.value = 0

	Tesseract.recognize(file, 'eng', {
		logger: m => {
			if (m.status === 'recognizing text') {
				status.value = `Recognizing text... ${Math.round(m.progress * 100)}%`
				progress.value = m.progress * 100
			} else {
				status.value = m.status
			}
		},
	}).then(({ data: { text } }) => {
		result.value = text
		status.value = ''
	})
}

function copy() {
	navigator.clipboard.writeText(result.value)
}
function reset() {
	result.value = ''
	status.value = ''
	progress.value = 0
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

.upload-section {
	text-align: center;
	padding: 4rem;
	background: var(--bg-secondary);
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);
}
.btn-lg {
	padding: 1rem 3rem;
	font-size: 1.2rem;
	cursor: pointer;
}

.loading-state {
	text-align: center;
	padding: 3rem;
	.spinner {
		width: 40px;
		height: 40px;
		border: 4px solid var(--border);
		border-top-color: var(--accent);
		border-radius: 50%;
		margin: 0 auto 1rem;
		animation: spin 1s linear infinite;
	}
	.progress-bar {
		height: 6px;
		background: var(--bg-tertiary);
		border-radius: 3px;
		overflow: hidden;
		margin-top: 1rem;
		width: 200px;
		margin: 1rem auto;
		.fill {
			height: 100%;
			background: var(--accent);
			transition: width 0.2s;
		}
	}
}

.result-section {
	textarea {
		width: 100%;
		height: 300px;
		padding: 1rem;
		border-radius: var(--radius-md);
		border: 1px solid var(--border);
		background: var(--bg-secondary);
		color: var(--text-primary);
		font-size: 1rem;
		line-height: 1.6;
	}
	.result-header {
		display: flex;
		justify-content: space-between;
		align-items: center;
		margin-bottom: 1rem;
	}
}

.mt-2 {
	margin-top: 1rem;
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
