<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>📐 Image Resizer</h1>
			<p>Resize images to specific dimensions preserving aspect ratio</p>
		</header>

		<div class="tool-content">
			<div class="upload-section">
				<div v-if="!imgSrc" class="drop-zone">
					<span class="icon">🖼️</span>
					<p>Select an image to resize</p>
					<label for="resize-input" class="btn">Browse</label>
					<input
						id="resize-input"
						type="file"
						accept="image/*"
						@change="handleFile"
						hidden
					/>
				</div>

				<div v-else class="workspace">
					<img :src="imgSrc" class="preview-img" />

					<div class="controls">
						<div class="input-row">
							<div class="input-group">
								<label>Width (px)</label>
								<input
									type="number"
									v-model.number="width"
									@input="updateHeight"
								/>
							</div>
							<div
								class="link-icon"
								:class="{ locked: lockAspect }"
								@click="lockAspect = !lockAspect"
							>
								🔗
							</div>
							<div class="input-group">
								<label>Height (px)</label>
								<input
									type="number"
									v-model.number="height"
									@input="updateWidth"
								/>
							</div>
						</div>

						<div class="actions">
							<button @click="resizeAndDownload" class="btn">
								Download Resized
							</button>
							<button @click="clear" class="btn btn-outline">Cancel</button>
						</div>
					</div>
				</div>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>Resizing happens in your browser. No data is sent to servers.</span
				>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { ref } from 'vue'

const imgSrc = ref(null)
const width = ref(0)
const height = ref(0)
const lockAspect = ref(true)
let aspectRatio = 1
let fileName = ''
let originalType = ''

function handleFile(e) {
	const file = e.target.files[0]
	if (!file) return
	fileName = file.name
	originalType = file.type

	const img = new Image()
	img.src = URL.createObjectURL(file)
	img.onload = () => {
		imgSrc.value = img.src
		width.value = img.width
		height.value = img.height
		aspectRatio = img.width / img.height
	}
}

function updateHeight() {
	if (lockAspect.value) height.value = Math.round(width.value / aspectRatio)
}

function updateWidth() {
	if (lockAspect.value) width.value = Math.round(height.value * aspectRatio)
}

function resizeAndDownload() {
	const canvas = document.createElement('canvas')
	canvas.width = width.value
	canvas.height = height.value
	const ctx = canvas.getContext('2d')

	const img = new Image()
	img.src = imgSrc.value
	img.onload = () => {
		ctx.drawImage(img, 0, 0, width.value, height.value)
		const a = document.createElement('a')
		a.href = canvas.toDataURL(originalType)
		a.download = `resized-${fileName}`
		a.click()
	}
}

function clear() {
	imgSrc.value = null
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
	h1 {
		margin-bottom: 0.5rem;
	}
	p {
		color: var(--text-secondary);
	}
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
	padding: 3rem;
	background: var(--bg-secondary);
	border: 2px dashed var(--border);
	border-radius: var(--radius-lg);
	text-align: center;
	.icon {
		font-size: 3rem;
		display: block;
		margin-bottom: 1rem;
	}
}

.workspace {
	background: var(--bg-secondary);
	padding: 1.5rem;
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);
	text-align: center;
}

.preview-img {
	max-width: 100%;
	max-height: 400px;
	border-radius: 8px;
	margin-bottom: 1.5rem;
	background: url('data:image/svg+xml;utf8,<svg width="20" height="20" xmlns="http://www.w3.org/2000/svg"><rect x="0" y="0" width="10" height="10" fill="%23eee"/><rect x="10" y="10" width="10" height="10" fill="%23eee"/></svg>');
}

.controls {
	max-width: 500px;
	margin: 0 auto;
}

.input-row {
	display: flex;
	align-items: flex-end;
	gap: 1rem;
	margin-bottom: 1.5rem;
}

.input-group {
	flex: 1;
	label {
		display: block;
		font-size: 0.85rem;
		margin-bottom: 0.5rem;
		text-align: left;
	}
	input {
		width: 100%;
		padding: 0.75rem;
		border-radius: var(--radius-md);
		border: 1px solid var(--border);
		background: var(--bg-tertiary);
		color: var(--text-primary);
	}
}

.link-icon {
	font-size: 1.5rem;
	padding-bottom: 0.5rem;
	cursor: pointer;
	opacity: 0.3;
	transition: 0.2s;
	&.locked {
		opacity: 1;
		color: var(--accent);
	}
}

.actions {
	display: flex;
	gap: 1rem;
	justify-content: center;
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

@media (max-width: $mobile) {
	.input-row {
		flex-direction: column;
		align-items: stretch;

		.link-icon {
			align-self: center;
			padding-bottom: 0;
		}
	}
}
</style>
