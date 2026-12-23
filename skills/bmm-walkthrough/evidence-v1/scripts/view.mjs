// The browser gets a random one-use URL, generic HTML, a fixed question and muted bytes.
// Never serve a directory, pass a project path or start a chat with inherited messages.
import {createServer} from 'node:http';
import {randomBytes} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {performance} from 'node:perf_hooks';

export function openViewer(clipBytes, duration, story, save, timeout=20*60_000) {
  const question=readFileSync(new URL('../references/'+(story?'story-viewer':'viewer')+'.txt',import.meta.url),'utf8');
  const page=readFileSync(new URL('viewer.html',import.meta.url),'utf8')
    .replace('QUESTION',question.replaceAll('&','&amp;').replaceAll('<','&lt;'));
  const root='/'+randomBytes(24).toString('hex')+'/';
  let host, origin, seen=false, start, screen, closed=false, finish, fail;
  const done=new Promise((yes,no)=>{finish=yes;fail=no});
  function close(error,result) {
    if(closed)return;
    closed=true;
    clearTimeout(timer);
    server.close();
    server.closeIdleConnections?.();
    if(error)fail(error);else finish(result);
  }
  const server=createServer(async(req,res)=>{
    const reply=(status,type='text/plain',data='')=>{
      res.setHeader('Content-Type',type);
      res.writeHead(status); res.end(data);
    };
    res.setHeader('Cache-Control','no-store');
    res.setHeader('Referrer-Policy','no-referrer');
    res.setHeader('X-Content-Type-Options','nosniff');
    res.setHeader('Content-Security-Policy',"default-src 'none'; media-src 'self'; connect-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'");
    if(closed||req.headers.host!==host||!req.url.startsWith(root))return reply(404);
    const endpoint=req.url.slice(root.length);
    if(req.method==='GET'&&!endpoint&&!seen){
      seen=true;
      return reply(200,'text/html; charset=utf-8',page);
    }
    if(!seen)return reply(404);
    if(req.method==='GET'&&endpoint==='film'&&!screen){
      start??=performance.now();
      // Safari and Chromium may issue several byte-range requests for a single playback.
      res.setHeader('Accept-Ranges','bytes');
      const total=clipBytes.length;
      if(!req.headers.range)return reply(200,'video/mp4',clipBytes);
      const match=/^bytes=(\d+)-(\d*)$/.exec(req.headers.range);
      if(!match)return reply(416);
      const a=Number(match[1]), b=Math.min(total-1,Number(match[2]||total-1));
      if(a>b||a>=total)return reply(416);
      res.setHeader('Content-Range',`bytes ${a}-${b}/${total}`);
      return reply(206,'video/mp4',clipBytes.subarray(a,b+1));
    }
    if(req.method!=='POST'||req.headers.origin!==origin||req.headers['content-type']!=='application/json')return reply(404);
    if(endpoint==='stop'){
      reply(204);
      return close(Error('Prior context or interrupted viewing. No reading accepted.'));
    }
    let data;
    try{
      let text='';
      req.setEncoding('utf8');
      for await(const chunk of req){text+=chunk;if(text.length>36000)return reply(413)}
      data=JSON.parse(text);
    }catch{return reply(400)}
    if(closed)return reply(409);
    if(endpoint==='ended'&&start!==undefined&&!screen){
      const elapsed=(performance.now()-start)/1000;
      if(elapsed+0.12<duration||![data?.width,data?.height].every(n=>Number.isInteger(n)&&n>0))return reply(409);
      screen={width:data.width,height:data.height,elapsed};
      return reply(204);
    }
    if(endpoint!=='answer'||!screen||typeof data?.text!=='string'||!data.text.trim()||data.text.length>6000)return reply(409);
    try{
      const result=save(data.text,screen);
      reply(204);
      close(null,result);
    }catch(e){reply(409);close(e)}
  });
  const timer=setTimeout(()=>close(Error('Viewing expired.')),timeout);
  const url=new Promise((resolve,reject)=>{
    server.once('error',err=>{clearTimeout(timer);reject(err)});
    server.listen(0,'127.0.0.1',()=>{
      host='127.0.0.1:'+server.address().port;
      origin='http://'+host;
      resolve(origin+root);
    });
  });
  return {url,done};
}
