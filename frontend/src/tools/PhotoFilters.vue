<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🎨 Photo Filters</h1>
			<p>Apply filters and adjust image settings</p>
		</header>

		<div class="tool-content">
			<div class="upload-section" v-if="!imgSrc">
				<label class="btn btn-lg">
					Upload Photo
					<input type="file" @change="handleFile" accept="image/*" hidden />
				</label>
			</div>

			<div v-else class="editor-container">
				<div class="preview-area">
					<img :src="imgSrc" :style="filterStyle" ref="imgRef" />
				</div>

				<div class="controls">
					<div class="sliders">
						<div class="control-group">
							<label>Brightness ({{ filters.brightness }}%)</label>
							<input
								type="range"
								v-model="filters.brightness"
								min="0"
								max="200"
							/>
						</div>
						<div class="control-group">
							<label>Contrast ({{ filters.contrast }}%)</label>
							<input
								type="range"
								v-model="filters.contrast"
								min="0"
								max="200"
							/>
						</div>
						<div class="control-group">
							<label>Saturation ({{ filters.saturate }}%)</label>
							<input
								type="range"
								v-model="filters.saturate"
								min="0"
								max="200"
							/>
						</div>
						<div class="control-group">
							<label>Grayscale ({{ filters.grayscale }}%)</label>
							<input
								type="range"
								v-model="filters.grayscale"
								min="0"
								max="100"
							/>
						</div>
						<div class="control-group">
							<label>Sepia ({{ filters.sepia }}%)</label>
							<input type="range" v-model="filters.sepia" min="0" max="100" />
						</div>
						<div class="control-group">
							<label>Blur ({{ filters.blur }}px)</label>
							<input type="range" v-model="filters.blur" min="0" max="10" />
						</div>
					</div>

					<div class="actions">
						<button @click="download" class="btn">Download</button>
						<button @click="reset" class="btn btn-ghost">Reset</button>
						<button @click="imgSrc = null" class="btn btn-outline">
							New Image
						</button>
					</div>
				</div>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, reactive, ref } from 'vue'

const imgSrc = ref(null)
const imgRef = ref(null)

const defaultFilters = {
	brightness: 100,
	contrast: 100,
	saturate: 100,
	grayscale: 0,
	sepia: 0,
	blur: 0,
}

const filters = reactive({ ...defaultFilters })

const filterStyle = computed(() => {
	return {
		filter: `brightness(${filters.brightness}%) contrast(${filters.contrast}%) saturate(${filters.saturate}%) grayscale(${filters.grayscale}%) sepia(${filters.sepia}%) blur(${filters.blur}px)`,
	}
})

function handleFile(e) {
	const file = e.target.files[0]
	if (file) imgSrc.value = URL.createObjectURL(file)
}

function reset() {
	Object.assign(filters, defaultFilters)
}

function download() {
	const canvas = document.createElement('canvas')
	const ctx = canvas.getContext('2d')
	const img = imgRef.value

	canvas.width = img.naturalWidth
	canvas.height = img.naturalHeight

	// Apply filters to context
	ctx.filter = `brightness(${filters.brightness}%) contrast(${filters.contrast}%) saturate(${filters.saturate}%) grayscale(${filters.grayscale}%) sepia(${filters.sepia}%) blur(${filters.blur}px)`

	ctx.drawImage(img, 0, 0)

	const link = document.createElement('a')
	link.download = 'edited-image.png'
	link.href = canvas.toDataURL()
	link.click()
}
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 1000px;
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
	padding: 4rem;
	text-align: center;
	background: var(--bg-secondary);
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);
}
.btn-lg {
	padding: 1rem 2rem;
	font-size: 1.2rem;
	cursor: pointer;
}

.editor-container {
	display: grid;
	grid-template-columns: 1fr 300px;
	gap: 2rem;
	@media (max-width: 768px) {
		grid-template-columns: 1fr;
	}
}

.preview-area {
	background: var(--bg-tertiary);
	display: flex;
	justify-content: center;
	align-items: center;
	border-radius: var(--radius-lg);
	overflow: hidden;
	max-height: 600px;
	img {
		max-width: 100%;
		max-height: 100%;
		object-fit: contain;
	}
}

.controls {
	background: var(--bg-secondary);
	padding: 1.5rem;
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);
	h3 {
		margin-bottom: 1rem;
	}
}

.control-group {
	margin-bottom: 1rem;
	label {
		display: block;
		font-size: 0.85rem;
		margin-bottom: 0.25rem;
	}
	input {
		width: 100%;
	}
}

.actions {
	display: flex;
	flex-direction: column;
	gap: 0.5rem;
	margin-top: 2rem;
}
</style>
