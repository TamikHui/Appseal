# The .desktop and metainfo files are built from .in templates: translations are filled in from po/*.po
i18n.merge_file(
  input: 'io.github.tamikhui.Appseal.desktop.in',
  output: 'io.github.tamikhui.Appseal.desktop',
  type: 'desktop',
  po_dir: '../po',
  install: true,
  install_dir: get_option('datadir') / 'applications',
)
i18n.merge_file(
  input: 'io.github.tamikhui.Appseal.Run.desktop.in',
  output: 'io.github.tamikhui.Appseal.Run.desktop',
  type: 'desktop',
  po_dir: '../po',
  install: true,
  install_dir: get_option('datadir') / 'applications',
)
i18n.merge_file(
  input: 'io.github.tamikhui.Appseal.metainfo.xml.in',
  output: 'io.github.tamikhui.Appseal.metainfo.xml',
  po_dir: '../po',
  install: true,
  install_dir: get_option('datadir') / 'metainfo',
)
foreach s : ['16', '22', '24', '32', '48', '64', '128', '256', '512']
  install_data(
    'icons/hicolor/' + s + 'x' + s + '/apps/io.github.tamikhui.Appseal.png',
    install_dir: get_option('datadir') / 'icons' / 'hicolor' / s + 'x' + s / 'apps'
  )
endforeach
# The symbolic icon (monochrome; the shell recolours it, for example in the notification area and the app switcher)
install_data(
  'icons/hicolor/symbolic/apps/io.github.tamikhui.Appseal-symbolic.svg',
  install_dir: get_option('datadir') / 'icons' / 'hicolor' / 'symbolic' / 'apps'
)
