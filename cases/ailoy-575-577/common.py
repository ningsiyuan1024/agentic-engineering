from pathlib import Path
import re, os, subprocess, shutil, sys
base=Path.cwd(); out=base/'work/ailoy-comparison-575-577'; tmp=Path('/tmp/ailoy-comparison-575-577')
os.environ.update(CARGO_HOME=str(tmp/'cargo'),CARGO_TARGET_DIR=str(tmp/'target'),CARGO_INCREMENTAL='0',CARGO_PROFILE_DEV_DEBUG='0',CARGO_PROFILE_TEST_DEBUG='0',CARGO_BUILD_JOBS='6')
os.environ['CXX']='g++'
os.environ['PATH']=str(base/'work/daily-oss/2026-11-22/ailoy-605/linux/rustup/toolchains/1.98.0-x86_64-unknown-linux-gnu/bin')+':'+str(base/'work/i8/ai618-runtime/prior-tools/cmake/bin')+':'+os.environ['PATH']
def test_body(text, name):
 start=text.index('    #[tokio::test]\n    async fn '+name)
 return text[start:text.index('\n    }',start)+6].replace(name,'comparison_gate')
for issue,file,name in [(575,'src/agent/rt.rs','strings_start_user_turns'),(576,'src/tool/func.rs','fallible_tool_outputs_keep_the_call_id_and_part_type'),(577,'src/model/infer_lang_model.rs','infer_only_model_streams_one_result')]:
 ref=(base/f'work/exp-lauren-{issue}'/file).read_text()
 if issue==577:
  probe=ref[ref.index('#[cfg(test)]\nmod tests'):].replace('mod tests','mod common_probes').replace('use super::*;', 'use super::*;\n    use futures::StreamExt;').replace(name,'comparison_gate')
 else:
  probe=test_body(ref,name)
  if issue==576:
   probe=re.sub(r'assert_eq!\(\s*output\.message\.contents\[0\]\.as_text\(\),\s*Some\("error: missing input"\)\s*\);','assert!(output.message.contents[0].as_text().unwrap().ends_with("missing input"));',probe)
 for line in ['addy','matt','lauren']:
  src=base/f'work/exp-{line}-{issue}'
  dest=tmp/'common-src'
  shutil.copytree(src,dest,dirs_exist_ok=True,ignore=shutil.ignore_patterns('.git','target','node_modules'))
  path=dest/file; s=path.read_text()
  path.write_text(s+'\n'+probe if issue==577 else s.replace('    #[tokio::test]',probe+'\n\n    #[tokio::test]',1))
  for f in (dest/'src').rglob('*.rs'): os.utime(f)
  with (out/f'{line}-{issue}-common.log').open('w') as log:
   res=subprocess.run(['cargo','test','--locked','--offline','--no-default-features','-p','ailoy','--lib','comparison_gate'],cwd=dest,stdout=log,stderr=subprocess.STDOUT)
  print(issue,line,res.returncode,flush=True)
  if res.returncode and any(x in (out/f'{line}-{issue}-common.log').read_text() for x in ['failed to run custom build command for','Permission denied','failed to download']):sys.exit(1)