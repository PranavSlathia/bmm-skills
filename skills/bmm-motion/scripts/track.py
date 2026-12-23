"""Follow a flat visible object, stop at loss of visual evidence. Local CFR input only."""
import argparse, json, os
from pathlib import Path
import cv2 as cv
import numpy as np

ap=argparse.ArgumentParser(description=__doc__)
ap.add_argument('clip',type=Path)
ap.add_argument('output',type=Path)
ap.add_argument('--rect',nargs=4,type=int,required=True,metavar=('X','Y','WIDTH','HEIGHT'))
a=ap.parse_args()
os.umask(0o077)
cv.setNumThreads(2)
cap=cv.VideoCapture(str(a.clip.resolve(strict=True)))
ok,frame=cap.read()
fps=cap.get(cv.CAP_PROP_FPS)
if not ok or fps<=0:ap.error('Check the source clip')
h,w=frame.shape[:2]
x,y,r,s=a.rect
if x<0 or y<0 or min(r,s)<18 or x+r>w or y+s>h:ap.error('Select a visible rectangle inside the first frame')
quad=np.array([[x,y],[x+r,y],[x+r,y+s],[x,y+s]],np.float32)
prior=cv.cvtColor(frame,cv.COLOR_BGR2GRAY)
result={'fps':fps,'size':[w,h],'frames':[]}
def remember(n,features):
    result['frames'].append({'frame':n,'time':round(n/fps,5),'quad':quad.round(2).tolist(),'inliers':features})
def features(image,q):
    mask=np.zeros((h,w),np.uint8)
    cv.fillConvexPoly(mask,q.astype('int32'),255)
    return cv.goodFeaturesToTrack(image,100,.015,5,mask=mask,blockSize=5)
p=features(prior,quad)
if p is None or len(p)<10:ap.error('Too little texture. Include the bezel or choose another shot.')
remember(0,len(p))
reason=''
while True:
    ok,frame=cap.read()
    if not ok:break
    gray=cv.cvtColor(frame,cv.COLOR_BGR2GRAY)
    nxt,status,_=cv.calcOpticalFlowPyrLK(prior,gray,p,None)
    back,recovered,_=cv.calcOpticalFlowPyrLK(gray,prior,nxt,None)
    valid=(status[:,0]>0)&(recovered[:,0]>0)&(np.linalg.norm((p-back)[:,0],axis=1)<1.3)
    if valid.sum()<8:
        reason='Too few tracked features'
        break
    matrix,inliers=cv.findHomography(p[valid],nxt[valid],cv.RANSAC,2.0)
    if matrix is None or inliers.sum()<8 or inliers.mean()<.6:
        reason='Inconsistent plane'
        break
    q=cv.perspectiveTransform(quad[None],matrix)[0]
    ratio=cv.contourArea(q,oriented=True)/max(cv.contourArea(quad),1)
    if not cv.isContourConvex(q) or not .70<ratio<1.35 or (q<0).any() or (q[:,0]>w).any() or (q[:,1]>h).any():
        reason='Object left view or changed too quickly'
        break
    quad=q
    prior=gray
    p=nxt[valid][inliers[:,0]>0]
    remember(len(result['frames']),int(inliers.sum()))
    if len(p)<16:
        p=features(prior,quad)
        if p is None or len(p)<10:
            reason='Lost tracked texture'
            break
expected=int(cap.get(cv.CAP_PROP_FRAME_COUNT))
cap.release()
if not reason and expected>len(result['frames']):reason='Incomplete decode'
result['stop_reason']=reason or None
with a.output.open('x') as f:json.dump(result,f)
print(len(result['frames']),'frames.',reason or 'Review corners visually before compositing.')
if reason: raise SystemExit(2)
