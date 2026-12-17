MENU = [('p1', 'Prologue'), ('p5', 'Abstract'), ('p7', 'Table of Contents'), ('p8', 'Introduction'), ('p10', 'On Methodology'), None,
  ('p12', '1 The Tool Makes the Letter'), ('p16', '1.1 Imperial Decree', 1), ('p20', '1.2 Soviet Grotesk', 1), None,
  ('p28', '2 Cyrillic In The Contemporary'), ('p30', '2.1 Beyond Moscow', 1), ('p32', 'Zerko Overview', 2), ('p42', '2.2 Letters up close', 1),
  ('p44', 'Zerko Letterforms', 2), ('p48', '2.3 Sameness and Harmonisation', 1), ('p49', 'Zerko Family Decisions', 2),
  ('p54', '2.4 Reading the page', 1), ('p55', 'Zerko Multilingual Settings', 2), None,
  ('p59', '3 Exiting the Universality Castle'), None, ('p61', 'Conclusion'), ('p62', 'Bibliography'), ('p64', 'Glossary'),
  ('p65', 'In Conversation With Anna Khorash'), ('p70', 'Language Coverage')]
li = lambda m: '<li class="gap"></li>' if m is None else f'<li class="i{m[2] if len(m) > 2 else 0}"><a href="#{m[0]}">{m[1]}</a></li>'
NAV = '''<header class="bar">
  <a class="t" href="#p1">Script Parity as a Design Condition</a>
  <span class="s" id="now">Prologue</span>
  <button type="button" class="m" popovertarget="menu">Menu</button>
</header>
<nav id="menu" popover aria-label="Contents">
  <p class="t">Script Parity as a Design Condition</p>
  <button type="button" class="m" popovertarget="menu" popovertargetaction="hide">Close</button>
  <ul>
''' + '\n'.join(map(li, MENU)) + '\n  </ul>\n</nav>'
TRANSLATIONS = {'2': [('p63', 'en', 'English')], '12': [('p13', 'ru', 'Русский')], '30': [('p56', 'ru', 'Русский'), ('p57', 'de', 'Deutsch')], '54': [('p55', 'ru', 'Русский')]}
LANG_Y = {'2': 31, '12': 55, '30': 67, '54': 55}
# the printed contents page, as worded there
TOC = [('Prologue', 'p1'), ('Abstract', 'p5'), ('Table of contents', 'p7'), ('Introduction', 'p8'), ('On Methodology', 'p10'), ('1. The Tool Makes the Letter', 'p12'),
  ('1.1\u2002Imperial Decree', 'p16'), ('1.2\u2002Soviet Grotesk', 'p20'), ('2. Cyrillic in the Contemporary', 'p28'), ('2.1\u2002Beyond Moscow', 'p30'),
  ('Zerko Overview and Coverage', 'p32'), ('2.2\u2002Letters up close', 'p42'), ('Zerko Letterforms', 'p44'), ('2.3\u2002Sameness and Harmonisation', 'p48'),
  ('Zerko Family Decisions', 'p49'), ('2.4\u2002Reading the Page', 'p54'), ('Zerko Spacing and Kerning', 'p51'), ('Zerko Multilingual Settings', 'p55'),
  ('3. Exiting the Universality Castle', 'p59'), ('Conclusion', 'p61'), ('Bibliography', 'p62'), ('Glossary', 'p64'), ('Appendix', 'p65')]
