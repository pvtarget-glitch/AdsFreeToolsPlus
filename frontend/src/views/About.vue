<template>
	<div class="about-page">
		<h1>About AdsFreeToolsPlus</h1>

		<section class="content">
			<h2>Why This Exists</h2>
			<p>
				We got tired of websites that show 10 popups before letting you convert
				a simple file. We got tired of tools that track every click and sell
				your data.
			</p>
			<p>
				So we built <strong>AdsFreeToolsPlus</strong> — a collection of
				privacy-first utilities that actually respect you.
			</p>

			<h2>Our Principles</h2>
			<ul>
				<li>✅ <strong>No Ads</strong> — Ever. We mean it.</li>
				<li>
					✅ <strong>No Tracking</strong> — Zero cookies, zero analytics that
					spy on you.
				</li>
				<li>✅ <strong>No Account Required</strong> — Just use the tools.</li>
				<li>
					✅ <strong>Client-Side Processing</strong> — File and text conversions run in your browser.
				</li>
				<li>
					✅ <strong>Open Source</strong> — Transparent code you can verify.
				</li>
				<li>
					✅ <strong>Free to use</strong> — No account or payment required.
				</li>
			</ul>

			<h2>How It Works</h2>
			<p>
				File and text conversions run in your browser. The My IP and Random Image tools use optional network requests. <router-link to="/privacy">See the privacy page</router-link> for details.
			</p>

			<h2>Support Us</h2>
			<p>
				This project is maintained by privacy enthusiasts in their free time. If
				you find it useful, consider
				<router-link to="/support">supporting us</router-link> on GitHub.
			</p>
		</section>
	</div>
</template>

<style lang="scss" scoped>
@use '@/assets/styles/variables' as *;

.about-page {
	max-width: 800px;
	margin: 0 auto;
}

.content {
	h2 {
		margin-top: 2rem;
		color: var(--accent);
	}

	ul {
		list-style: none;
		padding: 0;

		li {
			padding: 0.5rem 0;
			font-size: 1.1rem;

			@media (max-width: $mobile) {
				font-size: 1rem;
			}
		}
	}

	p {
		font-size: 1.1rem;
		line-height: 1.8;

		@media (max-width: $mobile) {
			font-size: 1rem;
		}
	}
}
</style>
