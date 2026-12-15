<template>
	<div class="tool-page">
		<header class="tool-header">
			<router-link to="/" class="back-link"><span>←</span> Back</router-link>
			<h1>🎬 Video to GIF</h1>
			<p>Convert video clips to GIF (No special headers required)</p>
		</header>

		<div class="tool-content">
			<div class="upload-section">
				<input
					type="file"
					@change="handleFile"
					id="video-input"
					accept="video/*"
					hidden
				/>

				<label for="video-input" class="drop-zone" v-if="!videoUrl">
					<span class="icon">📹</span>
					<p>Click to select video</p>
				</label>

				<div v-else class="video-preview">
					<video ref="videoRef" :src="videoUrl" controls preload="metadata" @loadedmetadata="onMetadata" @error="onVideoError"></video>
					<div class="video-actions">
						<span class="file-name">{{ fileName }}</span>
						<button @click="clear" class="btn-clear">Change Video</button>
					</div>
				</div>
			</div>

			<div v-if="videoUrl" class="controls-section">
				<div class="control-row">
					<div class="control-group">
						<label>Start (sec)</label>
						<input
							type="number"
							v-model.number="startTime"
							min="0"
							step="0.1"
						/>
					</div>
					<div class="control-group">
						<label>Duration (sec)</label>
						<input
							type="number"
							v-model.number="duration"
							min="1"
							max="10"
							step="0.1"
						/>
					</div>
					<div class="control-group">
						<label>Width (px)</label>
						<input
							type="number"
							v-model.number="width"
							min="100"
							max="500"
							step="10"
						/>
					</div>
					<div class="control-group">
						<label>Interval (s)</label>
						<input
							type="number"
							v-model.number="interval"
							min="0.1"
							max="0.5"
							step="0.05"
							title="Lower is smoother but slower"
						/>
					</div>
				</div>

				<button @click="convert" class="btn btn-lg" :disabled="isConverting || !videoDuration">
					{{ isConverting ? 'Processing...' : '✨ Create GIF' }}
				</button>

				<p v-if="failure" class="status-text" role="alert">{{ failure }}</p>
				<p v-if="isConverting" class="status-text">
					Creating frames... Please wait.
				</p>
			</div>

			<div v-if="gifUrl" class="result-section">
				<h3>🎉 Result</h3>
				<img :src="gifUrl" alt="Generated GIF" />
				<div class="actions">
					<a :href="gifUrl" download="animation.gif" class="btn btn-download"
						>Download GIF</a
					>
				</div>
			</div>

			<div class="privacy-note">
				<span class="icon">🔒</span>
				<span
					>Processing happens locally in your browser using JavaScript.</span
				>
			</div>
		</div>
		<DonateButton />
	</div>
</template>

<script setup>
import DonateButton from '@/components/DonateButton.vue'
import gifshot from 'gifshot'
import { ref } from 'vue'

const videoUrl = ref(null)
const videoRef = ref(null)
const videoDuration = ref(0)
const failure = ref('')
function onMetadata() {
	const seconds = videoRef.value?.duration
	videoDuration.value = Number.isFinite(seconds) && seconds > 0 ? seconds : 0
	if (!videoDuration.value) failure.value = 'The video duration could not be determined.'
}
function onVideoError() {
	videoDuration.value = 0
	failure.value = 'This video could not be decoded by the browser.'
}
const videoFile = ref(null)
const fileName = ref('')
const gifUrl = ref(null)
const isConverting = ref(false)

// Settings
const startTime = ref(0)
const duration = ref(3)
const width = ref(300)
const interval = ref(0.1) // 10 FPS approx

function handleFile(e) {
	const file = e.target.files[0]
	if (!file) return

	// Clean up old URL
	if (videoUrl.value) URL.revokeObjectURL(videoUrl.value)

	videoDuration.value = 0
	failure.value = ''
	videoFile.value = file
	fileName.value = file.name
	videoUrl.value = URL.createObjectURL(file)
	gifUrl.value = null
}

function convert() {
	if (!videoFile.value || !videoDuration.value) return
	failure.value = ''
	if (!(startTime.value >= 0 && startTime.value < videoDuration.value && duration.value > 0 && interval.value > 0)) {
		failure.value = 'Choose a start time within the video and a positive duration and frame interval.'
		return
	}
	isConverting.value = true
	gifUrl.value = null

	// Calculate approximate number of frames
	const remaining = videoDuration.value - startTime.value
	const numFrames = Math.max(1, Math.floor(Math.min(remaining, duration.value) / interval.value))

	gifshot.createGIF(
		{
			video: [videoUrl.value],
			gifWidth: width.value,
			gifHeight: width.value * 0.75, // Aspect ratio placeholder, gifshot auto-adjusts usually
			interval: interval.value,
			numFrames: numFrames,
			offset: startTime.value,
			text: '',
			fontWeight: 'normal',
			fontSize: '16px',
			fontFamily: 'sans-serif',
			fontColor: '#ffffff',
			textAlign: 'center',
			textBaseline: 'bottom',
			sampleInterval: 10,
			numWorkers: 2,
		},
		function (obj) {
			if (!obj.error) {
				gifUrl.value = obj.image
			} else {
				failure.value = 'Error creating GIF: ' + obj.errorMsg
			}
			isConverting.value = false
		},
	)
}

function clear() {
	if (videoUrl.value) URL.revokeObjectURL(videoUrl.value)
	videoUrl.value = null
	videoFile.value = null
	gifUrl.value = null
	fileName.value = ''
}
</script>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.tool-page {
	max-width: 800px;
	margin: 0 auto;
	position: relative;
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

.drop-zone {
	display: block;
	padding: 3rem;
	background: var(--bg-secondary);
	border: 2px dashed var(--border);
	border-radius: var(--radius-lg);
	text-align: center;
	cursor: pointer;
	transition: 0.2s;
	&:hover {
		border-color: var(--accent);
		background: var(--bg-tertiary);
	}
	.icon {
		font-size: 3rem;
		display: block;
		margin-bottom: 1rem;
	}
}

.video-preview {
	background: var(--bg-secondary);
	padding: 1.5rem;
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);
	text-align: center;
	video {
		width: 100%;
		max-height: 400px;
		border-radius: 8px;
		margin-bottom: 1.5rem;
		background: black;
		display: block;
	}
	.video-actions {
		display: flex;
		justify-content: space-between;
		align-items: center;
		background: var(--bg-tertiary);
		padding: 1rem;
		border-radius: 8px;
	}
	.file-name {
		font-weight: 500;
		font-size: 0.95rem;
		white-space: nowrap;
		overflow: hidden;
		text-overflow: ellipsis;
		max-width: 60%;
	}
	.btn-clear {
		padding: 0.5rem 1rem;
		background: var(--bg-secondary);
		border: 1px solid var(--border);
		border-radius: 6px;
		cursor: pointer;
		font-size: 0.9rem;
		color: var(--text-secondary);
		&:hover {
			border-color: var(--accent);
			color: var(--accent);
		}
	}
}

.controls-section {
	background: var(--bg-secondary);
	padding: 1.5rem;
	border-radius: var(--radius-lg);
	margin-top: 2rem;
	border: 1px solid var(--border);
	.control-row {
		display: grid;
		grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
		gap: 1rem;
		margin-bottom: 1.5rem;
	}
	.control-group {
		label {
			display: block;
			margin-bottom: 0.5rem;
			font-size: 0.85rem;
			font-weight: 600;
			color: var(--text-secondary);
		}
		input,
		select {
			width: 100%;
			padding: 0.75rem;
			border-radius: 6px;
			border: 1px solid var(--border);
			background: var(--bg-tertiary);
			color: var(--text-primary);
		}
	}
}

.btn-lg {
	width: 100%;
	padding: 1rem;
	font-size: 1.1rem;
	border-radius: 8px;
	background: var(--accent);
	color: var(--on-accent);
	border: none;
	cursor: pointer;
	transition: 0.2s;
	&:disabled {
		opacity: 0.7;
		cursor: not-allowed;
	}
	&:hover:not(:disabled) {
		background: var(--success);
	}
}
.status-text {
	text-align: center;
	margin-top: 1rem;
	color: var(--text-secondary);
	font-style: italic;
}

.result-section {
	margin-top: 2rem;
	text-align: center;
	background: var(--bg-secondary);
	padding: 2rem;
	border-radius: var(--radius-lg);
	border: 1px solid var(--border);
	img {
		max-width: 100%;
		border-radius: var(--radius-md);
		margin-bottom: 1.5rem;
		box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
		border: 1px solid var(--border);
	}
	.btn-download {
		display: inline-block;
		padding: 1rem 2rem;
		background: var(--accent);
		color: var(--on-accent);
		border-radius: 8px;
		text-decoration: none;
		font-weight: 600;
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
</style>
