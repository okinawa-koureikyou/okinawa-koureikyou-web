import fs from 'node:fs';import path from 'node:path';
const root=path.resolve('dist');
const prefix=(process.env.SITE_BASE||'/').replace(/\/$/,'');
const pages=['','ホーム','Contact','Contact/組合加入の流れ','Recruit','search','about-us','about-us/Office','about-us/Service-1','about-us/Service-2','blog','bosyu','bosyu/haisai-awase','bosyu/haisai-nago','bosyu/haisai-naha','bosyu/haisai-navi'];
const problems=[];let refs=0;
function fileAt(relative){let f=path.join(root,relative);if(fs.existsSync(f)&&fs.statSync(f).isDirectory())f=path.join(f,'index.html');return f}
for(const page of pages){
 let f=fileAt(page);if(!fs.existsSync(f)){problems.push('missing page '+page);continue}
 const h=fs.readFileSync(f,'utf8');
 if(!h.includes('<main')||!h.includes('<footer'))problems.push('missing page structure '+page);
 for(const m of h.matchAll(/\b(?:href|src)="([^"]+)"/g)){
  const url=m[1];refs++;
  if(!url.startsWith('/')||url.startsWith('//'))continue;
  let x=url.split(/[?#]/)[0];
  if(prefix && !x.startsWith(prefix+'/')){problems.push(page+': incorrect base '+url);continue}
  x=decodeURIComponent(x.slice(prefix.length)).replace(/^\//,'');
  if(!fs.existsSync(fileAt(x)))problems.push(page+': missing '+url);
 }
 if(process.env.PUBLIC_OFFICIAL_SITE==='true'&&h.includes('noindex,nofollow'))problems.push(page+': production still noindex');
 if(process.env.PUBLIC_OFFICIAL_SITE!=='true'&&!h.includes('noindex,nofollow'))problems.push(page+': preview not excluded from indexing');
}
let actual=0;function walk(d){for(const e of fs.readdirSync(d,{withFileTypes:true})){if(e.isDirectory())walk(path.join(d,e.name));else if(e.name==='index.html')actual++}}walk(root);
if(actual!==pages.length)problems.push('unexpected routes '+actual);
console.log(JSON.stringify({pages:actual,references:refs,prefix:prefix||'/',problems},null,2));
if(problems.length)process.exit(1);
