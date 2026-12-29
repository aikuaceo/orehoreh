"""이야기 배경과 인물 그림을 한 장씩 낸다: art/g3ui/src/{bg,bust}/*.webp → g3/assets/ui/{bg,bust}/<이름>.webp + ui.json (그림판 표: icons digits faces skills pv scenes)
한 이야기는 배경 하나둘과 두세 사람만 쓴다. 묶음으로 받으면 첫 전투 앞에서 1.4 MB 를 받아야 해서 낱장으로 나눴다(g3lead).
bust.json 에는 주인공 바꾸기 창(hero_pick.js)이 쓰는 무명의 상반신 하나만 남긴다."""
import base64,glob,json,os,shutil; G=os.path.abspath(__file__).rsplit('/tools/',1)[0]; S=G+'/art/g3ui/src/'; D=G+'/g3/assets/ui/'
idx={}; n=0
for d in ('bg','bust'): os.makedirs(D+d,exist_ok=True)
for f in sorted(glob.glob(S+'bg/*.webp')):
    k=os.path.basename(f)[:-5]; assert os.path.getsize(f)>2000,f'빈 그림: {f}'; shutil.copyfile(f,f'{D}bg/{k}.webp'); idx[k]=1; n+=os.path.getsize(f)
m=0
for f in sorted(glob.glob(S+'bust/*.webp')):
    k=os.path.basename(f)[5:-5]; assert os.path.getsize(f)>2000,f'빈 그림: {f}'; shutil.copyfile(f,f'{D}bust/{k}.webp'); m+=os.path.getsize(f)
for f in glob.glob(D+'bg_[0-9].json'): os.remove(f)
json.dump({'mumyeong':base64.b64encode(open(S+'bust/bust_mumyeong.webp','rb').read()).decode()},open(D+'bust.json','w'),separators=(',',':'))
U={os.path.basename(f)[:-5]:json.load(open(f)) for f in sorted(glob.glob(S+'meta/*.json'))}; U['scenes']=idx; json.dump(U,open(D+'ui.json','w'),ensure_ascii=False,separators=(',',':')); print('배경',len(idx),n//1024,'KB, 사람',m//1024,'KB, ui.json',list(U),os.path.getsize(D+'ui.json'))
