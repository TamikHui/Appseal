# .desktop и metainfo собираются из шаблонов .in: переводы подставляются из po/*.po
i18n.merge_file(
  input: 'io.github.tamikolaw.Appseal.desktop.in',
  output: 'io.github.tamikolaw.Appseal.desktop',
  type: 'desktop',
  po_dir: '../po',
  install: true,
  install_dir: get_option('datadir') / 'applications',
)
i18n.merge_file(
  input: 'io.github.tamikolaw.Appseal.Run.desktop.in',
  output: 'io.github.tamikolaw.Appseal.Run.desktop',
  type: 'desktop',
  po_dir: '../po',
  install: true,
  install_dir: get_option('datadir') / 'applications',
)
i18n.merge_file(
  input: 'io.github.tamikolaw.Appseal.metainfo.xml.in',
  output: 'io.github.tamikolaw.Appseal.metainfo.xml',
  po_dir: '../po',
  install: true,
  install_dir: get_option('datadir') / 'metainfo',
)
foreach s : ['16', '22', '24', '32', '48', '64', '128', '256', '512']
  install_data(
    'icons/hicolor/' + s + 'x' + s + '/apps/io.github.tamikolaw.Appseal.png',
    install_dir: get_option('datadir') / 'icons' / 'hicolor' / s + 'x' + s / 'apps'
  )
endforeach