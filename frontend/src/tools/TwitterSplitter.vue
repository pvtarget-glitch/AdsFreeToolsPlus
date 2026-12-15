<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🐦 Twitter Thread Splitter</h1>
			<p>Split long text into tweet-sized chunks</p>
		</header>

		<div class="tool-content">
			<div class="input-section">
				<label>Your Text</label>
				<textarea
					v-model="text"
					placeholder="Paste your long thread here..."
					spellcheck="false"
				></textarea>
				<div class="controls">
					<label
						><input type="checkbox" v-model="numbering" /> Add numbering
						(1/X)</label
					>
				</div>
			</div>

			<div class="tweets-list" v-if="text">
				<div class="list-header">
					<h3>{{ tweets.length }} Tweets</h3>
					<button @click="copyAll" class="btn-sm btn-outline">Copy All</button>
				</div>

				<div v-for="(tweet, i) in tweets" :key="i" class="tweet-card">
					<div class="tweet-meta">
						<span class="avatar">👤</span>
						<div class="user-info">
							<div class="name">You</div>
							<div class="handle">@yourhandle</div>
						</div>
						<div class="counter" :class="{ error: tweet.length > 280 }">
							{{ tweet.length }}/280
						</div>
					</div>
					<div class="tweet-body">{{ tweet }}</div>
					<div class="tweet-actions">
						<button @click="copy(tweet, i)" class="btn-icon">
							{{ copiedIndex === i ? '✓ Copied' : '📋 Copy' }}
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
import { graphemes } from '@/utils/unicode.js'
import { computed, ref } from 'vue'

const text = ref('')
const numbering = ref(true)
const copiedIndex = ref(-1)

const tweets = computed(() => {
	if (!text.value) return []

	// Split by paragraphs first
	const paragraphs = text.value.split('\n').filter(p => p.trim())
	const chunks = []
	let currentChunk = ''

	const limit = numbering.value ? 270 : 280 // Reserve space for " (1/5)"

	const flush = () => {
		if (currentChunk.trim()) chunks.push(currentChunk.trim())
		currentChunk = ''
	}
	const append = (piece, separator) => {
		if (!piece) return
		if (currentChunk.length + separator.length + piece.length > limit) flush()
		if (piece.length <= limit) {
			currentChunk += (currentChunk ? separator : '') + piece
			return
		}
		// Split oversized words only at grapheme boundaries, never mid-emoji.
		for (const cluster of graphemes(piece)) {
			if (currentChunk.length + cluster.length > limit) flush()
			currentChunk += cluster
		}
	}

	for (const para of paragraphs) {
		if (para.length <= limit) append(para, '\n\n')
		else {
			flush()
			for (const word of para.split(/\s+/)) append(word, ' ')
		}
	}
	flush()

	return chunks.map((t, i) =>
		numbering.value ? `${t} (${i + 1}/${chunks.length})` : t,
	)
})

function copy(text, index) {
	navigator.clipboard.writeText(text)
	copiedIndex.value = index
	setTimeout(() => (copiedIndex.value = -1), 1500)
}

function copyAll() {
	navigator.clipboard.writeText(tweets.value.join('\n\n---\n\n'))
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

.input-section {
	margin-bottom: 2rem;
	label {
		font-weight: 600;
		display: block;
		margin-bottom: 0.5rem;
	}
	textarea {
		width: 100%;
		height: 150px;
		padding: 1rem;
		background: var(--bg-secondary);
		border: 1px solid var(--border);
		border-radius: var(--radius-md);
		color: var(--text-primary);
		font-size: 1rem;
		line-height: 1.5;
		resize: vertical;
	}
	.controls {
		margin-top: 0.75rem;

		label {
			display: flex; /* Включаем Flexbox */
			align-items: center; /* Выравниваем по вертикали */
			gap: 0.5rem; /* Отступ между чекбоксом и текстом */
			cursor: pointer; /* Курсор-рука при наведении */
			font-weight: 500;
			color: var(--text-secondary);

			input[type='checkbox'] {
				width: 1.2em; /* Чуть больше стандартного */
				height: 1.2em;
				margin: 0; /* Убираем дефолтные отступы */
				cursor: pointer;
			}
		}
	}
}

.list-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 1rem;
}

.tweet-card {
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: 12px;
	padding: 1rem;
	margin-bottom: 1rem;

	.tweet-meta {
		display: flex;
		align-items: center;
		gap: 0.75rem;
		margin-bottom: 0.75rem;

		.avatar {
			width: 40px;
			height: 40px;
			background: var(--bg-tertiary);
			border-radius: 50%;
			display: flex;
			align-items: center;
			justify-content: center;
			font-size: 1.2rem;
		}
		.user-info {
			flex: 1;
			.name {
				font-weight: 700;
				font-size: 0.95rem;
				color: var(--text-primary);
			}
			.handle {
				font-size: 0.9rem;
				color: var(--text-secondary);
			}
		}
		.counter {
			font-size: 0.8rem;
			color: var(--text-secondary);
			&.error {
				color: var(--error);
			}
		}
	}

	.tweet-body {
		font-size: 1.1rem;
		line-height: 1.4;
		color: var(--text-primary);
		white-space: pre-wrap;
		margin-bottom: 1rem;
		white-space: pre-wrap; /* Сохраняет переносы строк */
		word-wrap: break-word; /* Переносит длинные слова */
		overflow-wrap: break-word; /* Современный аналог */
		word-break: break-word; /* Жесткий перенос для очень длинных слов */
	}

	.tweet-actions {
		border-top: 1px solid var(--border);
		padding-top: 0.75rem;
		display: flex;
		justify-content: flex-end;

		.btn-icon {
			color: var(--accent);
			background: none;
			border: none;
			font-weight: 600;
			cursor: pointer;
			font-size: 0.9rem;
			&:hover {
				text-decoration: underline;
			}
		}
	}
}
</style>
