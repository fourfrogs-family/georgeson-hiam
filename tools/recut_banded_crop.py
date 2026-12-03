# Re-cut an existing site record crop from a free full-page scan at the same size and framing.
# The site crop = the page header, then (after skipping the neighbours' lines) the family's lines, at one scale and tilt.
# usage: python3 recut_banded_crop.py OLD_CROP.jpg FREE_FULL_PAGE.jpg OUT.jpg   (rules doc §1 rule 69)
import sys,json,cv2,numpy as np
def ncc(a,b):
    a=a.astype(np.float32)-a.mean(); b=b.astype(np.float32)-b.mean(); d=float(np.sqrt((a*a).sum()*(b*b).sum())); return float((a*b).sum()/d) if d>0 else 0.0
def recut(crop_path,page_path,out_path,maxw=3600):
    crop=cv2.imread(crop_path,cv2.IMREAD_GRAYSCALE); full=cv2.imread(page_path,cv2.IMREAD_GRAYSCALE); H,W=crop.shape
    ps=min(1.0,maxw/full.shape[1]); page=cv2.resize(full,None,fx=ps,fy=ps,interpolation=cv2.INTER_AREA) if ps<1 else full
    sift=cv2.SIFT_create(nfeatures=40000)
    top=crop[:int(H*0.5)]
    kc,dc=sift.detectAndCompute(top,None); kp,dp=sift.detectAndCompute(page,None)
    m=cv2.FlannBasedMatcher(dict(algorithm=1,trees=5),dict(checks=80)).knnMatch(dc,dp,k=2)
    good=[a for a,b in m if a.distance<0.8*b.distance]
    src=np.float32([kc[g.queryIdx].pt for g in good]); dst=np.float32([kp[g.trainIdx].pt for g in good])/ps
    M,inl=cv2.estimateAffinePartial2D(src,dst,method=cv2.RANSAC,ransacReprojThreshold=6/ps,maxIters=10000)
    n=int(inl.sum()) if inl is not None else 0
    if M is None or n<25: return dict(ok=False,why='header not found on this page',n=n)
    sc=float(np.hypot(M[0,0],M[1,0]))
    tall=int(min(full.shape[0]/sc*1.05+H, 6*H+4000))
    pagec=cv2.warpAffine(full,M,(W,tall),flags=cv2.INTER_AREA|cv2.WARP_INVERSE_MAP,borderValue=255)   # the page, laid out in crop pixels, running on down
    def ink(im):
        g=cv2.GaussianBlur(im,(0,0),1.2); bw=cv2.adaptiveThreshold(g,255,cv2.ADAPTIVE_THRESH_MEAN_C,cv2.THRESH_BINARY_INV,41,12)
        hl=cv2.morphologyEx(bw,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(90,1))); vl=cv2.morphologyEx(bw,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_RECT,(1,60)))
        x=cv2.subtract(bw,cv2.max(hl,vl)); return cv2.GaussianBlur(x,(0,0),3).astype(np.float32)
    ci=ink(crop); pi=ink(pagec)
    k=4; cs=cv2.resize(ci,None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA); pc=cv2.resize(pi,None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA)
    h=cs.shape[0]; th=max(12,min(int(h*0.18),40)); t0=h-th-1; x0=int(cs.shape[1]*0.04); x1=int(cs.shape[1]*0.75); T=cs[t0:t0+th, x0:x1]
    R=cv2.matchTemplate(pc[:, max(0,x0-5):x1+5], T, cv2.TM_CCOEFF_NORMED); col=R.max(axis=1)
    ybest=int(col.argmax()); peak=float(col.max()); D=(ybest-t0)*k
    if D<12: D=0
    seam=H
    if D>0:
        pi=pi[:H+D+8]
        st=12; ys=list(range(0,H-st,st)); c0=[];cD=[]
        for y in ys:
            a=ci[y:y+st]; c0.append(ncc(a,pi[y:y+st])); cD.append(ncc(a,pi[y+D:y+D+st]))
        c0=np.array(c0); cD=np.array(cD); tot=[c0[:i].sum()+cD[i:].sum() for i in range(len(ys)+1)]
        i=int(np.argmax(tot)); seam=ys[i] if i<len(ys) else H
    out=np.full((H,W),255,np.uint8); out[:seam]=pagec[:seam]
    if D>0: out[seam:]=pagec[seam+D:H+D]
    cv2.imwrite(out_path,cv2.cvtColor(out,cv2.COLOR_GRAY2BGR),[cv2.IMWRITE_JPEG_QUALITY,88])
    return dict(ok=True,crop=[W,H],page=[full.shape[1],full.shape[0]],scale=round(sc,3),rot=round(float(np.degrees(np.arctan2(M[1,0],M[0,0]))),2),header_matches=n,drop=D,seam=seam,rows_match=round(peak,3))
if __name__=='__main__':
    print(json.dumps(recut(sys.argv[1],sys.argv[2],sys.argv[3])))
