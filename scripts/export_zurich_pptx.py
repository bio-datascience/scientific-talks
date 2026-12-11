#!/usr/bin/env python3
"""Export the current Zurich HTML deck as an editable, animated PowerPoint.
Requires the bundled Codex runtime, Chrome, Pandoc, and presentation skill.
Does not publish or change scientific slide content.
"""
from pathlib import Path
import argparse,datetime,json,os,re,shutil,subprocess,sys,zipfile
ROOT=Path(__file__).resolve().parents[1]
RUNTIME=Path('/Users/cmueller/.cache/codex-runtimes/codex-primary-runtime/dependencies')
NODE=RUNTIME/'node/bin/node'
SKILL=Path('/Users/cmueller/.codex/plugins/cache/openai-primary-runtime/presentations/26.1020.11127/skills/presentations')
BUILD=ROOT/'work/zurich/pptx-build'
SOURCES=ROOT/'scripts/pptx'
STAGES=BUILD
def run(*args,**kwargs):
 print('PowerPoint:',Path(str(args[0])).name,*map(str,args[1:]),flush=True)
 subprocess.run(list(map(str,args)),cwd=kwargs.pop('cwd',ROOT),check=True,**kwargs)
def main():
 parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--check',action='store_true',help='Check the export toolchain without generating files');args=parser.parse_args()
 pandoc=shutil.which('pandoc')
 required=[NODE,SKILL/'container_tools/mark_artifact_operation_started.mjs',Path('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')]
 for p in required:
  if not p.exists():raise SystemExit('Missing export dependency: '+str(p))
 if not pandoc:raise SystemExit('Missing export dependency: pandoc')
 if args.check:
  print('PowerPoint export toolchain available.');return
 BUILD.mkdir(parents=True,exist_ok=True)
 for source in SOURCES.iterdir():
  if source.suffix in {'.mjs','.py'}:shutil.copyfile(source,BUILD/source.name)
 modules=BUILD/'node_modules'
 if not modules.exists():modules.symlink_to(RUNTIME/'node/node_modules',target_is_directory=True)
 stamp=datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
 final=ROOT/'outputs'/f'Zurich-DML3-{stamp}.pptx';final.parent.mkdir(exist_ok=True)
 env=os.environ.copy();env['ZURICH_PPTX_OUTPUT']=str(final);env['ZURICH_PPTX_RECEIPT']=str(BUILD/f'validation-{stamp}.json')
 run(NODE,SKILL/'container_tools/mark_artifact_operation_started.mjs','--operation-kind','create','--expected-output-count','1','--output-format','pptx',cwd=SKILL)
 # Keep the file:// renderer synchronized with its editable JSON source.
 deck=json.loads((ROOT/'drafts/zurich/deck.json').read_text())
 (ROOT/'drafts/zurich/deck-data.js').write_text('window.ZURICH_DECK='+json.dumps(deck,ensure_ascii=False)+';\n')
 run(NODE,STAGES/'prepare.mjs')
 tex=json.loads((BUILD/'equations.json').read_text())
 tex=[re.sub(r'\{\\rm\s+([^{}]*)\}',r'{\\mathrm{\1}}',t) for t in tex]
 (BUILD/'equations.md').write_text('\n'.join(f'EQUATION{i}\n\n$$\n{t}\n$$\n' for i,t in enumerate(tex)))
 run(pandoc,BUILD/'equations.md','-f','markdown+tex_math_dollars','-t','pptx','-o',BUILD/'math-reference.pptx')
 run(NODE,STAGES/'build.mjs')
 run(sys.executable,STAGES/'patch.py')
 media=BUILD/'media';media.mkdir(exist_ok=True)
 with zipfile.ZipFile(BUILD/'editable-candidate.pptx') as z:
  for n in z.namelist():
   if n.startswith('ppt/media/'):(media/Path(n).name).write_bytes(z.read(n))
 run(NODE,STAGES/'optimize.mjs')
 run(sys.executable,STAGES/'pack.py')
 run(NODE,STAGES/'finalize.mjs',env=env)
 latest=ROOT/'outputs/Zurich-DML3-PowerPoint.pptx'
 temporary=latest.with_suffix('.pptx.tmp');shutil.copyfile(final,temporary);os.replace(temporary,latest)
 print('Updated offline PowerPoint:',latest)
if __name__=='__main__':main()
