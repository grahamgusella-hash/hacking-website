# HEX//LAB

## Vercel deployment
Import this repository into Vercel as an Other/static project. The included vercel.json and api/lab.js configure the serverless training endpoint. No Python server is needed.

From Kali, substitute your own deployment domain:
```sh
curl -i https://YOUR-DEPLOYMENT.vercel.app/api/lab
curl -i https://YOUR-DEPLOYMENT.vercel.app/api/lab?mode=challenge
```
The JSON response contains a request ID, timestamp, status and outcome. Find the matching request ID under Vercel Runtime Logs to confirm the request reached the function. A 200 verifies connectivity, not exploitation. The controlled marker challenge reports 403 when its marker is absent. No persistent event database is configured, so use Vercel logs for server-side monitoring.

The browser simulator remains available at the home page. Its password prompt is a client-side gate, not production authentication. Do not expose intentionally vulnerable services publicly.

---


## Live Kali VM lab (new)
Run on your host PC or a separate training VM using Python 3.8 or later. Keep the host and Kali on an isolated host-only virtual network. Do not use bridged networking, port forwarding, or public hosting for this lab.

1. Download this repository and extract it.
2. Open a terminal in the extracted folder.
3. Run `python server.py` to test locally, or `python server.py --bind YOUR_HOST_ONLY_IPV4` to accept requests on your isolated virtual adapter. Replace the placeholder with its actual IP address.
4. Open `http://YOUR_HOST_ONLY_IPV4:8080/` on the host, or `http://127.0.0.1:8080/` for loopback mode. Unlock with the configured password (NVME).
5. From Kali, use the curl examples shown on the monitor. The live terminal updates every 1.5 seconds.

Results are actual HTTP responses: health (200), protected endpoint (401 without session), and custom training marker challenge (200 for correct marker, 403 otherwise). These verify connectivity and the defined controls, not exploitation of a vulnerability. The older browser simulator remains at /simulator. No arbitrary shell execution, external scanning, or actual sensitive data are provided.

The shared training password and HTTP transport are appropriate only for a disposable private lab, not production authentication. Never reuse a real password here.

## Original browser simulator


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
