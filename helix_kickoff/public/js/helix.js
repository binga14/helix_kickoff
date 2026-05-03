(function () {
	const exactReplacements = new Map([
		["ERPNext Settings", "Helix Settings"],
		["ERPNext Integrations", "Helix Integrations"],
		["Welcome to ERPNext", "Welcome to Helix"],
		["ERPNext", "Helix"],
	]);

	const attributeNames = ["title", "aria-label", "placeholder", "alt"];

	function replaceBranding(value) {
		if (!value || typeof value !== "string" || !value.includes("ERPNext")) {
			return value;
		}

		let nextValue = value;
		for (const [source, target] of exactReplacements.entries()) {
			nextValue = nextValue.split(source).join(target);
		}

		return nextValue.replace(/\bERPNext\b/g, "Helix");
	}

	function updateFavicon() {
		let link = document.querySelector("link[rel~='icon']");
		if (!link) {
			link = document.createElement("link");
			link.rel = "icon";
			document.head.appendChild(link);
		}
		link.href = "/assets/helix_kickoff/images/favicon.png";
	}

	function updateMessages() {
		if (!window.frappe?._messages) {
			return;
		}

		for (const [source, target] of exactReplacements.entries()) {
			window.frappe._messages[source] = target;
		}

		for (const [key, value] of Object.entries(window.frappe._messages)) {
			if (typeof value !== "string") {
				continue;
			}

			const nextValue = replaceBranding(value);
			if (nextValue !== value) {
				window.frappe._messages[key] = nextValue;
			}
		}
	}

	function updateNodeText(root) {
		const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
		let currentNode;

		while ((currentNode = walker.nextNode())) {
			const parentTag = currentNode.parentElement?.tagName;
			if (!currentNode.nodeValue || ["SCRIPT", "STYLE", "NOSCRIPT"].includes(parentTag)) {
				continue;
			}

			const nextValue = replaceBranding(currentNode.nodeValue);
			if (nextValue !== currentNode.nodeValue) {
				currentNode.nodeValue = nextValue;
			}
		}
	}

	function updateAttributes(root) {
		if (!(root instanceof Element)) {
			return;
		}

		for (const name of attributeNames) {
			const value = root.getAttribute(name);
			const nextValue = replaceBranding(value);
			if (value && nextValue !== value) {
				root.setAttribute(name, nextValue);
			}
		}

		for (const element of root.querySelectorAll("*")) {
			for (const name of attributeNames) {
				const value = element.getAttribute(name);
				const nextValue = replaceBranding(value);
				if (value && nextValue !== value) {
					element.setAttribute(name, nextValue);
				}
			}
		}
	}

	function updateDocumentMetadata() {
		document.title = replaceBranding(document.title);

		for (const meta of document.querySelectorAll("meta[property='og:site_name'], meta[name='application-name']")) {
			const content = meta.getAttribute("content");
			const nextValue = replaceBranding(content);
			if (content && nextValue !== content) {
				meta.setAttribute("content", nextValue);
			}
		}
	}

	function applyBranding(root = document.body || document.documentElement) {
		updateFavicon();
		updateMessages();
		updateDocumentMetadata();
		updateNodeText(root);
		updateAttributes(root);
	}

	function observeBrandingChanges() {
		const root = document.body || document.documentElement;
		if (!root) {
			return;
		}

		let scheduled = false;
		const schedule = () => {
			if (scheduled) {
				return;
			}

			scheduled = true;
			window.requestAnimationFrame(() => {
				scheduled = false;
				applyBranding(root);
			});
		};

		new MutationObserver(schedule).observe(root, {
			subtree: true,
			childList: true,
			characterData: true,
			attributes: true,
			attributeFilter: attributeNames,
		});
	}

	function boot() {
		applyBranding();
		observeBrandingChanges();
	}

	if (document.readyState === "loading") {
		document.addEventListener("DOMContentLoaded", boot, { once: true });
	} else {
		boot();
	}
})();
