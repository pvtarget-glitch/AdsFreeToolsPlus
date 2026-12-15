<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>📸 Instagram Bio Generator</h1>
			<p>Make your profile stand out with custom fonts</p>
		</header>

		<div class="tool-content">
			<div class="input-area">
				<textarea
					v-model="text"
					placeholder="Type your bio here..."
					maxlength="150"
				></textarea>
				<small class="style-note">Styles apply to Latin letters and, where available, digits. Cyrillic stays unchanged.</small>
				<div class="char-count">{{ text.length }}/150</div>
			</div>

			<div class="fonts-list">
				<div
					v-for="(transform, name) in fonts"
					:key="name"
					class="font-card"
					@click="copy(transform(text))"
				>
					<div class="font-header">
						<span class="font-name">{{ name }}</span>
						<span class="copy-hint" v-if="copied === transform(text)"
							>Copied!</span
						>
					</div>
					<div class="font-preview">
						{{ transform(text) || 'Preview text' }}
					</div>
				</div>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { fonts } from '@/utils/unicode.js'
import { ref } from 'vue'

const text = ref('Hello World ✨')
const copied = ref(null)

function copy(text) {
	navigator.clipboard.writeText(text)
	copied.value = text
	setTimeout(() => (copied.value = null), 1500)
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

.input-area {
	margin-bottom: 2rem;
	textarea {
		width: 100%;
		height: 100px;
		padding: 1rem;
		font-size: 1.1rem;
		border-radius: var(--radius-md);
		border: 1px solid var(--border);
		background: var(--bg-secondary);
		color: var(--text-primary);
		&:focus {
			outline: none;
			border-color: var(--accent);
		}
	}
	.style-note { color: var(--text-secondary); }
	.char-count {
		text-align: right;
		font-size: 0.8rem;
		color: var(--text-tertiary);
		margin-top: 0.5rem;
	}
}

.fonts-list {
	display: grid;
	gap: 1rem;
}

.font-card {
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	padding: 1rem;
	cursor: pointer;
	transition: 0.2s;

	&:hover {
		border-color: var(--accent);
		transform: translateY(-2px);
		box-shadow: 0 4px 12px rgba(0, 0, 0, 0.05);
	}
}

.font-header {
	display: flex;
	justify-content: space-between;
	margin-bottom: 0.5rem;
	.font-name {
		font-size: 0.8rem;
		color: var(--text-tertiary);
		text-transform: uppercase;
		letter-spacing: 1px;
	}
	.copy-hint {
		color: var(--success);
		font-weight: 600;
		font-size: 0.8rem;
	}
}

.font-preview {
	font-size: 1.2rem;
	color: var(--text-primary);
	word-break: break-all;
}
</style>
