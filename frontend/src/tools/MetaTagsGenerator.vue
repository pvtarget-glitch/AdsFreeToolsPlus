<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🏷️ Meta Tags Generator</h1>
			<p>Create SEO-friendly meta tags for your website</p>
		</header>

		<div class="tool-content">
			<div class="split-view">
				<div class="form-section">
					<h3>Basic Information</h3>
					<div class="form-group">
						<label>Page Title</label>
						<input
							v-model="title"
							placeholder="My Awesome Website"
							maxlength="60"
						/>
						<span class="count" :class="{ warn: title.length > 60 }"
							>{{ title.length }}/60</span
						>
					</div>

					<div class="form-group">
						<label>Description</label>
						<textarea
							v-model="description"
							placeholder="A brief description of your page content..."
							maxlength="160"
						></textarea>
						<span class="count" :class="{ warn: description.length > 160 }"
							>{{ description.length }}/160</span
						>
					</div>

					<div class="form-group">
						<label>Page URL</label>
						<input v-model="url" placeholder="https://example.com" />
					</div>

					<div class="form-group">
						<label>Image URL (OG Image)</label>
						<input
							v-model="image"
							placeholder="https://example.com/og-image.jpg"
						/>
					</div>
				</div>

				<div class="preview-section">
					<h3>Google Search Preview</h3>
					<div class="google-preview">
						<div class="g-url">{{ url || 'example.com' }}</div>
						<div class="g-title">{{ title || 'Page Title' }}</div>
						<div class="g-desc">
							{{ description || 'Page description goes here...' }}
						</div>
					</div>

					<h3>Facebook Preview</h3>
					<div class="fb-preview">
						<div
							class="fb-image"
							:style="{ backgroundImage: image ? `url(${image})` : '' }"
						></div>
						<div class="fb-content">
							<div class="fb-url">
								{{ (url || 'example.com').toUpperCase() }}
							</div>
							<div class="fb-title">{{ title || 'Page Title' }}</div>
							<div class="fb-desc">
								{{ description || 'Page description...' }}
							</div>
						</div>
					</div>
				</div>
			</div>

			<div class="code-section">
				<div class="code-header">
					<h3>Generated HTML</h3>
					<button @click="copyCode" class="btn-copy">
						{{ copied ? 'Copied!' : 'Copy Code' }}
					</button>
				</div>
				<pre class="code-block">{{ generatedCode }}</pre>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { computed, ref } from 'vue'

const title = ref('')
const description = ref('')
const url = ref('')
const image = ref('')
const copied = ref(false)

const generatedCode = computed(() => {
	return `<!-- Primary Meta Tags -->
<title>${title.value}</title>
<meta name="title" content="${title.value}">
<meta name="description" content="${description.value}">

<!-- Open Graph / Facebook -->
<meta property="og:type" content="website">
<meta property="og:url" content="${url.value}">
<meta property="og:title" content="${title.value}">
<meta property="og:description" content="${description.value}">
<meta property="og:image" content="${image.value}">

<!-- Twitter -->
<meta property="twitter:card" content="summary_large_image">
<meta property="twitter:url" content="${url.value}">
<meta property="twitter:title" content="${title.value}">
<meta property="twitter:description" content="${description.value}">
<meta property="twitter:image" content="${image.value}">`
})

function copyCode() {
	navigator.clipboard.writeText(generatedCode.value)
	copied.value = true
	setTimeout(() => (copied.value = false), 2000)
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

.split-view {
	display: grid;
	grid-template-columns: 1fr 1fr;
	gap: 2rem;
	margin-bottom: 2rem;

	@media (max-width: 768px) {
		grid-template-columns: 1fr;
	}
}

.form-section,
.preview-section {
	h3 {
		margin-bottom: 1rem;
		font-size: 1rem;
		padding-bottom: 0.5rem;
		border-bottom: 1px solid var(--border);
	}
}

.form-group {
	margin-bottom: 1.5rem;
	label {
		display: block;
		margin-bottom: 0.5rem;
		font-weight: 500;
		font-size: 0.9rem;
	}
	input,
	textarea {
		width: 100%;
		padding: 0.75rem;
		border-radius: var(--radius-md);
		border: 1px solid var(--border);
		background: var(--bg-secondary);
		color: var(--text-primary);
	}
	textarea {
		height: 100px;
		resize: vertical;
	}
	.count {
		display: block;
		text-align: right;
		font-size: 0.8rem;
		color: var(--text-tertiary);
		margin-top: 0.25rem;
		&.warn {
			color: var(--warning);
		}
	}
}

// Google Preview
.google-preview {
	background: white;
	padding: 1rem;
	border-radius: 8px;
	border: 1px solid #dfe1e5;
	margin-bottom: 2rem;
	color: #4d5156;

	.g-url {
		color: #202124;
		font-size: 14px;
		margin-bottom: 4px;
	}
	.g-title {
		color: #1a0dab;
		font-size: 20px;
		margin-bottom: 4px;
		line-height: 1.3;
		cursor: pointer;
		&:hover {
			text-decoration: underline;
		}
	}
	.g-desc {
		color: #4d5156;
		font-size: 14px;
		line-height: 1.58;
	}
}

// Facebook Preview
.fb-preview {
	background: #f0f2f5;
	border: 1px solid #ddd;
	border-radius: 8px;
	overflow: hidden;
	max-width: 500px;

	.fb-image {
		height: 200px;
		background-color: #ddd;
		background-size: cover;
		background-position: center;
	}
	.fb-content {
		padding: 10px 12px;
		background: #f2f3f5;
		border-top: 1px solid #ddd;
	}
	.fb-url {
		text-transform: uppercase;
		color: #606770;
		font-size: 12px;
		margin-bottom: 4px;
	}
	.fb-title {
		color: #1d2129;
		font-size: 16px;
		font-weight: 600;
		margin-bottom: 4px;
		font-family: Helvetica, Arial, sans-serif;
	}
	.fb-desc {
		color: #606770;
		font-size: 14px;
		line-height: 20px;
		max-height: 40px;
		overflow: hidden;
		font-family: Helvetica, Arial, sans-serif;
	}
}

.code-section {
	.code-header {
		display: flex;
		justify-content: space-between;
		align-items: center;
		margin-bottom: 0.5rem;
	}
	.code-block {
		background: var(--bg-secondary);
		padding: 1.5rem;
		border-radius: var(--radius-md);
		border: 1px solid var(--border);
		overflow-x: auto;
		color: var(--text-primary);
		font-family: monospace;
		font-size: 0.9rem;
		line-height: 1.5;
	}
	.btn-copy {
		background: var(--bg-tertiary);
		color: var(--text-primary);
		border: 1px solid var(--border);
		padding: 0.5rem 1rem;
		border-radius: 4px;
		cursor: pointer;
		&:hover {
			background: var(--accent);
			color: var(--on-accent);
			border-color: var(--accent);
		}
	}
}
</style>
