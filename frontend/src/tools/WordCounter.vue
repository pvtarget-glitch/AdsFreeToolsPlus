<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link">
				<span>←</span> Back to tools
			</router-link>
			<h1>📊 Word Counter</h1>
			<p>Analyze text: words, characters, sentences, reading time</p>
		</header>

		<div class="tool-content">
			<div class="stats-grid">
				<div class="stat-card">
					<div class="stat-value">{{ stats.words }}</div>
					<div class="stat-label">Words</div>
				</div>
				<div class="stat-card">
					<div class="stat-value">{{ stats.characters }}</div>
					<div class="stat-label">Characters</div>
				</div>
				<div class="stat-card">
					<div class="stat-value">{{ stats.charactersNoSpaces }}</div>
					<div class="stat-label">Chars (no spaces)</div>
				</div>
				<div class="stat-card">
					<div class="stat-value">{{ stats.sentences }}</div>
					<div class="stat-label">Sentences</div>
				</div>
				<div class="stat-card">
					<div class="stat-value">{{ stats.paragraphs }}</div>
					<div class="stat-label">Paragraphs</div>
				</div>
				<div class="stat-card">
					<div class="stat-value">{{ stats.readingTime }}</div>
					<div class="stat-label">Reading time</div>
				</div>
			</div>

			<div class="input-section">
				<label for="text">Your Text</label>
				<textarea
					id="text"
					v-model="text"
					placeholder="Start typing or paste your text here..."
					@input="analyze"
				></textarea>
			</div>

			<div v-if="text" class="details-section">
				<h3>📈 Detailed Analysis</h3>

				<div class="details-grid">
					<div class="detail-card">
						<h4>📖 Readability</h4>
						<div class="detail-item">
							<span>Avg. word length:</span>
							<strong>{{ stats.avgWordLength }} chars</strong>
						</div>
						<div class="detail-item">
							<span>Avg. sentence length:</span>
							<strong>{{ stats.avgSentenceLength }} words</strong>
						</div>
						<div class="detail-item">
							<span>Speaking time:</span>
							<strong>{{ stats.speakingTime }}</strong>
						</div>
					</div>

					<div class="detail-card">
						<h4>🔤 Top Words</h4>
						<div class="word-list">
							<div
								v-for="(word, index) in topWords"
								:key="index"
								class="word-item"
							>
								<span class="word">{{ word.word }}</span>
								<span class="count">{{ word.count }}×</span>
							</div>
						</div>
					</div>

					<div class="detail-card">
						<h4>📝 Character Breakdown</h4>
						<div class="detail-item">
							<span>Letters:</span>
							<strong>{{ stats.letters }}</strong>
						</div>
						<div class="detail-item">
							<span>Digits:</span>
							<strong>{{ stats.digits }}</strong>
						</div>
						<div class="detail-item">
							<span>Spaces:</span>
							<strong>{{ stats.spaces }}</strong>
						</div>
						<div class="detail-item">
							<span>Punctuation:</span>
							<strong>{{ stats.punctuation }}</strong>
						</div>
					</div>
				</div>
			</div>

			<div v-if="text" class="actions">
				<button @click="copyStats" class="btn btn-outline">
					{{ copied ? '✓ Copied Stats' : '📋 Copy Stats' }}
				</button>
				<button @click="clear" class="btn btn-ghost">Clear</button>
			</div>

			<div v-if="copied" class="message success">
				✓ Statistics copied to clipboard
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>All analysis happens locally. Your text never leaves your
					browser.</span
				>
			</div>
		</div>

		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { reactive, ref } from 'vue'

const text = ref('')
const copied = ref(false)

const stats = reactive({
	words: 0,
	characters: 0,
	charactersNoSpaces: 0,
	sentences: 0,
	paragraphs: 0,
	readingTime: '0 min',
	speakingTime: '0 min',
	avgWordLength: 0,
	avgSentenceLength: 0,
	letters: 0,
	digits: 0,
	spaces: 0,
	punctuation: 0,
})

const topWords = ref([])

function analyze() {
	const t = text.value

	// Basic counts
	stats.characters = t.length
	stats.charactersNoSpaces = t.replace(/\s/g, '').length

	// Words
	const words = t
		.trim()
		.split(/\s+/)
		.filter(w => w.length > 0)
	stats.words = t.trim() ? words.length : 0

	// Sentences (split by . ! ?)
	const sentences = t.split(/[.!?]+/).filter(s => s.trim().length > 0)
	stats.sentences = sentences.length

	// Paragraphs (split by double newline or single newline with content)
	const paragraphs = t.split(/\n\s*\n/).filter(p => p.trim().length > 0)
	stats.paragraphs = paragraphs.length || (t.trim() ? 1 : 0)

	// Reading time (200 wpm average)
	const readingMinutes = stats.words / 200
	stats.readingTime = formatTime(readingMinutes)

	// Speaking time (150 wpm average)
	const speakingMinutes = stats.words / 150
	stats.speakingTime = formatTime(speakingMinutes)

	// Average word length
	if (stats.words > 0) {
		const totalChars = words.reduce((sum, w) => sum + w.length, 0)
		stats.avgWordLength = (totalChars / stats.words).toFixed(1)
	} else {
		stats.avgWordLength = 0
	}

	// Average sentence length
	if (stats.sentences > 0) {
		stats.avgSentenceLength = Math.round(stats.words / stats.sentences)
	} else {
		stats.avgSentenceLength = 0
	}

	// Character breakdown
	stats.letters = (t.match(/[a-zA-Zа-яА-ЯёЁ]/g) || []).length
	stats.digits = (t.match(/\d/g) || []).length
	stats.spaces = (t.match(/\s/g) || []).length
	stats.punctuation = (t.match(/[.,!?;:'"()\-–—]/g) || []).length

	// Top words
	const wordCounts = {}
	words.forEach(word => {
		const normalized = word.toLowerCase().replace(/[^a-zA-Zа-яА-ЯёЁ]/g, '')
		if (normalized.length > 2) {
			wordCounts[normalized] = (wordCounts[normalized] || 0) + 1
		}
	})

	topWords.value = Object.entries(wordCounts)
		.sort((a, b) => b[1] - a[1])
		.slice(0, 5)
		.map(([word, count]) => ({ word, count }))
}

function formatTime(minutes) {
	if (minutes < 1) {
		const seconds = Math.round(minutes * 60)
		return `${seconds} sec`
	} else if (minutes < 60) {
		return `${Math.round(minutes)} min`
	} else {
		const hours = Math.floor(minutes / 60)
		const mins = Math.round(minutes % 60)
		return `${hours}h ${mins}m`
	}
}

async function copyStats() {
	const statsText = `
Word Count Statistics
=====================
Words: ${stats.words}
Characters: ${stats.characters}
Characters (no spaces): ${stats.charactersNoSpaces}
Sentences: ${stats.sentences}
Paragraphs: ${stats.paragraphs}
Reading time: ${stats.readingTime}
Speaking time: ${stats.speakingTime}
Avg. word length: ${stats.avgWordLength} chars
Avg. sentence length: ${stats.avgSentenceLength} words
`.trim()

	try {
		await navigator.clipboard.writeText(statsText)
		copied.value = true
		setTimeout(() => (copied.value = false), 2000)
	} catch {
	}
}

function clear() {
	text.value = ''
	analyze()
}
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

.stats-grid {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
	gap: 1rem;
	margin-bottom: 2rem;
}

.stat-card {
	padding: 1.25rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);
	text-align: center;
}

.stat-value {
	font-size: 1.75rem;
	font-weight: 700;
	color: var(--accent);
	line-height: 1;
	margin-bottom: 0.5rem;
}

.stat-label {
	font-size: 0.8125rem;
	color: var(--text-secondary);
}

.input-section {
	margin-bottom: 2rem;

	label {
		display: block;
		margin-bottom: 0.5rem;
	}

	textarea {
		min-height: 250px;
		font-size: 1rem;
		line-height: 1.8;
	}
}

.details-section {
	margin-bottom: 2rem;

	h3 {
		font-size: 1rem;
		margin-bottom: 1.25rem;
	}
}

.details-grid {
	display: grid;
	grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
	gap: 1rem;
}

.detail-card {
	padding: 1.25rem;
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-md);

	h4 {
		font-size: 0.9375rem;
		margin-bottom: 1rem;
		padding-bottom: 0.75rem;
		border-bottom: 1px solid var(--border);
	}
}

.detail-item {
	display: flex;
	justify-content: space-between;
	font-size: 0.875rem;
	margin-bottom: 0.5rem;

	span {
		color: var(--text-secondary);
	}

	strong {
		color: var(--text-primary);
	}

	&:last-child {
		margin-bottom: 0;
	}
}

.word-list {
	display: flex;
	flex-direction: column;
	gap: 0.5rem;
}

.word-item {
	display: flex;
	justify-content: space-between;
	align-items: center;
	padding: 0.5rem 0.75rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-sm);
	font-size: 0.875rem;

	.word {
		font-weight: 500;
	}

	.count {
		font-size: 0.75rem;
		color: var(--text-tertiary);
	}
}

.actions {
	display: flex;
	gap: 0.625rem;
	margin-bottom: 2rem;
	flex-wrap: wrap;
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
