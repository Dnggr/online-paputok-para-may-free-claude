// npm install && npm run build  ->  index.html
import {build} from 'esbuild';import {readFileSync as r,writeFileSync as w} from 'node:fs';
const b=f=>r(f).toString('base64');
const o=await build({entryPoints:['src/main.js'],bundle:true,minify:true,format:'iife',target:'es2020',loader:{'.glb':'binary','.webp':'dataurl'},write:false,outdir:'x',legalComments:'none'});
const h=r('src/head.html','utf8').replace('__LILITA__',()=>b('src/fonts/lilita.woff2')).replace('__BRICO__',()=>b('src/fonts/bricolage.woff2'));
w('index.html',h+'<script>'+o.outputFiles[0].text.replaceAll('</script','<\\/script')+'</script>\n</body>\n</html>\n');console.log('index.html ok');
