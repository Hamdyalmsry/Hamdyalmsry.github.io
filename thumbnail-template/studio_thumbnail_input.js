var old=document.getElementById('agent-thumb'); if(old) old.remove();
var f=document.getElementById('file-loader');
if(!f) return 'no-file-loader';
var i=document.createElement('input');
i.type='file'; i.id='agent-thumb'; i.accept='image/jpeg,image/png';
i.setAttribute('aria-label','تحميل ملف الصورة المصغرة');
i.style.cssText='position:fixed;left:10px;top:10px;width:240px;height:56px;z-index:2147483647;opacity:1;display:block;background:#ff0;border:3px solid red';
i.addEventListener('change',function(){
  try{var dt=new DataTransfer(); dt.items.add(i.files[0]); f.files=dt.files;
  f.dispatchEvent(new Event('change',{bubbles:true}));}catch(e){document.title='ERR '+e.message;}
});
document.body.appendChild(i);
return 'injected';
