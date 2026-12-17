# FashionTech fitting room

Run `./setup.sh` once from the repository root to install both services, including the Node.js version pinned in `.nvmrc`. Start the [local API](../backend/README.md) first. In a second terminal at the repository root:

```sh
cd src/frontend
source .nodeenv/bin/activate
npm run dev
```

Open [127.0.0.1:3000](http://127.0.0.1:3000). Stop with Control+C. Run `deactivate_node` to leave the environment. A WebGL 2 browser is required. Next.js proxies three API routes to 127.0.0.1:8000. If the mannequin fails to load, check [health](http://127.0.0.1:8000/api/health) and retry in the viewer. No API keys or environment file are required.

For a production build stop the dev server and run from this directory with the Node environment active:

```sh
npm run typecheck
npm run build
npm start
```

For integration tests keep both services running on their default ports. In another terminal from this directory:

```sh
source .nodeenv/bin/activate
PLAYWRIGHT_BROWSERS_PATH=0 npx playwright install --only-shell chromium
PLAYWRIGHT_BROWSERS_PATH=0 npm test
```

The install command places the browser in the project dependencies. Run it again after a fresh `npm ci`. Screenshots and test artifacts go into ignored `test-results/`. The tests exercise the actual backend and simulate one delayed response and one failure. The browser uses software WebGL for headless tests.

The application uses Next.js App Router, React, TypeScript, Tailwind CSS, React Three Fiber, Drei and Three.js. Inter is bundled locally. See the [milestone notes](../../docs/MVP-v0.1.md) for the data contract, limitations and controls.
