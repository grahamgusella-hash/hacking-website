# HEX//LAB — Cybersecurity Training Console

A browser-based simulated security lab with an interactive terminal and four educational challenges.

## Run the website
Open `index.html` locally in your browser, or publish it using **GitHub Pages**:
1. Open repository **Settings → Pages**.
2. Under **Build and deployment**, choose **Deploy from a branch**.
3. Select **main** and **/(root)**, then click **Save**.
4. GitHub will display the published URL when the deployment finishes.

## Terminal commands
- `help` — list supported commands
- `targets` — list labs
- `use sqli` — choose a lab (also `xss`, `path`, `auth`)
- `inspect` — show lab context
- `hint` — show an example test
- `test <id> <payload>` — evaluate a payload **inside the simulation only**
- `status` — display progress
- `clear` — clear terminal
- `reset` — reset training progress

## Safety and architecture
All execution takes place in client-side JavaScript. There is **no backend**, no general-purpose shell, and no active network scanner. Test payloads are displayed as text rather than executed as HTML, and pattern matching reports simulated results, **not proof of a real vulnerability**.

Only conduct real penetration tests on systems you own or are explicitly authorized to assess.
