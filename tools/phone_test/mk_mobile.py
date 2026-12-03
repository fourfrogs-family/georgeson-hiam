# builds offline test copies of a page with real Tailwind CSS, d3 and leaflet inlined
import re,sys,subprocess
src,out=sys.argv[1],sys.argv[2]
s=open(src,encoding='utf-8').read()
subprocess.run(['node','tw_build.js',src,'/tmp/tw.css'],check=True)
s=re.sub(r'<script src="https://cdn.tailwindcss.com[^>]*></script>',lambda m:'<style>'+open('/tmp/tw.css').read()+'</style><script>window.tailwind={}</script>',s)
s=re.sub(r'<script src="[^"]*d3[^"]*"></script>',lambda m:'<script>'+open('/opt/npm-tools/node_modules/d3/dist/d3.min.js').read()+'</script>',s)
s=re.sub(r'<script src="[^"]*leaflet[^"]*"[^>]*></script>',lambda m:'<script>'+open('/home/claude/vendor/leaflet.js').read()+'</script>',s)
lc='/home/claude/vendor/leaflet/dist/leaflet.css'
s=re.sub(r'<link[^>]*leaflet[^>]*>',lambda m:'<style>'+open(lc).read()+'</style>',s)
s=re.sub(r'<link[^>]*href="https?://[^>]*>','',s)
s=s.replace('https://halleyarchives.github.io/familyimages/','file:///home/claude/familyimages/')
open(out,'w',encoding='utf-8').write(s)
