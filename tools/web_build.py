"""Build / preview the browser version with the themed loading screen.

Use it exactly like `python -m pygbag ...`, for example:

    python tools/web_build.py .                  build + open the local test server (http://localhost:8000)
    python tools/web_build.py --build .          build only (this is what GitHub Actions runs)

It runs pygbag normally, then adds the themed loading screen (tools/loader.html) and the dark page
background to build/web/index.html. Nothing else about pygbag is changed.
"""
import re, sys
from pathlib import Path

MARK = '<!-- pirate-loader'
LOADER = Path(__file__).with_name('loader.html')


def inject(index_path):
	index_path = Path(index_path)
	if not index_path.is_file():
		print(f'[web_build] {index_path} not found, loading screen not added')
		return
	html = index_path.read_text(encoding='utf-8')
	if MARK in html:
		return  # already added
	snippet = LOADER.read_text(encoding='utf-8')
	body = re.search(r'<body[^>]*>', html, re.IGNORECASE)
	if body:
		html = html[:body.end()] + '\n' + snippet + html[body.end():]
	else:
		html = html + '\n' + snippet
	index_path.write_text(html, encoding='utf-8')
	print(f'[web_build] themed loading screen added to {index_path}')


def main():
	import pygbag.app as pygbag_app
	import pygbag.testserver as testserver

	app_dir = Path(sys.argv[-1]).resolve()
	if app_dir.is_file():
		app_dir = app_dir.parent
	index = app_dir / 'build' / 'web' / 'index.html'

	# when the local test server is about to start, add the loading screen first
	run_server = testserver.run_code_server
	def run_server_with_theme(args, cc):
		inject(index)
		return run_server(args, cc)
	testserver.run_code_server = run_server_with_theme

	sys.argv[0] = 'pygbag'
	code = pygbag_app.main()
	if '--build' in sys.argv or '--archive' in sys.argv:
		inject(index)  # build-only: no server was started, so add it now
	return code


if __name__ == '__main__':
	sys.exit(main())
