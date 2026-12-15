<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>📹 Screen Recorder</h1>
			<p>Record your screen, window, or browser tab instantly</p>
		</header>

		<div class="tool-content">
			<div v-if="!isRecording && !recordedUrl" class="start-section">
				<button @click="startRecording" class="btn btn-lg btn-record">
					<span class="icon">🔴</span> Start Recording
				</button>
				<p class="hint">No installation required. Works in your browser.</p>
			</div>

			<div v-if="isRecording" class="recording-section">
				<div class="recording-indicator">
					<div class="red-dot"></div>
					<span>Recording... {{ formatTime(duration) }}</span>
				</div>
				<button @click="stopRecording" class="btn btn-stop">
					⏹ Stop Recording
				</button>
			</div>

			<div v-if="recordedUrl" class="result-section">
				<h3>🎬 Recording Preview</h3>
				<video :src="recordedUrl" controls class="preview-video"></video>

				<div class="actions">
					<a :href="recordedUrl" :download="fileName" class="btn btn-download"
						>💾 Download Video</a
					>
					<button @click="reset" class="btn btn-outline">Record New</button>
				</div>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>Recordings happen locally. Video data never leaves your
					computer.</span
				>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import { onUnmounted, ref } from 'vue'

const isRecording = ref(false)
const recordedUrl = ref(null)
const duration = ref(0)
const fileName = ref('')

let mediaRecorder = null
let recordedChunks = []
let timerInterval = null
let stream = null

async function startRecording() {
	try {
		stream = await navigator.mediaDevices.getDisplayMedia({
			video: { cursor: 'always' },
			audio: false, // Можно включить true для системного звука
		})

		mediaRecorder = new MediaRecorder(stream, {
			mimeType: 'video/webm;codecs=vp9',
		})
		recordedChunks = []

		mediaRecorder.ondataavailable = event => {
			if (event.data.size > 0) {
				recordedChunks.push(event.data)
			}
		}

		mediaRecorder.onstop = () => {
			const blob = new Blob(recordedChunks, { type: 'video/webm' })
			recordedUrl.value = URL.createObjectURL(blob)
			fileName.value = `screen-recording-${new Date().toISOString().slice(0, 19)}.webm`
			stopTimer()

			// Stop all tracks to release camera/screen icon
			stream.getTracks().forEach(track => track.stop())
		}

		// Handle user clicking "Stop sharing" browser UI
		stream.getVideoTracks()[0].onended = () => {
			if (isRecording.value) stopRecording()
		}

		mediaRecorder.start()
		isRecording.value = true
		startTimer()
	} catch {}
}

function stopRecording() {
	if (mediaRecorder && mediaRecorder.state !== 'inactive') {
		mediaRecorder.stop()
		isRecording.value = false
	}
}

function startTimer() {
	duration.value = 0
	timerInterval = setInterval(() => {
		duration.value++
	}, 1000)
}

function stopTimer() {
	clearInterval(timerInterval)
}

function reset() {
	if (recordedUrl.value) URL.revokeObjectURL(recordedUrl.value)
	recordedUrl.value = null
	isRecording.value = false
	duration.value = 0
}

function formatTime(sec) {
	const m = Math.floor(sec / 60)
		.toString()
		.padStart(2, '0')
	const s = (sec % 60).toString().padStart(2, '0')
	return `${m}:${s}`
}

onUnmounted(() => {
	if (isRecording.value) stopRecording()
})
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

.start-section {
	text-align: center;
	padding: 4rem 2rem;
	background: var(--bg-secondary);
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);
	.hint {
		margin-top: 1rem;
		color: var(--text-secondary);
		font-size: 0.9rem;
	}
}

.btn-record {
	background: #b91c1c;
	color: #ffffff;
	padding: 1rem 2rem;
	font-size: 1.2rem;
	border-radius: 50px;
	display: inline-flex;
	align-items: center;
	gap: 0.5rem;
	transition: transform 0.2s;
	&:hover {
		background: #b91c1c;
		transform: scale(1.05);
	}
	.icon {
		font-size: 1.5rem;
	}
}

.recording-section {
	text-align: center;
	padding: 3rem;
	background: var(--bg-tertiary);
	border-radius: var(--radius-lg);
	border: 2px solid var(--error);
	animation: pulse-border 2s infinite;
}

.recording-indicator {
	display: flex;
	align-items: center;
	justify-content: center;
	gap: 1rem;
	font-size: 1.5rem;
	font-weight: 700;
	margin-bottom: 2rem;
	color: var(--error);
	.red-dot {
		width: 15px;
		height: 15px;
		background: var(--error);
		border-radius: 50%;
		animation: blink 1s infinite;
	}
}

.btn-stop {
	padding: 0.8rem 2rem;
	font-size: 1.1rem;
	border-radius: 8px;
	background: var(--text-primary);
	color: var(--bg-primary);
	border: none;
	cursor: pointer;
	&:hover {
		opacity: 0.9;
	}
}

.result-section {
	text-align: center;
	margin-top: 2rem;
	.preview-video {
		width: 100%;
		max-height: 500px;
		border-radius: var(--radius-md);
		box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
		background: black;
		margin-bottom: 1.5rem;
	}
	.actions {
		display: flex;
		justify-content: center;
		gap: 1rem;
	}
	.btn-download {
		background: var(--accent);
		color: var(--on-accent);
		padding: 0.8rem 2rem;
		border-radius: 8px;
		text-decoration: none;
		font-weight: 600;
		display: inline-block;
		&:hover {
			background: var(--success);
		}
	}
}

.privacy-note {
	background: var(--bg-tertiary);
	padding: 1rem;
	border-radius: var(--radius-md);
	margin-top: 2rem;
	display: flex;
	gap: 0.5rem;
	font-size: 0.9rem;
	color: var(--text-secondary);
	align-items: center;
}

@keyframes blink {
	0%,
	100% {
		opacity: 1;
	}
	50% {
		opacity: 0;
	}
}
@keyframes pulse-border {
	0% {
		border-color: rgba(239, 68, 68, 0.3);
	}
	50% {
		border-color: rgba(239, 68, 68, 1);
	}
	100% {
		border-color: rgba(239, 68, 68, 0.3);
	}
}

@media (max-width: $mobile) {
	.result-section .actions {
		flex-wrap: wrap;
	}
}
</style>
