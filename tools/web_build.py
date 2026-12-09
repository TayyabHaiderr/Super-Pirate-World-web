"""Build / preview the browser version with the themed loading screen.

Use it exactly like `python -m pygbag ...`, for example:

    python tools/web_build.py .                  build + open the local test server (http://localhost:8000)
    python tools/web_build.py --build .          build only (this is what GitHub Actions runs)

It runs pygbag normally, then adds the themed loading screen (tools/loader.html), the dark page
background and the audio guard (tools/audio_guard.html) to build/web/index.html. Nothing else about pygbag is changed.
"""
import re, sys
from pathlib import Path

MARK = '<!-- pirate-loader'
GUARD_MARK = '<!-- pirate-audio-guard'
LOADER = Path(__file__).with_name('loader.html')
GUARD = Path(__file__).with_name('audio_guard.html')


def inject(index_path):
	index_path = Path(index_path)
	if not index_path.is_file():
		print(f'[web_build] {index_path} not found, loading screen not added')
		return
	html = index_path.read_text(encoding='utf-8')
	changed = False

	# the audio guard goes as early as possible (start of <head>) so it is ready before the game makes any sound
	if GUARD_MARK not in html:
		snippet = GUARD.read_text(encoding='utf-8')
		head = re.search(r'<head[^>]*>', html, re.IGNORECASE)
		body = re.search(r'<body[^>]*>', html, re.IGNORECASE)
		if head:
			html = html[:head.end()] + '\n' + snippet + html[head.end():]
		elif body:
			html = html[:body.end()] + '\n' + snippet + html[body.end():]
		else:
			html = snippet + '\n' + html
		changed = True

	# the loading screen goes right after <body>
	if MARK not in html:
		snippet = LOADER.read_text(encoding='utf-8')
		body = re.search(r'<body[^>]*>', html, re.IGNORECASE)
		if body:
			html = html[:body.end()] + '\n' + snippet + html[body.end():]
		else:
			html = html + '\n' + snippet
		changed = True

	if changed:
		index_path.write_text(html, encoding='utf-8')
		print(f'[web_build] loading screen and audio guard added to {index_path}')


def add_audio(app_dir):
	"""copy the sound files next to the built page, so the page's own audio system can fetch them"""
	source = Path(app_dir) / 'audio'
	target = Path(app_dir) / 'build' / 'web' / 'audio'
	if not source.is_dir() or not target.parent.is_dir():
		return
	target.mkdir(exist_ok=True)
	count = 0
	for sound in source.glob('*.ogg'):
		if '-pygbag' in sound.name:
			continue  # temporary copies pygbag makes while building
		(target / sound.name).write_bytes(sound.read_bytes())
		count += 1
	print(f'[web_build] {count} sound files copied to {target}')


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
		add_audio(app_dir)
		return run_server(args, cc)
	testserver.run_code_server = run_server_with_theme

	sys.argv[0] = 'pygbag'
	code = pygbag_app.main()
	if '--build' in sys.argv or '--archive' in sys.argv:
		inject(index)  # build-only: no server was started, so add it now
		add_audio(app_dir)
	return code


if __name__ == '__main__':
	sys.exit(main())
