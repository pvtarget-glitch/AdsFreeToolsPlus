<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>⏱️ Stopwatch</h1>
			<p>Simple timer with laps</p>
		</header>

		<div class="tool-content">
			<div class="timer-display">
				<span class="time">{{ formatTime(time) }}</span>
				<span class="ms">.{{ formatMs(time) }}</span>
			</div>

			<div class="controls">
				<button v-if="!isRunning" @click="start" class="btn btn-start">
					Start
				</button>
				<button v-else @click="stop" class="btn btn-stop">Stop</button>

				<button @click="lap" :disabled="!isRunning" class="btn btn-outline">
					Lap
				</button>
				<button @click="reset" class="btn btn-ghost">Reset</button>
			</div>

			<div class="laps-list" v-if="laps.length">
				<div v-for="(lapTime, index) in laps" :key="index" class="lap-item">
					<span class="lap-num">Lap {{ laps.length - index }}</span>
					<span class="lap-time"
						>{{ formatTime(lapTime) }}.{{ formatMs(lapTime) }}</span
					>
				</div>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { onUnmounted, ref } from 'vue'

const time = ref(0)
const isRunning = ref(false)
const laps = ref([])
let timerInterval = null
let startTime = 0
let elapsedTime = 0

function start() {
	if (isRunning.value) return
	isRunning.value = true
	startTime = Date.now() - elapsedTime
	timerInterval = requestAnimationFrame(updateTimer)
}

function updateTimer() {
	if (!isRunning.value) return
	time.value = Date.now() - startTime
	timerInterval = requestAnimationFrame(updateTimer)
}

function stop() {
	isRunning.value = false
	elapsedTime = time.value
	cancelAnimationFrame(timerInterval)
}

function reset() {
	stop()
	time.value = 0
	elapsedTime = 0
	laps.value = []
}

function lap() {
	laps.value.unshift(time.value)
}

function formatTime(ms) {
	const totalSeconds = Math.floor(ms / 1000)
	const minutes = Math.floor(totalSeconds / 60)
	const seconds = totalSeconds % 60
	return `${minutes.toString().padStart(2, '0')}:${seconds.toString().padStart(2, '0')}`
}

function formatMs(ms) {
	return Math.floor((ms % 1000) / 10)
		.toString()
		.padStart(2, '0')
}

onUnmounted(() => {
	cancelAnimationFrame(timerInterval)
})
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

.timer-display {
	text-align: center;
	font-family: 'JetBrains Mono', monospace;
	margin-bottom: 3rem;

	.time {
		font-size: 5rem;
		font-weight: 700;
		color: var(--text-primary);
	}
	.ms {
		font-size: 3rem;
		color: var(--text-tertiary);
	}

	@media (max-width: 600px) {
		.time {
			font-size: 3.5rem;
		}
		.ms {
			font-size: 2rem;
		}
	}
}

.controls {
	display: flex;
	justify-content: center;
	gap: 1rem;
	margin-bottom: 3rem;

	.btn {
		min-width: 100px;
	}

	/* ИСПРАВЛЕНИЕ: Используем CSS filter вместо Sass darken */
	.btn-start {
		background: #047857;
		color: #ffffff;
		border: none;
		transition: filter 0.2s;
		&:hover {
			filter: brightness(0.9);
		}
	}

	.btn-stop {
		background: #b91c1c;
		color: #ffffff;
		border: none;
		transition: filter 0.2s;
		&:hover {
			filter: brightness(0.9);
		}
	}
}

.laps-list {
	background: var(--bg-secondary);
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);
	overflow: hidden;
	max-height: 300px;
	overflow-y: auto;

	.lap-item {
		display: flex;
		justify-content: space-between;
		padding: 1rem 1.5rem;
		border-bottom: 1px solid var(--border);
		font-family: monospace;
		font-size: 1.1rem;

		&:last-child {
			border-bottom: none;
		}
		.lap-num {
			color: var(--text-secondary);
		}
		.lap-time {
			color: var(--text-primary);
			font-weight: 600;
		}
	}
}
</style>
