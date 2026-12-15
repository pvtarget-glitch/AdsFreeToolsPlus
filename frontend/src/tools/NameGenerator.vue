<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>👤 Random Name Generator</h1>
			<p>Generate realistic names for characters or testing</p>
		</header>

		<div class="tool-content">
			<div class="generator-box">
				<div class="name-display" :class="{ pop: animating }">
					{{ fullName || 'Click Generate' }}
				</div>

				<div class="controls">
					<div class="options">
						<label
							><input type="radio" v-model="gender" value="all" /> All</label
						>
						<label
							><input type="radio" v-model="gender" value="male" /> Male</label
						>
						<label
							><input type="radio" v-model="gender" value="female" />
							Female</label
						>
					</div>

					<button @click="generate" class="btn btn-lg">Generate Name</button>
				</div>
			</div>

			<div class="history-list" v-if="history.length">
				<h3>History</h3>
				<div class="list">
					<div v-for="(name, i) in history" :key="i" class="list-item">
						{{ name }}
						<button @click="copy(name)" class="btn-icon">📋</button>
					</div>
				</div>
				<button @click="history = []" class="btn-link">Clear</button>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { ref } from 'vue'

const fullName = ref('')
const gender = ref('all')
const history = ref([])
const animating = ref(false)

const maleFirst = [
	'James',
	'John',
	'Robert',
	'Michael',
	'William',
	'David',
	'Richard',
	'Joseph',
	'Thomas',
	'Charles',
	'Christopher',
	'Daniel',
	'Matthew',
	'Anthony',
	'Donald',
	'Mark',
	'Paul',
	'Steven',
	'Andrew',
	'Kenneth',
]
const femaleFirst = [
	'Mary',
	'Patricia',
	'Jennifer',
	'Linda',
	'Elizabeth',
	'Barbara',
	'Susan',
	'Jessica',
	'Sarah',
	'Karen',
	'Nancy',
	'Lisa',
	'Margaret',
	'Betty',
	'Sandra',
	'Ashley',
	'Dorothy',
	'Kimberly',
	'Emily',
	'Donna',
]
const lastNames = [
	'Smith',
	'Johnson',
	'Williams',
	'Brown',
	'Jones',
	'Garcia',
	'Miller',
	'Davis',
	'Rodriguez',
	'Martinez',
	'Hernandez',
	'Lopez',
	'Gonzalez',
	'Wilson',
	'Anderson',
	'Thomas',
	'Taylor',
	'Moore',
	'Jackson',
	'Martin',
]

function generate() {
	animating.value = true
	setTimeout(() => (animating.value = false), 200)

	let firstList = []
	if (gender.value === 'all') firstList = [...maleFirst, ...femaleFirst]
	else if (gender.value === 'male') firstList = maleFirst
	else firstList = femaleFirst

	const first = firstList[Math.floor(Math.random() * firstList.length)]
	const last = lastNames[Math.floor(Math.random() * lastNames.length)]

	fullName.value = `${first} ${last}`
	history.value.unshift(fullName.value)
	if (history.value.length > 10) history.value.pop()
}

function copy(text) {
	navigator.clipboard.writeText(text)
}
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 600px;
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

.generator-box {
	background: var(--bg-secondary);
	border: 1px solid var(--border);
	border-radius: var(--radius-lg);
	padding: 3rem 2rem;
	text-align: center;
	margin-bottom: 2rem;
}

.name-display {
	font-size: 3rem;
	font-weight: 800;
	color: var(--accent);
	margin-bottom: 2rem;
	min-height: 80px;
	transition: transform 0.1s;
	&.pop {
		transform: scale(1.1);
	}
}

.controls {
	.options {
		display: flex;
		justify-content: center;
		gap: 1.5rem;
		margin-bottom: 1.5rem;
		label {
			cursor: pointer;
			display: flex;
			align-items: center;
			gap: 0.5rem;
			font-weight: 500;
		}
	}

	.btn-lg {
		width: 100%;
		padding: 1rem;
		font-size: 1.2rem;
		border-radius: 12px;
	}
}

.history-list {
	text-align: center;
	h3 {
		font-size: 1rem;
		color: var(--text-secondary);
		margin-bottom: 1rem;
	}
	.list {
		display: grid;
		gap: 0.5rem;
		margin-bottom: 1rem;
	}
	.list-item {
		background: var(--bg-tertiary);
		padding: 0.75rem;
		border-radius: 8px;
		display: flex;
		justify-content: space-between;
		align-items: center;
		font-weight: 500;
	}
	.btn-icon {
		background: none;
		border: none;
		cursor: pointer;
		opacity: 0.6;
		&:hover {
			opacity: 1;
		}
	}
	.btn-link {
		background: none;
		border: none;
		color: var(--text-tertiary);
		cursor: pointer;
		text-decoration: underline;
	}
}
</style>
