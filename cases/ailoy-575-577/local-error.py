from pathlib import Path
import re, os, subprocess, shutil, sys
base=Path.cwd(); out=base/'work/ailoy-comparison-575-577'; tmp=Path('/tmp/ailoy-comparison-575-577')
os.environ.update(CARGO_HOME=str(tmp/'cargo'),CARGO_TARGET_DIR=str(tmp/'target'),CARGO_INCREMENTAL='0',CARGO_PROFILE_DEV_DEBUG='0',CARGO_PROFILE_TEST_DEBUG='0',CARGO_BUILD_JOBS='6')
os.environ['CXX']='g++'
os.environ['PATH']=str(base/'work/daily-oss/2026-11-22/ailoy-605/linux/rustup/toolchains/1.98.0-x86_64-unknown-linux-gnu/bin')+':'+str(base/'work/i8/ai618-runtime/prior-tools/cmake/bin')+':'+os.environ['PATH']
for line in ['addy','matt','lauren']:
 dest=tmp/'local-error-src'
 shutil.copytree(base/f'work/exp-{line}-576',dest,dirs_exist_ok=True,ignore=shutil.ignore_patterns('.git','target'))
 path=dest/'src/tool/func.rs'
 probe="""
    #[tokio::test]
    async fn comparison_local_error() {
        let f = tool_func!(|_args: Value| -> Result<Value, std::rc::Rc<str>> {
            Err(std::rc::Rc::from("local error"))
        });
        let out = f.call_pure(Value::Null, "id").unwrap().next().await.unwrap();
        assert!(out.message.contents[0].as_text().unwrap().ends_with("local error"));
    }
"""
 path.write_text(path.read_text().replace('    #[tokio::test]',probe+'\n    #[tokio::test]',1))
 for f in (dest/'src').rglob('*.rs'): os.utime(f)
 with (out/f'{line}-local-error.log').open('w') as log:
  res=subprocess.run(['cargo','test','--locked','--offline','--no-default-features','-p','ailoy','--lib','comparison_local_error'],cwd=dest,stdout=log,stderr=subprocess.STDOUT)
 print(line,res.returncode,flush=True)