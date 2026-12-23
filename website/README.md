# dictare.io

Run `./website/publish.sh` to build into a fresh temporary directory.
Install the Python packages in website/requirements.txt first.
Inspect the output locally with `python3 -m http.server --directory DIR`.

Maintainers can deploy a reviewed, pushed revision with
`./website/publish.sh --production` after signing in to Infisical EU
and setting INFISICAL_PROJECT_ID for the deployment project. Requires
Node.js, npm, Python 3 and the Infisical CLI. This publishes to the existing
Cloudflare Pages project `dictare` on production branch main. Check
https://dictare.io/version.json against the first eight characters of HEAD.
Never run production deployment on untrusted branches or pull requests.
