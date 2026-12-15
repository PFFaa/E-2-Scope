// Render selectable Chinese text, scalable vector diagrams and a measured hit map.
const { chromium }=require('playwright'),path=require('path'),fs=require('fs'),url=require('url')
const dir=process.argv[2]
;(async()=>{
 const browser=await chromium.launch({channel:process.env.E2_BROWSER||'msedge',headless:true})
 try{
 const page=await browser.newPage({viewport:{width:850,height:1350}})
 await page.goto(url.pathToFileURL(path.join(dir,'field.html')).href)
 await page.emulateMedia({media:'print'})
 await page.evaluate(async()=>{await document.fonts.ready;await Promise.all([...document.images].map(i=>i.decode()))})
 const result=await page.evaluate(()=>{
  const $=(e,s)=>[...e.querySelectorAll(s)]
  return $(document,'section').map((el,j)=>{
   const item=el.querySelector('main'),end=el.querySelector('footer')
   const section=el.getBoundingClientRect()
   const box=e=>{let r=e.getBoundingClientRect();return [r.left-section.left,r.top-section.top,r.right-section.left,r.bottom-section.top]}
   const out=()=>item.getBoundingClientRect().bottom>end.getBoundingClientRect().top-12
   let size=23
   while(out() && size>19.1){size-=.25;el.style.setProperty('--size',size+'px')}
   let h=350
   while(out() && h>258){h-=5;el.style.setProperty('--h',h+'px')}
   if(out() || item.scrollWidth>item.clientWidth+2) throw Error('Check page '+(j+1)+' / '+item.scrollWidth+' '+item.clientWidth+' / '+(item.getBoundingClientRect().bottom-end.getBoundingClientRect().top))
   const figure=el.querySelector('img')
   const f=box(figure)
   return {size,h,fig:f,links:$(el,'[data-link]').map(e=>[+e.dataset.link,box(e)]),fields:$(el,'[data-fill]').map(e=>[e.dataset.fill,box(e)])}
  })
 })
 console.log('pages',result.length,'minimum font',Math.min(...result.map(x=>x.size)),'minimum graph',Math.min(...result.map(x=>x.h)))
 fs.writeFileSync(path.join(dir,'layout.json'),JSON.stringify(result))
 await page.pdf({path:path.join(dir,'field-base.pdf'),preferCSSPageSize:true,printBackground:true,tagged:false,scale:1,margin:{top:0,bottom:0,left:0,right:0}})
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
