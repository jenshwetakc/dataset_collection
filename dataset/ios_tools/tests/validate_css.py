"""Regression: :root must close before layout rules; no browser required."""
from pathlib import Path
from jinja2 import Environment,FileSystemLoader,StrictUndefined
import tinycss2
ROOT=Path(__file__).resolve().parents[1]
def validate_css(css):
 rules=tinycss2.parse_stylesheet(css,skip_comments=True,skip_whitespace=True)
 selectors=[]
 def walk(items):
  for rule in items:
   assert rule.type!='error', getattr(rule,'message','CSS error')
   if rule.type=='qualified-rule':
    selector=tinycss2.serialize(rule.prelude).strip();selectors.append(selector)
    declarations=tinycss2.parse_declaration_list(rule.content,skip_comments=True,skip_whitespace=True)
    assert not [d for d in declarations if d.type=='error'], selector
    if selector==':root':
     assert len(declarations)==7 and all(d.type=='declaration' and d.name.startswith('--') for d in declarations), 'Unclosed :root block'
   elif rule.type=='at-rule' and rule.lower_at_keyword=='media':
    walk(tinycss2.parse_rule_list(rule.content,skip_comments=True,skip_whitespace=True))
 walk(rules)
 assert ':root' in selectors and '.icon' in selectors and '.ios-status' in selectors and 'html,body' in selectors, 'Layout rules swallowed by :root'
 assert '.sheet' in selectors and '.sheet-scrim' in selectors
 return len(selectors)
def run():
 env=Environment(loader=FileSystemLoader(ROOT/'templates'),undefined=StrictUndefined,autoescape=True)
 counts=[]
 for semantic in [{},{'background':'#17171a','on_background':'#fafafa','surface':'#252529','primary':'#8fbcff','on_primary':'#101014','border':'#a2a2aa'}]:
  css=env.get_template('style.css').render(theme={'semantic':semantic})+'\n'+env.get_template('tools.css').render();counts.append(validate_css(css))
  broken=css.replace(';\n}\n*{',';\n*{',1)
  assert broken!=css
  try:validate_css(broken)
  except AssertionError:pass
  else:raise AssertionError('Regression test failed to reject missing root brace')
 macros=(ROOT/'templates/macros.html').read_text()
 assert '<svg class="icon" width="22" height="22"' in macros
 print('CSS regression passed:',counts,'selectors; rejects original missing-brace defect')
if __name__=='__main__':run()
