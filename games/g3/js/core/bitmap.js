// 그림(blob)을 위아래로 뒤집어 여는 일. 옛 사파리(iOS 16)는 createImageBitmap 의 imageOrientation 을 모르고 그냥 연다.
// 그러면 인물의 그림이 거꾸로 입혀지므로, 처음 한 번 두 점짜리 그림으로 되는지 보고 안 되면 보통 그림으로 열어 텍스처가 뒤집게 한다.
let okP=null;
const knows=()=>okP??=(async()=>{ if(typeof ImageData==='undefined') return true; /* 브라우저가 아닌 시험 */ try{ const b=await createImageBitmap(new ImageData(new Uint8ClampedArray([255,0,0,255,0,0,255,255]),1,2),{imageOrientation:'flipY',premultiplyAlpha:'none',colorSpaceConversion:'none'}); const c=document.createElement('canvas'); c.width=1; c.height=2; const x=c.getContext('2d'); x.drawImage(b,0,0); b.close?.(); return x.getImageData(0,0,1,1).data[2]>128 }catch{ return false } })();
/** blob → {image, flipY}: THREE.Texture 의 image 와 flipY 에 그대로 넣는다 */
export async function flipped(blob){ if(await knows()) return {image:await createImageBitmap(blob,{imageOrientation:'flipY',premultiplyAlpha:'none',colorSpaceConversion:'none'}),flipY:false}; const u=URL.createObjectURL(blob), im=new Image(); try{ await new Promise((ok,no)=>{ im.onload=ok; im.onerror=()=>no(new Error('그림을 열지 못했습니다')); im.src=u }) }finally{ URL.revokeObjectURL(u) } return {image:im,flipY:true} }
