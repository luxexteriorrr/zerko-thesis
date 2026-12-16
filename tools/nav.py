MENU = [(None, 'Abstract'), (None, 'Introduction'), (None, 'On Methodology'), None,
  (None, '1 The Tool Makes the Letter'), (None, '1.1 Imperial Decree', 1), (None, '1.2 Soviet Grotesk', 1), None,
  ('p28', '2 Cyrillic In The Contemporary'), ('p30', '2.1 Beyond Moscow', 1), ('p32', 'Zerko Overview', 2), ('p42', '2.2 Letters up close', 1),
  ('p43', 'Zerko Letterforms', 2), ('p48', '2.3 Sameness and Harmonisation', 1), ('p49', 'Zerko Family Decisions', 2),
  ('p54', '2.4 Reading the page', 1), ('p55', 'Zerko Multilingual Settings', 2), None,
  (None, '3 Exiting the Universality Castle'), None, (None, 'Conclusion'), (None, 'Bibliography'), (None, 'Glossary'), (None, 'Appendix')]
li = lambda m: '<li class="gap"></li>' if m is None else f'<li class="i{m[2] if len(m) > 2 else 0}">' + (f'<a href="#{m[0]}">{m[1]}</a>' if m[0] else f'<span>{m[1]}</span>') + '</li>'
NAV = '''<header class="bar">
  <a class="t" href="#p28">Script Parity as a Design Condition</a>
  <span class="s" id="now">2 Cyrillic In The Contemporary</span>
  <button type="button" class="m" popovertarget="menu">Menu</button>
</header>
<nav id="menu" popover aria-label="Contents">
  <p class="t">Script Parity as a Design Condition</p>
  <button type="button" class="m" popovertarget="menu" popovertargetaction="hide">Close</button>
  <ul>
''' + '\n'.join(map(li, MENU)) + '\n  </ul>\n</nav>'
TRANSLATIONS = {'30': [('p56', 'ru', 'Русский'), ('p57', 'de', 'Deutsch')], '54': [('p55', 'ru', 'Русский')]}
