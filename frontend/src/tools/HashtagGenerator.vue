<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>#️⃣ Hashtag Generator</h1>
			<p>Generate relevant hashtags for social media</p>
		</header>

		<div class="tool-content">
			<div class="input-group">
				<input
					v-model="keyword"
					placeholder="Enter a keyword (e.g. travel, food, tech)"
					@keyup.enter="generate"
				/>
				<button @click="generate" class="btn">Generate</button>
			</div>

			<div v-if="tags.length" class="results-section">
				<div class="tags-header">
					<h3>{{ tags.length }} Hashtags</h3>
					<div class="actions">
						<button @click="copyAll" class="btn-sm btn-outline">
							{{ copied ? 'Copied!' : 'Copy All' }}
						</button>
						<button @click="shuffle" class="btn-sm btn-ghost">Shuffle</button>
					</div>
				</div>

				<div class="tags-cloud">
					<span
						v-for="tag in tags"
						:key="tag"
						class="tag"
						@click="copyTag(tag)"
					>
						{{ tag }}
					</span>
				</div>
			</div>

			<div class="info-box" v-if="!tags.length">
				<h3>Pro Tip</h3>
				<p>
					Use specific keywords for better results. Instead of just "food", try
					"vegan food" or "italian food".
				</p>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { ref } from 'vue'

const keyword = ref('')
const tags = ref([])
const copied = ref(false)

// Simple client-side database
const db = {
	travel: [
		'#travel',
		'#wanderlust',
		'#travelgram',
		'#vacation',
		'#instatravel',
		'#adventure',
		'#holiday',
		'#trip',
		'#explore',
		'#traveling',
		'#tourism',
		'#travelphotography',
		'#nature',
		'#beach',
		'#sunset',
	],
	food: [
		'#food',
		'#foodie',
		'#instafood',
		'#foodporn',
		'#yummy',
		'#delicious',
		'#dinner',
		'#breakfast',
		'#lunch',
		'#homemade',
		'#cooking',
		'#foodphotography',
		'#healthy',
		'#vegan',
		'#tasty',
	],
	fitness: [
		'#fitness',
		'#gym',
		'#workout',
		'#fit',
		'#motivation',
		'#bodybuilding',
		'#healthy',
		'#fitfam',
		'#training',
		'#health',
		'#lifestyle',
		'#sport',
		'#crossfit',
		'#gymlife',
		'#muscle',
	],
	tech: [
		'#tech',
		'#technology',
		'#coding',
		'#developer',
		'#programming',
		'#software',
		'#ai',
		'#innovation',
		'#gadgets',
		'#computer',
		'#webdesign',
		'#code',
		'#startup',
		'#engineer',
		'#electronics',
	],
	art: [
		'#art',
		'#artist',
		'#drawing',
		'#painting',
		'#illustration',
		'#sketch',
		'#digitalart',
		'#artwork',
		'#creative',
		'#design',
		'#instaart',
		'#arte',
		'#artistsoninstagram',
		'#photography',
		'#color',
	],
	love: [
		'#love',
		'#instagood',
		'#photooftheday',
		'#beautiful',
		'#happy',
		'#cute',
		'#tbt',
		'#like4like',
		'#followme',
		'#picoftheday',
		'#follow',
		'#me',
		'#selfie',
		'#summer',
		'#art',
	],
}

function generate() {
	if (!keyword.value) return

	const key = keyword.value.toLowerCase().trim()

	// Check exact match
	if (db[key]) {
		tags.value = [...db[key]]
	} else {
		// Fallback generation logic
		tags.value = [
			`#${key}`,
			`#${key}life`,
			`#${key}gram`,
			`#ilove${key}`,
			`#${key}daily`,
			`#${key}lover`,
			`#${key}style`,
			`#${key}time`,
			`#${key}day`,
			`#best${key}`,
			`#top${key}`,
			`#${key}world`,
		]
	}
}

function shuffle() {
	tags.value = tags.value.sort(() => Math.random() - 0.5)
}

function copyAll() {
	navigator.clipboard.writeText(tags.value.join(' '))
	copied.value = true
	setTimeout(() => (copied.value = false), 2000)
}

function copyTag(tag) {
	navigator.clipboard.writeText(tag)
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

.input-group {
	display: flex;
	gap: 0.5rem;
	margin-bottom: 2rem;
	input {
		flex: 1;
		padding: 1rem;
		border-radius: var(--radius-md);
		border: 1px solid var(--border);
		background: var(--bg-secondary);
		color: var(--text-primary);
		font-size: 1.1rem;
	}
	.btn {
		padding: 0 2rem;
		font-size: 1.1rem;
	}
}

.tags-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 1rem;
	h3 {
		font-size: 1.1rem;
		margin: 0;
	}
	.actions {
		display: flex;
		gap: 0.5rem;
	}
}

.tags-cloud {
	background: var(--bg-secondary);
	padding: 1.5rem;
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);
	display: flex;
	flex-wrap: wrap;
	gap: 0.75rem;

	.tag {
		background: var(--bg-tertiary);
		color: var(--accent);
		padding: 0.5rem 1rem;
		border-radius: 20px;
		font-size: 0.95rem;
		cursor: pointer;
		transition: 0.2s;
		border: 1px solid transparent;

		&:hover {
			background: var(--accent);
			color: var(--on-accent);
			transform: translateY(-2px);
		}

		&:active {
			transform: scale(0.95);
		}
	}
}

.info-box {
	background: var(--bg-tertiary);
	padding: 1.5rem;
	border-radius: var(--radius-md);
	text-align: center;
}

@media (max-width: $mobile) {
	.input-group {
		flex-direction: column;

		.btn {
			width: 100%;
		}
	}
}
</style>
