// Build a portable viewer from the local files. Install esbuild locally if needed.
const fs=require("fs"),path=require("path"),zlib=require("zlib");
const esbuild=require("esbuild");
process.chdir(__dirname);
const pub='public/';
const read=f=>fs.readFileSync(pub+f);
const txt=f=>read(f).toString('utf8');
let page=txt('index.html');
const css=txt('style.css').replace(/url\((fonts\/.*?woff2)\)/g,(_,f)=>'url(data:font/woff2;base64,'+read(f).toString("base64")+')');
page=page.replace('href="mark.svg"','href="data:image/svg+xml;base64,'+read("mark.svg").toString("base64")+'"').replace('<link rel="stylesheet" href="style.css">','<style>'+css+'</style>');
page=page.replace('src="mark.svg"','src="data:image/svg+xml;base64,'+read("mark.svg").toString("base64")+'"');
const entry=txt("app.js")
 .replace("fetch('./data.json',","fetch(embedded('data.json'),")
 .replace("fetch('models/'+b.id+'.txt')","fetch(embedded('models/'+b.id+'.txt'))")
 .replace("$('#panels').append(el);","el.querySelector('a[download]').href=embedded('models/'+b.id+'.glb'); $('#panels').append(el);")
 .replace("  $('pre').textContent=text;","  $('#inside a[download]').href=embedded('models/'+b.id+'.'+b.ext); $('pre').textContent=text;");
const render=txt("render.js")
 .replace("shadow.src='models/'+id+'-shadow.png';","shadow.src=embedded('models/'+id+'-shadow.png');")
 .replace("fetch('models/'+id+'.mesh')","fetch(embedded('models/'+id+'.mesh'))");
const work=path.join(__dirname,'.viewer');
fs.mkdirSync(work,{recursive:true});
fs.writeFileSync(path.join(work,"render.js"),render.replace("./lib/","../public/lib/"));
const js=esbuild.buildSync({stdin:{contents:entry,resolveDir:work},bundle:true,format:'iife',write:false,minify:true,target:"es2021"}).outputFiles[0].text;
const types={'.png':'image/png','.json':'application/json','.csv':'text/csv','.zip':'application/zip','.glb':'model/gltf-binary','.mesh':'application/octet-stream'};
const packed={};
for (const f of ['data.json','measurements.csv','control.png','builds.zip',...fs.readdirSync(pub+'models').map(k=>'models/'+k)]) {
 packed[f]=[types[path.extname(f)]||'text/plain',zlib.gzipSync(read(f),{level:5}).toString('base64')];
}
page=page.replace('href="builds.zip"','href="#"').replace('href="measurements.csv" download','id="csvLink" href="#" download="measurements.csv"').replace('href="control.png"','id="controlLink" href="#"').replace('src="control.png"','id="controlPicture"');
const bootstrap="(async()=>{const urls={},embedded=k=>urls[k];const assets="+JSON.stringify(packed)+";"+
"for(const [k,[type,v]] of Object.entries(assets)){const code=atob(v),a=new Uint8Array(code.length);for(let i=0;i<a.length;i++)a[i]=code.charCodeAt(i);const decoded=new Blob([a]).stream().pipeThrough(new DecompressionStream('gzip'));urls[k]=URL.createObjectURL(new Blob([await new Response(decoded).arrayBuffer()],{type}));}"+
"document.querySelector('#all').href=embedded('builds.zip');document.querySelector('#csvLink').href=embedded('measurements.csv');document.querySelector('#controlLink').href=document.querySelector('#controlPicture').src=embedded('control.png');"+
js+"})().catch(e=>{document.querySelector('#loader').textContent=e.message;console.error(e)})";
page=page.replace('<script type="module" src="app.js"></script>',()=>'<script>'+bootstrap.replace(/<\/script/gi,'<\\/script')+'</script>');
fs.writeFileSync(path.join(__dirname,'Six-Blue-Coupes.html'),page);
console.log('Offline HTML',page.length);

