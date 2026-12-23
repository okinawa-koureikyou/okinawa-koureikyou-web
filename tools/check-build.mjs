import fs from 'node:fs';
import path from 'node:path';
const root=path.resolve('dist');
const prefix=(process.env.SITE_BASE||'/').replace(/\/$/,'');
const pages=['','ホーム','Contact','Contact/組合加入の流れ','Recruit','search','about-us','about-us/Office','about-us/Service-1','about-us/Service-2','blog','bosyu','bosyu/haisai-awase','bosyu/haisai-nago','bosyu/haisai-naha','bosyu/haisai-navi'];
const problems=[];let refs=0;
const official=process.env.PUBLIC_OFFICIAL_SITE==='true';
function check(siteRoot,base,live,skipPreview=false){
  const fileAt=relative=>{let f=path.join(siteRoot,relative);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');return f};
  for(const page of pages){
    let f=fileAt(page);if(!fs.existsSync(f)){problems.push(base+': missing page '+page);continue}
    const h=fs.readFileSync(f,'utf8');
    if(!h.includes('<main')||!h.includes('<footer'))problems.push('missing page structure '+page);
    for(const m of h.matchAll(/\b(?:href|src)="([^"]+)"/g)){
      const url=m[1];refs++;
      if(!url.startsWith('/')||url.startsWith('//'))continue;
      let x=url.split(/[?#]/)[0];
      if(base && !x.startsWith(base+'/')){problems.push(page+': incorrect base '+url);continue}
      if(live && x.startsWith('/zzz/'))problems.push(page+': public navigation points to preview');
      x=decodeURIComponent(x.slice(base.length)).replace(/^\//,'');
      if(!fs.existsSync(fileAt(x)))problems.push(page+': missing '+url);
    }
    if(live&&h.includes('noindex,nofollow'))problems.push(page+': production still noindex');
    if(!live&&!h.includes('noindex,nofollow'))problems.push(page+': preview not excluded from indexing');
    if(!live&&h.includes('G-35ZCHHET85'))problems.push(page+': preview includes analytics');
  }
  let actual=0;
  function walk(d){for(const e of fs.readdirSync(d,{withFileTypes:true})){if(e.isDirectory()){if(skipPreview&&d===siteRoot&&e.name==='zzz')continue;walk(path.join(d,e.name))}else if(e.name==='index.html')actual++}}
  if(fs.existsSync(siteRoot))walk(siteRoot);
  if(actual!==pages.length)problems.push(base+': unexpected routes '+actual);
  return actual;
}
const includePreview=official&&!prefix;
const actual=check(root,prefix,official,includePreview);
const previewPages=includePreview?check(path.join(root,'zzz'),'/zzz',false):0;
console.log(JSON.stringify({pages:actual,previewPages,references:refs,prefix:prefix||'/',problems},null,2));
if(problems.length)process.exit(1);
