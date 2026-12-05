python = import('python').find_installation('python3')
test(
  'unit',
  python,
  args: ['-m', 'unittest', 'discover', '-s', meson.current_source_dir()],
  env: {'PYTHONDONTWRITEBYTECODE': '1'},
)
