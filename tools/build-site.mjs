import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';

const root = process.cwd();
const astro = path.join(root, 'node_modules', '.bin', 'astro');
function run(command, args, cwd = root, env = process.env) {
  const result = spawnSync(command, args, { cwd, env, stdio: 'inherit' });
  if (result.error) throw result.error;
  if (result.status !== 0) throw new Error(command + ' exited with ' + result.status);
}
run(process.execPath, [astro, 'build']);
if (process.env.PUBLIC_OFFICIAL_SITE === 'true' && (process.env.SITE_BASE || '/') === '/') {
  // Build the confirmation snapshot separately, never replacing production src or dist.
  const scratch = fs.mkdtempSync(path.join(os.tmpdir(), 'coop-preview-'));
  try {
    for (const name of ['src','public','astro.config.mjs','tsconfig.json','package.json','package-lock.json']) {
      fs.cpSync(path.join(root,name),path.join(scratch,name),{recursive:true});
    }
    fs.symlinkSync(fs.realpathSync(path.join(root,'node_modules')),path.join(scratch,'node_modules'),'dir');
    const previewPatch=path.join(root,'preview','changes.patch');
    // An empty patch means the approved preview is fully promoted.
    if (fs.readFileSync(previewPatch,'utf8').trim()) {
      run('git',['apply','--check',previewPatch],scratch);
      run('git',['apply',previewPatch],scratch);
    }
    run(process.execPath,[astro,'build'],scratch,{...process.env,SITE_BASE:'/zzz/',PUBLIC_OFFICIAL_SITE:'false'});
    const target=path.join(root,'dist','zzz');
    if(fs.existsSync(target))throw new Error('Unexpected production /zzz/ route collision');
    fs.cpSync(path.join(scratch,'dist'),target,{recursive:true});
  } finally { fs.rmSync(scratch,{recursive:true,force:true}); }
}
