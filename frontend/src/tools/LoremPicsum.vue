<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🖼️ Random Image Generator</h1>
			<p>Generate placeholder images for your prototypes</p>
		</header>

		<div class="tool-content">
			<div class="controls-bar">
				<div class="input-group">
					<label>Width</label>
					<input type="number" v-model="width" placeholder="600" />
				</div>
				<div class="input-group">
					<label>Height</label>
					<input type="number" v-model="height" placeholder="400" />
				</div>
				<div class="checkbox-group">
					<label><input type="checkbox" v-model="grayscale" /> Grayscale</label>
					<label><input type="checkbox" v-model="blur" /> Blur</label>
				</div>
				<button @click="refresh" class="btn">Load from Picsum</button>
			</div>

			<p>Loading an image sends a network request to Picsum.</p>
			<div class="preview-area">
				<img
					v-if="previewUrl"
					:src="previewUrl"
					alt="Random Placeholder"
					crossorigin="anonymous"
					@load="loading = false"
					@error="loading = false; error = true"
					v-show="!loading"
				/>
				<div v-if="loading" class="loading">Loading...</div>
				<p v-if="error" role="status">Could not load the image. Try again.</p>
			</div>

			<div class="url-box">
				<label>Image URL</label>
				<div class="copy-row">
					<input type="text" :value="imageUrl" readonly />
					<button @click="copy" class="btn-copy">Copy</button>
				</div>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const width = ref(600)
const height = ref(400)
const grayscale = ref(false)
const blur = ref(false)
const seed = ref(Date.now())
const loading = ref(false)
const error = ref(false)
const previewUrl = ref('')

const imageUrl = computed(() => {
	let url = `https://picsum.photos/${width.value}/${height.value}?random=${seed.value}`
	if (grayscale.value) url += '&grayscale'
	if (blur.value) url += '&blur'
	return url
})

function refresh() {
	seed.value = Date.now()
	error.value = false
	loading.value = true
	previewUrl.value = imageUrl.value
}

function copy() {
	navigator.clipboard.writeText(imageUrl.value)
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

.controls-bar {
	display: flex;
	gap: 1rem;
	align-items: flex-end;
	background: var(--bg-secondary);
	padding: 1.5rem;
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);
	margin-bottom: 2rem;
	flex-wrap: wrap;

	.input-group {
		flex: 1;
		min-width: 100px;
		label {
			display: block;
			margin-bottom: 0.5rem;
			font-size: 0.8rem;
			font-weight: 600;
		}
		input {
			width: 100%;
			padding: 0.75rem;
			border-radius: 6px;
			border: 1px solid var(--border);
			background: var(--bg-tertiary);
			color: var(--text-primary);
		}
	}

	.checkbox-group {
		input[type=checkbox] { width: 18px; height: 18px; flex-shrink: 0; margin: 0; padding: 0; }
		display: flex;
		flex-direction: column;
		gap: 0.5rem;
		label {
			font-size: 0.9rem;
			cursor: pointer;
			display: flex;
			align-items: center;
			gap: 0.5rem;
		}
	}
}

.preview-area {
	display: flex;
	justify-content: center;
	align-items: center;
	background: var(--bg-tertiary);
	min-height: 300px;
	border-radius: var(--radius-lg);
	margin-bottom: 2rem;
	overflow: hidden;

	img {
		max-width: 100%;
		height: auto;
		display: block;
	}
	.loading {
		color: var(--text-secondary);
	}
}

.url-box {
	background: var(--bg-secondary);
	padding: 1.5rem;
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);

	label {
		display: block;
		margin-bottom: 0.5rem;
		font-weight: 600;
	}
	.copy-row {
		display: flex;
		gap: 0.5rem;
		input {
			flex: 1;
			padding: 0.75rem;
			border-radius: 6px;
			border: 1px solid var(--border);
			background: var(--bg-tertiary);
			color: var(--text-primary);
			font-family: monospace;
		}
		.btn-copy {
			padding: 0 1.5rem;
			background: var(--accent);
			color: var(--on-accent);
			border: none;
			border-radius: 6px;
			cursor: pointer;
		}
	}
}

@media (max-width: $mobile) {
	.copy-row {
		flex-direction: column;

		.btn-copy {
			width: 100%;
			padding: 0.75rem;
		}
	}
}
</style>
