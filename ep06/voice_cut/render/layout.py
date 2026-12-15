import csv
def get():
 v=[(int(i),float(a),float(b),s) for i,a,b,s in csv.reader(open('../clean.csv'))]
 groups=[(0,0),(6,12.55),(11,23.3),(16,30.75),(23,44.85),(26,49.9),(31,60.20),(32,64),(33,71.5),(38,87.2),(42,95.7),(45,108.8),(51,124.47),(55,137),(57,140.4)]
 aligned=[]
 for i,(j,t) in enumerate(groups):
  s0=v[j][1];k=groups[i+1][0] if i+1<len(groups) else len(v)
  for z,a,b,s in v[j:k]: aligned.append((z,round(t+a-s0,4),round(t+b-s0,4),s))
 return v,groups,aligned
v,groups,aligned=get()
def subtitles():
 pieces=[]
 for j,a,b,s in aligned:
  if j==11: pieces.append((a,aligned[12][2],s+v[12][3]));continue
  if j==12:continue
  if j==38:pieces.append((a,aligned[39][2],s+'、'+v[39][3]));continue
  if j==39:continue
  x={6:(1.67,'上集我把车间的录像','交给了 Codex'),31:(1.05,'它改完之后','我再看两路画面的标定效果'),32:(1.6,'我直接拿专门加过干扰的录像来测',None),33:(1.35,'我故意用工具去查','本来不用查的螺栓'),41:(1.26,'看看位置变了','它还能不能把编号对上'),42:(.94,'哪次对不上','我就把那一帧重新发给 Codex'),45:(1.48,'最后我让 Codex','做了一个简易的前端')}.get(j)
  if x and x[2]:
   dt,s1,s2=x;pieces.extend([(a,a+dt,s1),(a+dt,b,s2)])
  else:pieces.append((a,b,s))
 out=[]
 for j,(a,b,s) in enumerate(pieces):
  z=pieces[j+1][0] if j<len(pieces)-1 else 144
  out.append((max(0,a-.02),min(z-.021,b+.12),s))
 return out
def stamp(t):
 k=round(t*1000)
 return '%02d:%02d:%02d,%03d'%(k//3600000,k//60000%60,k//1000%60,k%1000)
if __name__=='__main__':
 csv.writer(open('voice_cut.csv','w')).writerows(aligned)
 with open('EP06_原声版.srt','w') as f:
  for i,(a,b,s) in enumerate(subtitles()):print(i+1,stamp(a)+' --> '+stamp(b),s,'',sep='\n',file=f)
